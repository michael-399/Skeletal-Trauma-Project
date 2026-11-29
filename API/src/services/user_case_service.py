
from uuid import UUID, uuid4

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

import models.enums as enum_defs
from db.repositories.user_case_repo import UserCaseRepository
from models.schemas import Image, Individual, Lesion, Mark, Measurement
from models.user_cases import LesionCreate, UserCaseCreate, UserCaseUpdate
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from db.storage import delete_object, generate_presigned_get_url, upload_bytes

class UserCaseService:
    def __init__(
        self,
        db: AsyncSession,
        default_bucket: str | None=None,
    ) -> None:
        self.db = db
        self.repo = UserCaseRepository(db)
        self.default_bucket = default_bucket

    async def create_user_case(self, payload: UserCaseCreate) -> Individual:
        async with self.db.begin():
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

        created = await self.repo.get_user_case_by_id(case_id)
        assert created is not None
        return created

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
        return await self.repo.list_user_cases(
            country=country,
            bone=bone,
            timing=timing,
            trauma_category=trauma_category,
            limit=limit,
            offset=offset,
        )

    async def get_user_case(self, case_id: UUID) -> Individual:
        individual = await self.repo.get_user_case_by_id(case_id)
        if individual is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User case not found")
        return individual

    async def update_user_case(self, case_id: UUID, payload: UserCaseUpdate) -> Individual:
        async with self.db.begin():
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

        return await self.get_user_case(case_id)

    async def delete_user_case(self, case_id: UUID) -> None:
        async with self.db.begin():
            individual = await self.repo.get_user_case_by_id(case_id)
            if individual is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User case not found")
            await self.repo.delete_individual(individual)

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
            async with self.db.begin():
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
                return image
        except Exception:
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
        lesion = Lesion(
            record_source=enum_defs.RecordSource.user_case,
            case_ref=payload.case_ref,
            bone=payload.bone,
            side=payload.side,
            portion=payload.portion,
            aspects=payload.aspects,
            joint_involvement=payload.joint_involvement,
            location_text=payload.location_text,
            examination_methods=payload.examination_methods,
            preservation_text=payload.preservation_text,
            lesion_pattern=payload.lesion_pattern,
            mark_count=payload.mark_count,
            mark_count_status=payload.mark_count_status,
            fragmentation=payload.fragmentation,
            deformation=payload.deformation,
            morphology_text=payload.morphology_text,
            timing=payload.timing,
            healing_present=payload.healing_present,
            healing_stage=payload.healing_stage,
            timing_features=payload.timing_features,
            complications_text=payload.complications_text,
            trauma_category=payload.trauma_category,
            trauma_subtype=payload.trauma_subtype,
            differential=payload.differential,
            instrument_text=payload.instrument_text,
            dynamics_text=payload.dynamics_text,
            vascular_involvement_text=payload.vascular_involvement_text,
            cause_of_death=payload.cause_of_death,
            sequence_text=payload.sequence_text,
            interpretation_by=payload.interpretation_by,
            interpretation_text=payload.interpretation_text,
        )

        for m_in in payload.marks:
            mark = Mark(
                label=m_in.label,
                orientation_text=m_in.orientation_text,
                cross_section=m_in.cross_section,
                floor_text=m_in.floor_text,
                margins=m_in.margins,
                flaking=m_in.flaking,
                description_text=m_in.description_text,
            )
            for meas_in in m_in.measurements:
                mark.measurements.append(
                    Measurement(
                        lesion=lesion,
                        quantity=meas_in.quantity,
                        value=meas_in.value,
                        unit=meas_in.unit,
                        status=meas_in.status,
                        note=meas_in.note,
                    )
                )
            lesion.marks.append(mark)

        for meas_in in payload.measurements:
            lesion.measurements.append(
                Measurement(
                    quantity=meas_in.quantity,
                    value=meas_in.value,
                    unit=meas_in.unit,
                    status=meas_in.status,
                    note=meas_in.note,
                )
            )

        return lesion