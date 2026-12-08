"""Write mapped template records to Postgres and MinIO, one transaction per record."""

from __future__ import annotations

import mimetypes
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

import models.enums as E
from db.storage import delete_object, upload_bytes
from models.published_cases import LesionCreate, PublicationCreate
from models.schemas import Image, Individual, Lesion, Publication
from seed.mapping import MappedRecord, map_record, publication_key
from seed.template import TemplateRecord
from services.lesion_builder import build_lesion

PHOTO_SUFFIXES = {".png", ".jpg", ".jpeg"}

# Photos with no row in the workbook are loaded under this publication, one lesion per photo,
# so they can be browsed now and replaced once a curator records them.
NO_RECORD_TITLE = "Photos without a record"
NO_RECORD_INDIVIDUAL = "No record"


@dataclass
class Report:
    loaded: list[str] = field(default_factory=list)
    replaced: list[str] = field(default_factory=list)
    invalid: list[tuple[str, str]] = field(default_factory=list)
    warnings: list[tuple[str, str]] = field(default_factory=list)
    missing_photos: list[str] = field(default_factory=list)
    photos_without_record: list[str] = field(default_factory=list)
    unrecorded_loaded: list[str] = field(default_factory=list)
    superseded: list[str] = field(default_factory=list)
    unused_overrides: list[str] = field(default_factory=list)
    images: int = 0


def find_photos(photo_dir: Path, photo_id: str) -> list[Path]:
    """'T001' -> Foto/T001.png; 'T010' -> every photo in Foto/T010/."""
    folder = photo_dir / photo_id
    if folder.is_dir():
        return sorted(p for p in folder.iterdir() if p.suffix.lower() in PHOTO_SUFFIXES)
    return sorted(p for p in photo_dir.glob(f"{photo_id}.*") if p.suffix.lower() in PHOTO_SUFFIXES)


def photo_ids_on_disk(photo_dir: Path) -> set[str]:
    return {
        p.stem if p.is_file() else p.name
        for p in photo_dir.iterdir()
        if (p.is_file() and p.suffix.lower() in PHOTO_SUFFIXES) or p.is_dir()
    }


def map_all(
    records: list[TemplateRecord], photo_dir: Path, overrides: dict, report: Report
) -> list[tuple[MappedRecord, list[Path]]]:
    """Map and validate every record; invalid ones go to the report instead of the result."""
    publication_overrides = overrides.get("publications", {})
    used_keys: set[str] = set()
    mapped: list[tuple[MappedRecord, list[Path]]] = []
    for record in records:
        key = publication_key(record)
        used_keys.add(key)
        try:
            result = map_record(record, publication_overrides.get(key))
        except (ValidationError, ValueError) as exc:
            report.invalid.append((record.trauma_id, _reason(exc)))
            continue
        report.warnings.extend((result.trauma_id, w) for w in result.warnings)
        photos = find_photos(photo_dir, result.photo_id) if result.photo_id else []
        if result.photo_id and not photos:
            report.missing_photos.append(result.photo_id)
        mapped.append((result, photos))

    record_photo_ids = {m.photo_id for m, _ in mapped if m.photo_id}
    report.photos_without_record = sorted(photo_ids_on_disk(photo_dir) - record_photo_ids)
    report.unused_overrides = sorted(set(publication_overrides) - used_keys)
    mapped.extend(
        (placeholder_record(photo_id), find_photos(photo_dir, photo_id)) for photo_id in report.photos_without_record
    )
    return mapped


def placeholder_record(photo_id: str) -> MappedRecord:
    """An empty lesion that only carries the photo; every clinical field stays not reported."""
    return MappedRecord(
        trauma_id=photo_id,
        publication_key=NO_RECORD_TITLE,
        publication=PublicationCreate(citation=NO_RECORD_TITLE, title=NO_RECORD_TITLE),
        individual={"label": NO_RECORD_INDIVIDUAL},
        lesion=LesionCreate(case_ref=photo_id),
        photo_id=photo_id,
        figure_ref=None,
        has_scale=None,
        placeholder=True,
    )


