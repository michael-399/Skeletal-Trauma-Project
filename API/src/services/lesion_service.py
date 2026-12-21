from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.storage import delete_object, generate_presigned_get_url
from models.schemas import Image, Lesion, Mark, Measurement, Observation
from models.user_cases import LesionUpdate
from services.lesion_builder import LESION_CHILDREN, build_mark


class LesionService:
    """Edit or remove a single lesion or image, whatever case it belongs to."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _get_lesion(self, lesion_id: UUID) -> Lesion:
        stmt = (
            select(Lesion)
            .where(Lesion.id == lesion_id)
            .options(
                selectinload(Lesion.marks).selectinload(Mark.measurements),
                selectinload(Lesion.marks).selectinload(Mark.observations),
                selectinload(Lesion.measurements),
                selectinload(Lesion.observations),
                selectinload(Lesion.images),
                selectinload(Lesion.field_sources),
            )
            .execution_options(populate_existing=True)
        )
        lesion = (await self.db.execute(stmt)).scalar_one_or_none()
        if lesion is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesion not found")
        return lesion

    async def get_lesion(self, lesion_id: UUID) -> Lesion:
        lesion = await self._get_lesion(lesion_id)
        for image in lesion.images:
            image.presigned_url = generate_presigned_get_url(
                bucket_name=image.bucket, object_key=image.object_key
            )
        return lesion

    async def update_lesion(self, lesion_id: UUID, payload: LesionUpdate) -> Lesion:
        lesion = await self._get_lesion(lesion_id)
        updates = payload.model_dump(exclude_unset=True, exclude=LESION_CHILDREN)
        for field, value in updates.items():
            setattr(lesion, field, value)
        try:
            await self._replace_children(lesion, payload)
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid lesion data: {exc.orig}",
            ) from exc
        return await self.get_lesion(lesion_id)

    async def _replace_children(self, lesion: Lesion, payload: LesionUpdate) -> None:
        """Swap in the marks, measurements and observations the payload sends.

        Old rows are flushed away before new ones are added: the unit of work inserts
        before it deletes, which would trip the one-row-per-feature constraint.
        """
        replace_marks = payload.marks is not None
        replace_meas = payload.measurements is not None
        replace_obs = payload.observations is not None
        if not (replace_marks or replace_meas or replace_obs):
            return

        if replace_marks:
            for mark in list(lesion.marks):
                # Mark rows also sit in the lesion's own collections.
                for meas in list(mark.measurements):
                    lesion.measurements.remove(meas)
                for obs in list(mark.observations):
                    lesion.observations.remove(obs)
                lesion.marks.remove(mark)
        if replace_meas:
            for meas in [m for m in lesion.measurements if m.mark_id is None]:
                lesion.measurements.remove(meas)
        if replace_obs:
            for obs in [o for o in lesion.observations if o.mark_id is None]:
                lesion.observations.remove(obs)
        await self.db.flush()

        if replace_marks:
            for mark_in in payload.marks:
                lesion.marks.append(build_mark(mark_in, lesion))
        if replace_meas:
            for meas_in in payload.measurements:
                lesion.measurements.append(Measurement(**meas_in.model_dump()))
        if replace_obs:
            for obs_in in payload.observations:
                lesion.observations.append(Observation(**obs_in.model_dump()))

    async def delete_lesion(self, lesion_id: UUID) -> None:
        lesion = await self._get_lesion(lesion_id)
        stored = [(image.bucket, image.object_key) for image in lesion.images]
        await self.db.delete(lesion)
        await self.db.commit()
        for bucket, key in stored:
            delete_object(bucket_name=bucket, object_key=key)

    async def delete_image(self, image_id: UUID) -> None:
        image = await self.db.get(Image, image_id)
        if image is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")
        bucket, key = image.bucket, image.object_key
        await self.db.delete(image)
        await self.db.commit()
        delete_object(bucket_name=bucket, object_key=key)
