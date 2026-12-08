from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from db.storage import delete_object, generate_presigned_get_url
from models.schemas import Image, Lesion, Mark
from models.user_cases import LesionUpdate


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
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(lesion, field, value)
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid lesion data: {exc.orig}",
            ) from exc
        return await self.get_lesion(lesion_id)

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
