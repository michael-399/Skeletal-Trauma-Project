from contextlib import asynccontextmanager
from datetime import date
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import models.enums as enum_defs
from db.repositories.user_case_repo import UserCaseRepository
from db.storage import delete_object, generate_presigned_get_url, upload_bytes
from services.lesion_builder import build_lesion
from models.schemas import Image, Individual, Lesion, Publication
from models.user_cases import LesionCreate, UserCaseCreate, UserCaseUpdate


class UserCaseService:
    def __init__(
        self,
        db: AsyncSession,
        default_bucket: str | None = None,
    ) -> None:
        self.db = db
        self.repo = UserCaseRepository(db)
        self.default_bucket = default_bucket

    @asynccontextmanager
    async def _tx(self):
        if self.db.in_transaction():
            async with self.db.begin_nested():
                yield
        else:
            async with self.db.begin():
                yield

    def _attach_presigned_urls(self, individual: Individual, expires_in: int = 900) -> Individual:
        for lesion in getattr(individual, "lesions", []):
            for image in getattr(lesion, "images", []):
                image.presigned_url = self.presigned_image_url(image, expires_in=expires_in)
        return individual

    async def create_user_case(self, payload: UserCaseCreate) -> Individual:
        try:
            async with self._tx():
                individual = Individual(
                    publication_id=None,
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

                await self.repo.add_individual(individual)
                case_id = individual.id
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Invalid or conflicting user case data",
            ) from exc

        created = await self.repo.get_user_case_by_id(case_id)
        if created is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User case not found",
            )
        return self._attach_presigned_urls(created)

    async def list_user_cases(
        self,
        *,
        country: str | None = None,
        bone: enum_defs.Bone | None = None,
        timing: enum_defs.Timing | None = None,
        trauma_category: enum_defs.TraumaCategory | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Individual]:
        cases = await self.repo.list_user_cases(
            country=country,
            bone=bone,
            timing=timing,
            trauma_category=trauma_category,
            limit=limit,
            offset=offset,
        )
        return [self._attach_presigned_urls(item) for item in cases]

    async def get_user_case(self, case_id: UUID) -> Individual:
        individual = await self.repo.get_user_case_by_id(case_id)
        if individual is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User case not found")
        return self._attach_presigned_urls(individual)

    async def get_user_lesion(self, case_id: UUID, lesion_id: UUID) -> Lesion:
        individual = await self.repo.get_user_case_by_id(case_id)
        if individual is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User case not found")
        lesion = next((item for item in individual.lesions if item.id == lesion_id), None)
        if lesion is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesion not found")
        return lesion

    async def update_user_case(self, case_id: UUID, payload: UserCaseUpdate) -> Individual:
        try:
            async with self._tx():
                individual = await self.repo.get_user_case_by_id(case_id)
                if individual is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User case not found")

                updates = payload.model_dump(exclude_unset=True)
                start_yr = updates.get("chronology_start_year", individual.chronology_start_year)
                end_yr = updates.get("chronology_end_year", individual.chronology_end_year)
                if start_yr is not None and end_yr is not None and start_yr > end_yr:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail="chronology_start_year must be <= chronology_end_year",
                    )

                for field, value in updates.items():
                    setattr(individual, field, value)
            await self.db.commit()
        except HTTPException:
            await self.db.rollback()
            raise
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Conflicting user case data",
            ) from exc

        return await self.get_user_case(case_id)

    async def publish_user_case(self, case_id: UUID) -> UUID:
        """Move a finished user case into the reference database (FR-62).

        The case gets its own publication entry and its lesions become published
        lesions, so they appear under Publications, in search and in similar-case
        lists. There are no curator accounts yet, so the curator review of FR-63 is
        skipped. Returns the new publication's id.
        """
        individual = await self.repo.get_user_case_by_id(case_id)
        if individual is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User case not found",
            )
        if not any(lesion.bone for lesion in individual.lesions):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Choose at least the bone (step 2) before publishing",
            )

        label = (individual.label or "").strip() or "Untitled case"
        year = date.today().year
        try:
            async with self._tx():
                publication = Publication(
                    citation=f"{label}: case submitted through the app ({year}), not peer reviewed",
                    authors="App user submission",
                    year=year,
                    title=label,
                )
                self.db.add(publication)
                await self.db.flush()
                individual.publication_id = publication.id
                for lesion in individual.lesions:
                    lesion.record_source = enum_defs.RecordSource.published
                    lesion.case_ref = lesion.case_ref or label
                    for image in lesion.images:
                        image.publication_id = publication.id
                publication_id = publication.id
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Could not publish this case",
            ) from exc
        return publication_id

    async def delete_user_case(self, case_id: UUID) -> None:
        try:
            async with self._tx():
                individual = await self.repo.get_user_case_by_id(case_id)
                if individual is None:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User case not found")
                await self.repo.delete_individual(individual)
            await self.db.commit()
        except HTTPException:
            await self.db.rollback()
            raise

    async def upload_lesion_image(
        self,
        *,
        case_id: UUID,
        lesion_id: UUID,
        filename: str,
        content: bytes,
        content_type: str | None,
        view: enum_defs.ImageView = enum_defs.ImageView.nr,
        licence: enum_defs.Licence = enum_defs.Licence.unknown,
    ) -> Image:
        individual = await self.repo.get_user_case_by_id(case_id)
        if individual is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User case not found",
            )

        lesion = next((item for item in individual.lesions if item.id == lesion_id), None)
        if lesion is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lesion not found",
            )

        object_key = f"user-cases/{case_id}/lesions/{lesion_id}/{uuid4()}_{filename}"
        bucket, stored_key = upload_bytes(
            object_key=object_key,
            data=content,
            content_type=content_type or "application/octet-stream",
            bucket_name=self.default_bucket,
        )

        try:
            async with self._tx():
                image = Image(
                    lesion_id=lesion.id,
                    publication_id=None,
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
            return image
        except Exception:
            await self.db.rollback()
            try:
                delete_object(bucket_name=bucket, object_key=stored_key)
            except Exception:
                pass
            raise

    def presigned_image_url(self, image: Image, expires_in: int = 900) -> str:
        return generate_presigned_get_url(
            bucket_name=image.bucket,
            object_key=image.object_key,
            expires_in=expires_in,
        )

    def _build_lesion(self, payload: LesionCreate) -> Lesion:
        return build_lesion(payload, enum_defs.RecordSource.user_case, None)