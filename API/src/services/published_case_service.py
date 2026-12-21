from contextlib import asynccontextmanager
import re
from typing import Any
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import models.enums as enum_defs
from db.repositories.published_case_repo import PublishedCaseRepository
from db.storage import (
    delete_object,
    generate_presigned_get_url,
    list_objects,
    upload_bytes,
)
from models.published_cases import (
    LesionCreate,
    PublicationUpdate,
    PublishedCaseCreate,
    PublishedIndividualCreate,
    ImageRead,
    LesionRead,
    PublishedCaseSummary,
)
from services.lesion_builder import build_lesion
from models.schemas import (
    Image,
    Individual,
    Lesion,
    Publication,
    FieldSource,
    Mark,
    Measurement,
    Observation,
)

from models.search import (
    LesionFullRecordResponse,
    LesionSearchHit,
    LesionSearchResponse,
    SimilarLesionHit,
    SimilarLesionsResponse,
)
from services.similarity import rank_lesions

_LESION_OBJECT_RE = re.compile(
    r"^(?P<pub_id>[0-9a-fA-F-]{36})/(?:lesions?/)?(?P<lesion_id>[0-9a-fA-F-]{36})/[^/]+$"
)


class PublishedCaseService:
    def __init__(self, db: AsyncSession, default_bucket: str | None = None) -> None:
        self.db = db
        self.repo = PublishedCaseRepository(db)
        self.default_bucket = default_bucket

    @asynccontextmanager
    async def _tx(self):
        if self.db.in_transaction():
            async with self.db.begin_nested():
                yield
        else:
            async with self.db.begin():
                yield

    def _attach_presigned_urls(
        self, publication: Publication, expires_in: int = 900
    ) -> Publication:
        for ind in publication.individuals:
            for lesion in ind.lesions:
                for image in getattr(lesion, "images", []):
                    image.presigned_url = self.presigned_image_url(
                        image, expires_in=expires_in
                    )
        return publication

    async def create_published_case(self, payload: PublishedCaseCreate) -> Publication:
        if payload.publication.doi:
            existing = await self.repo.get_by_doi(payload.publication.doi)
            if existing is not None:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A publication with this DOI already exists",
                )

        try:
            async with self._tx():
                publication = Publication(
                    citation=payload.publication.citation,
                    authors=payload.publication.authors,
                    year=payload.publication.year,
                    title=payload.publication.title,
                    journal=payload.publication.journal,
                    doi=payload.publication.doi,
                )
                for ind_in in payload.individuals:
                    publication.individuals.append(self._build_individual(ind_in))

                await self.repo.add_publication(publication)
                pub_id = publication.id
            await self.db.commit()
        except HTTPException:
            await self.db.rollback()
            raise
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Duplicate or invalid publication data",
            ) from exc

        created = await self.repo.get_published_case_by_id(pub_id)
        if created is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Published case not found",
            )
        return self._attach_presigned_urls(created)

    async def list_published_cases(
        self,
        *,
        year: int | None = None,
        bone: enum_defs.Bone | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        lesion_pattern: enum_defs.LesionPattern | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Publication]:
        cases = await self.repo.list_published_cases(
            year=year,
            bone=bone,
            timing=timing,
            trauma_category=trauma_category,
            lesion_pattern=lesion_pattern,
            limit=limit,
            offset=offset,
        )
        return [self._attach_presigned_urls(item) for item in cases]

    async def get_published_case(self, publication_id: UUID) -> Publication:
        publication = await self.repo.get_published_case_by_id(publication_id)
        if publication is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Published case not found",
            )
        return self._attach_presigned_urls(publication)

    async def update_published_case(
        self,
        publication_id: UUID,
        payload: PublicationUpdate,
    ) -> Publication:
        try:
            async with self._tx():
                publication = await self.repo.get_published_case_by_id(publication_id)
                if publication is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Published case not found",
                    )

                pub_updates = payload.publication.model_dump(exclude_unset=True)
                for field, value in pub_updates.items():
                    setattr(publication, field, value)

                if payload.individuals is not None:
                    publication.individuals.clear()
                    for ind_in in payload.individuals:
                        publication.individuals.append(self._build_individual(ind_in))

                await self.db.flush()
            await self.db.commit()
        except HTTPException:
            await self.db.rollback()
            raise
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Duplicate or invalid publication data",
            ) from exc

        return await self.get_published_case(publication_id)

    async def delete_published_case(self, publication_id: UUID) -> None:
        try:
            async with self._tx():
                publication = await self.repo.get_published_case_by_id(publication_id)
                if publication is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Published case not found",
                    )
                await self.repo.delete_publication(publication)
            await self.db.commit()
        except HTTPException:
            await self.db.rollback()
            raise

    async def upload_lesion_image(
        self,
        *,
        publication_id: UUID,
        lesion_id: UUID,
        filename: str,
        content: bytes,
        content_type: str | None,
        figure_ref: str | None = None,
        view: enum_defs.ImageView = enum_defs.ImageView.nr,
        licence: enum_defs.Licence = enum_defs.Licence.unknown,
    ) -> Image:
        publication = await self.get_published_case(publication_id)
        target_lesion: Lesion | None = None
        for ind in publication.individuals:
            for lesion in ind.lesions:
                if lesion.id == lesion_id:
                    target_lesion = lesion
                    break
            if target_lesion is not None:
                break

        if target_lesion is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesion not found in published case",
            )

        object_key = (
            f"published/{publication_id}/lesions/{lesion_id}/{uuid4()}_{filename}"
        )
        bucket, stored_key = upload_bytes(
            object_key=object_key,
            data=content,
            content_type=content_type or "application/octet-stream",
            bucket_name=self.default_bucket,
        )

        try:
            async with self._tx():
                image = Image(
                    lesion_id=target_lesion.id,
                    publication_id=publication.id,
                    figure_ref=figure_ref,
                    bucket=bucket,
                    object_key=stored_key,
                    file_path=stored_key,
                    view=view,
                    licence=licence,
                    usable=enum_defs.ImageUsable.display_and_ml,
                )
                self.db.add(image)
                await self.db.flush()
                await self.db.refresh(image)
            await self.db.commit()
            image.presigned_url = self.presigned_image_url(image)
            return image
        except Exception:
            await self.db.rollback()
            try:
                delete_object(bucket_name=bucket, object_key=stored_key)
            except Exception:
                pass
            raise

    async def sync_images_from_minio(
        self,
        publication_id: UUID,
        bucket_name: str | None = None,
    ) -> dict[str, int]:
        publication = await self.get_published_case(publication_id)
        valid_lesion_ids = {
            lesion.id for ind in publication.individuals for lesion in ind.lesions
        }
        bucket = bucket_name or self.default_bucket
        if not bucket:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bucket name is not configured",
            )

        keys = list_objects(bucket_name=bucket, prefix=f"{publication_id}/")
        existing_stmt = select(Image.object_key).where(Image.bucket == bucket)
        existing_res = await self.db.execute(existing_stmt)
        existing_keys = set(existing_res.scalars().all())

        added = 0
        skipped_existing = 0
        unmatched = 0

        try:
            async with self._tx():
                for key in keys:
                    if key in existing_keys:
                        skipped_existing += 1
                        continue
                    match = _LESION_OBJECT_RE.match(key)
                    if not match:
                        unmatched += 1
                        continue
                    lesion_id = UUID(match.group("lesion_id"))
                    if lesion_id not in valid_lesion_ids:
                        unmatched += 1
                        continue

                    self.db.add(
                        Image(
                            lesion_id=lesion_id,
                            publication_id=publication.id,
                            bucket=bucket,
                            object_key=key,
                            file_path=key,
                            view=enum_defs.ImageView.nr,
                            licence=enum_defs.Licence.unknown,
                            usable=enum_defs.ImageUsable.display_and_ml,
                        )
                    )
                    existing_keys.add(key)
                    added += 1
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

        return {
            "added": added,
            "skipped_existing": skipped_existing,
            "unmatched": unmatched,
        }

    def presigned_image_url(self, image: Image, expires_in: int = 900) -> str:
        return generate_presigned_get_url(
            bucket_name=image.bucket,
            object_key=image.object_key,
            expires_in=expires_in,
        )

    def _build_individual(self, payload: PublishedIndividualCreate) -> Individual:
        individual = Individual(
            label=payload.label,
            sex=payload.sex,
            age_category=payload.age_category,
            age_text=payload.age_text,
            site=payload.site,
            country=payload.country,
            chronology_text=payload.chronology_text,
            chronology_start_year=payload.chronology_start_year,
            chronology_end_year=payload.chronology_end_year,
            other_trauma=payload.other_trauma,
        )
        for lesion_in in payload.lesions:
            individual.lesions.append(self._build_lesion(lesion_in))
        return individual

    def _build_lesion(self, payload: LesionCreate) -> Lesion:
        return build_lesion(
            payload,
            enum_defs.RecordSource.published,
            enum_defs.InterpretationBy.source_authors,
        )
        
    async def search_published_lesions(
        self,
        *,
        q: str | None = None,
        bone: enum_defs.Bone | None = None,
        side: enum_defs.Side | None = None,
        portion: enum_defs.Portion | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        trauma_subtype: enum_defs.TraumaSubtype | None = None,
        lesion_pattern: enum_defs.LesionPattern | None = None,
        timing_feature: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> LesionSearchResponse:
        rows, total = await self.repo.search_lesions(
            q=q,
            bone=bone,
            side=side,
            portion=portion,
            timing=timing,
            trauma_category=trauma_category,
            trauma_subtype=trauma_subtype,
            lesion_pattern=lesion_pattern,
            timing_feature=timing_feature,
            limit=limit,
            offset=offset,
        )

        items: list[LesionSearchHit] = []
        for lesion, individual, pub in rows:
            for img in getattr(lesion, "images", []):
                img.presigned_url = self.presigned_image_url(img)

            items.append(
                LesionSearchHit(
                    lesion=LesionRead.model_validate(lesion),
                    individual_id=individual.id,
                    individual_label=individual.label,
                    site=individual.site,
                    country=individual.country,
                    publication=PublishedCaseSummary.model_validate(pub),
                    thumbnail_url=self._resolve_lesion_thumbnail(lesion),
                )
            )

        return LesionSearchResponse(items=items, total=total, limit=limit, offset=offset)

    async def similar_published_lesions(
        self, reference: Any, limit: int = 10, q: str | None = None
    ) -> SimilarLesionsResponse:
        """Published lesions ranked by how many of the reference lesion's answers they share.

        `reference` is a stored lesion or an unsaved draft (LesionCreate); with `q`,
        only published lesions matching the keywords are ranked.
        """
        keyword = q.strip() if q else None
        rows = await self.repo.list_lesions_with_context(q=keyword)
        context = {lesion.id: (individual, pub) for lesion, individual, pub in rows}
        ranked = rank_lesions(
            reference, (lesion for lesion, _, _ in rows), limit, keep_zero=bool(keyword)
        )

        items: list[SimilarLesionHit] = []
        for lesion, score, matched in ranked:
            individual, pub = context[lesion.id]
            for img in getattr(lesion, "images", []):
                img.presigned_url = self.presigned_image_url(img)
            items.append(
                SimilarLesionHit(
                    lesion=LesionRead.model_validate(lesion),
                    individual_id=individual.id,
                    individual_label=individual.label,
                    site=individual.site,
                    country=individual.country,
                    publication=PublishedCaseSummary.model_validate(pub),
                    thumbnail_url=self._resolve_lesion_thumbnail(lesion),
                    score=round(score, 3),
                    matched_fields=matched,
                )
            )
        return SimilarLesionsResponse(items=items, compared=len(rows))

    async def get_published_lesion(self, lesion_id: UUID) -> LesionFullRecordResponse:
        row = await self.repo.get_lesion_with_context(lesion_id)
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Published lesion not found",
            )

        lesion, individual, pub = row
        images_with_urls: list[ImageRead] = []
        for img in getattr(lesion, "images", []):
            img.presigned_url = self.presigned_image_url(img)
            images_with_urls.append(ImageRead.model_validate(img))

        lesion_read = LesionRead.model_validate(lesion)
        lesion_read.images = images_with_urls

        return LesionFullRecordResponse(
            lesion=lesion_read,
            individual_id=individual.id,
            individual_label=individual.label,
            sex=individual.sex,
            age_category=individual.age_category,
            age_text=individual.age_text,
            site=individual.site,
            country=individual.country,
            chronology_text=individual.chronology_text,
            chronology_start_year=individual.chronology_start_year,
            chronology_end_year=individual.chronology_end_year,
            publication=PublishedCaseSummary.model_validate(pub),
            images=images_with_urls,
        )
        
    def _resolve_lesion_thumbnail(self, lesion: Lesion) -> str | None:
        images: list[Image] = list(getattr(lesion, "images", None) or [])
        if not images:
            return None

        preferred = [
            img
            for img in images
            if getattr(img, "usable", None)
            in (
                enum_defs.ImageUsable.display_and_ml,
                enum_defs.ImageUsable.display_only,
            )
        ]
        chosen = preferred[0] if preferred else images[0]

        presigned = getattr(chosen, "presigned_url", None)
        if presigned:
            return presigned

        try:
            return self.presigned_image_url(chosen)
        except Exception:
            if chosen.bucket and chosen.object_key:
                return f"/api/v1/media/{chosen.bucket}/{chosen.object_key.lstrip('/')}"
            return None