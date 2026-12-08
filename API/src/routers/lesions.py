from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from models.published_cases import LesionRead
from models.user_cases import LesionUpdate
from services.lesion_service import LesionService

router = APIRouter(tags=["lesions"])


def get_lesion_service(db: AsyncSession = Depends(get_db)) -> LesionService:
    return LesionService(db=db)


@router.patch("/lesions/{lesion_id}", response_model=LesionRead)
async def update_lesion(
    lesion_id: UUID,
    payload: LesionUpdate,
    service: LesionService = Depends(get_lesion_service),
):
    return await service.update_lesion(lesion_id, payload)


@router.delete("/lesions/{lesion_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_lesion(
    lesion_id: UUID,
    service: LesionService = Depends(get_lesion_service),
) -> None:
    await service.delete_lesion(lesion_id)


@router.delete("/images/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(
    image_id: UUID,
    service: LesionService = Depends(get_lesion_service),
) -> None:
    await service.delete_image(image_id)