async def drop_superseded_placeholders(session: AsyncSession, recorded_photo_ids: set[str]) -> list[str]:
    """Delete placeholder lesions for photos that now have a record.

    Runs before the records are loaded: the record reuses the photo's object key, which must be free
    in the image table. The stored objects are kept because the record overwrites them.
    """
    async with session.begin():
        lesions = (
            await session.execute(
                select(Lesion)
                .join(Individual, Lesion.individual_id == Individual.id)
                .join(Publication, Individual.publication_id == Publication.id)
                .where(
                    Publication.title == NO_RECORD_TITLE,
                    Publication.doi.is_(None),
                    Lesion.case_ref.in_(recorded_photo_ids),
                )
            )
        ).scalars().all()
        for lesion in lesions:
            await session.delete(lesion)
    return sorted(lesion.case_ref for lesion in lesions)


def _reason(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        return "; ".join(
            f"{'.'.join(str(p) for p in error['loc']) or 'record'}: {error['msg']}" for error in exc.errors()
        )
    return str(exc)


async def load_record(
    session: AsyncSession, mapped: MappedRecord, photos: list[Path], overrides: dict, report: Report
) -> None:
    """Insert one record, replacing a lesion with the same Trauma ID loaded earlier."""
    image_defaults = overrides.get("image_defaults", {})
    image_overrides = overrides.get("images", {})
    publication_data = mapped.publication.model_dump()
    publication_override = overrides.get("publications", {}).get(mapped.publication_key) or {}
    licence_settings = {k: publication_override[k] for k in ("licence", "usable") if k in publication_override}

    stale_objects: list[tuple[str, str]] = []
    new_objects: set[tuple[str, str]] = set()
    try:
        async with session.begin():
            publication = await _find_publication(session, mapped)
            if publication is None:
                publication = Publication(**publication_data)
                session.add(publication)
            else:
                for name, value in publication_data.items():
                    setattr(publication, name, value)
            await session.flush()

            individual = (
                await session.execute(
                    select(Individual).where(
                        Individual.publication_id == publication.id,
                        Individual.label == mapped.individual["label"],
                    )
                )
            ).scalar_one_or_none()
            if individual is None:
                individual = Individual(publication_id=publication.id, **mapped.individual)
                session.add(individual)
            else:
                for name, value in mapped.individual.items():
                    setattr(individual, name, value)

            previous = (
                await session.execute(
                    select(Lesion)
                    .join(Individual)
                    .where(Individual.publication_id == publication.id, Lesion.case_ref == mapped.trauma_id)
                )
            ).scalars().all()
            for lesion in previous:
                images = (await session.execute(select(Image).where(Image.lesion_id == lesion.id))).scalars().all()
                stale_objects.extend((image.bucket, image.object_key) for image in images)
                await session.delete(lesion)
            await session.flush()

            lesion = build_lesion(mapped.lesion, E.RecordSource.published, E.InterpretationBy.source_authors)
            # Set the many-to-one side: appending to individual.lesions would lazy-load it, which async sessions forbid.
            lesion.individual = individual
            session.add(lesion)

            for path in photos:
                photo_ref = path.stem
                settings = {**image_defaults, **licence_settings, **image_overrides.get(photo_ref, {})}
                content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
                bucket, key = upload_bytes(
                    object_key=f"published/seed/{mapped.photo_id}/{path.name}",
                    data=path.read_bytes(),
                    content_type=content_type,
                )
                new_objects.add((bucket, key))
                lesion.images.append(
                    Image(
                        publication_id=publication.id,
                        photo_ref=photo_ref,
                        figure_ref=mapped.figure_ref,
                        bucket=bucket,
                        object_key=key,
                        file_path=key,
                        view=E.ImageView(settings.get("view", "NR")),
                        has_scale=mapped.has_scale,
                        has_annotations=E.YesNo(settings["has_annotations"]) if "has_annotations" in settings else None,
                        licence=E.Licence(settings.get("licence", "unknown")),
                        usable=E.ImageUsable(settings.get("usable", "none")),
                    )
                )
    except SQLAlchemyError as exc:
        report.invalid.append((mapped.trauma_id, f"database rejected the record: {getattr(exc, 'orig', exc)}"))
        return

    for bucket, key in stale_objects:
        if (bucket, key) not in new_objects:
            delete_object(bucket_name=bucket, object_key=key)
    if mapped.placeholder:
        report.unrecorded_loaded.append(mapped.trauma_id)
    else:
        (report.replaced if previous else report.loaded).append(mapped.trauma_id)
    report.images += len(photos)


async def _find_publication(session: AsyncSession, mapped: MappedRecord) -> Publication | None:
    if mapped.publication.doi:
        condition = Publication.doi == mapped.publication.doi
    else:
        condition = Publication.title == mapped.publication.title
    return (await session.execute(select(Publication).where(condition))).scalars().first()
