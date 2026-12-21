from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

import models.enums as enum_defs
from db.session import get_db
from models.search import SimilarLesionsResponse
from models.user_cases import (
    UserCaseCreate,
    UserCaseDetail,
    UserCaseSummary,
    UserCaseUpdate,
)
from services.published_case_service import PublishedCaseService
from services.user_case_service import UserCaseService

router = APIRouter(prefix="/user-cases", tags=["user-cases"])


def get_user_case_service(db: AsyncSession = Depends(get_db)) -> UserCaseService:
    return UserCaseService(db=db)


@router.post("", response_model=UserCaseDetail, status_code=status.HTTP_201_CREATED)
async def create_user_case(
    payload: UserCaseCreate,
    service: UserCaseService = Depends(get_user_case_service),
) -> UserCaseDetail:
    return await service.create_user_case(payload)


@router.get("", response_model=list[UserCaseSummary])
async def list_user_cases(
    country: str | None = None,
    bone: enum_defs.Bone | None = None,
    timing: enum_defs.Timing | None = None,
    trauma_category: enum_defs.TraumaCategory | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: UserCaseService = Depends(get_user_case_service),
) -> list[UserCaseSummary]:
    return await service.list_user_cases(
        country=country,
        bone=bone,
        timing=timing,
        trauma_category=trauma_category,
        limit=limit,
        offset=offset,
    )


@router.get("/{case_id}", response_model=UserCaseDetail)
async def get_user_case(
    case_id: UUID,
    service: UserCaseService = Depends(get_user_case_service),
) -> UserCaseDetail:
    return await service.get_user_case(case_id)


@router.patch("/{case_id}", response_model=UserCaseDetail)
async def update_user_case(
    case_id: UUID,
    payload: UserCaseUpdate,
    service: UserCaseService = Depends(get_user_case_service),
) -> UserCaseDetail:
    return await service.update_user_case(case_id, payload)


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_case(
    case_id: UUID,
    service: UserCaseService = Depends(get_user_case_service),
) -> None:
    await service.delete_user_case(case_id)


@router.post("/{case_id}/publish")
async def publish_user_case(
    case_id: UUID,
    service: UserCaseService = Depends(get_user_case_service),
) -> dict:
    """Move the case into Publications; it leaves the user's own case list (FR-62)."""
    publication_id = await service.publish_user_case(case_id)
    return {"publication_id": str(publication_id)}


@router.get("/{case_id}/lesions/{lesion_id}/similar", response_model=SimilarLesionsResponse)
async def similar_published_lesions(
    case_id: UUID,
    lesion_id: UUID,
    limit: int = Query(default=10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> SimilarLesionsResponse:
    """Published lesions ranked by how many of this lesion's answers they share (FR-23)."""
    lesion = await UserCaseService(db=db).get_user_lesion(case_id, lesion_id)
    return await PublishedCaseService(db=db).similar_published_lesions(lesion, limit=limit)


@router.post("/{case_id}/lesions/{lesion_id}/images", status_code=status.HTTP_201_CREATED)
async def upload_lesion_image(
    case_id: UUID,
    lesion_id: UUID,
    file: UploadFile = File(...),
    view: enum_defs.ImageView = Form(enum_defs.ImageView.nr),
    licence: enum_defs.Licence = Form(enum_defs.Licence.unknown),
    service: UserCaseService = Depends(get_user_case_service),
) -> dict:
    content = await file.read()
    image = await service.upload_lesion_image(
        case_id=case_id,
        lesion_id=lesion_id,
        filename=file.filename or "upload.bin",
        content=content,
        content_type=file.content_type,
        view=view,
        licence=licence,
    )
    return {
        "id": image.id,
        "bucket": image.bucket,
        "object_key": image.object_key,
        "presigned_url": service.presigned_image_url(image),
    }