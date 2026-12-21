from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from models.search import LesionFullRecordResponse, LesionSearchResponse, SimilarLesionsResponse
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
import models.enums as enum_defs
from models.published_cases import (
    ImageUploadResponse,
    PublicationUpdate,
    PublishedCaseCreate,
    PublishedCaseDetail,
    PublishedCaseSummary,
)
from models.user_cases import LesionCreate
from services.published_case_service import PublishedCaseService

router = APIRouter(prefix="/published-cases", tags=["published-cases"])


def get_published_case_service(
    db: AsyncSession = Depends(get_db),
) -> PublishedCaseService:
    return PublishedCaseService(db=db)


@router.post("", response_model=PublishedCaseDetail, status_code=status.HTTP_201_CREATED)
async def create_published_case(
    payload: PublishedCaseCreate,
    service: PublishedCaseService = Depends(get_published_case_service),
) -> PublishedCaseDetail:
    return await service.create_published_case(payload)


@router.get("", response_model=list[PublishedCaseSummary])
async def list_published_cases(
    year: int | None = None,
    bone: enum_defs.Bone | None = None,
    timing: enum_defs.Timing | None = None,
    trauma_category: enum_defs.TraumaCategory | None = None,
    lesion_pattern: enum_defs.LesionPattern | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: PublishedCaseService = Depends(get_published_case_service),
) -> list[PublishedCaseSummary]:
    return await service.list_published_cases(
        year=year,
        bone=bone,
        timing=timing,
        trauma_category=trauma_category,
        lesion_pattern=lesion_pattern,
        limit=limit,
        offset=offset,
    )


@router.get("/{publication_id}", response_model=PublishedCaseDetail)
async def get_published_case(
    publication_id: UUID,
    service: PublishedCaseService = Depends(get_published_case_service),
) -> PublishedCaseDetail:
    return await service.get_published_case(publication_id)


@router.patch("/{publication_id}", response_model=PublishedCaseDetail)
async def update_published_case(
    publication_id: UUID,
    payload: PublicationUpdate,
    service: PublishedCaseService = Depends(get_published_case_service),
) -> PublishedCaseDetail:
    return await service.update_published_case(publication_id, payload)


@router.delete("/{publication_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_published_case(
    publication_id: UUID,
    service: PublishedCaseService = Depends(get_published_case_service),
) -> None:
    await service.delete_published_case(publication_id)


@router.post(
    "/{publication_id}/lesions/{lesion_id}/images",
    response_model=ImageUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_published_lesion_image(
    publication_id: UUID,
    lesion_id: UUID,
    file: UploadFile = File(...),
    figure_ref: str | None = Form(None),
    view: enum_defs.ImageView = Form(enum_defs.ImageView.nr),
    licence: enum_defs.Licence = Form(enum_defs.Licence.unknown),
    service: PublishedCaseService = Depends(get_published_case_service),
) -> ImageUploadResponse:
    content = await file.read()
    image = await service.upload_lesion_image(
        publication_id=publication_id,
        lesion_id=lesion_id,
        filename=file.filename or "upload.bin",
        content=content,
        content_type=file.content_type,
        figure_ref=figure_ref,
        view=view,
        licence=licence,
    )
    return ImageUploadResponse(
        id=image.id,
        lesion_id=image.lesion_id,
        publication_id=image.publication_id,
        bucket=image.bucket,
        object_key=image.object_key,
        presigned_url=service.presigned_image_url(image),
    )
    
@router.post("/lesions/similar", response_model=SimilarLesionsResponse)
async def similar_to_draft(
    draft: LesionCreate,
    q: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=10, ge=1, le=50),
    service: PublishedCaseService = Depends(get_published_case_service),
) -> SimilarLesionsResponse:
    """Published lesions most similar to a lesion description that may not be saved yet.

    Lets the form refresh its comparison list while the user is still typing (FR-23),
    optionally narrowed to published lesions matching keywords `q` (FR-20).
    """
    return await service.similar_published_lesions(draft, limit=limit, q=q)


@router.get("/lesions/search", response_model=LesionSearchResponse)
async def search_published_lesions(
    q:str|None=Query(
        default=None,description="Keyword search across lesion text, marks, observations, individual, and publication citation"
    ),
    bone: enum_defs.Bone | None = None,
    side: enum_defs.Side | None = None,
    portion: enum_defs.Portion | None = None,
    timing: enum_defs.Timing | None = None,
    trauma_category: enum_defs.TraumaCategory | None = None,
    trauma_subtype: enum_defs.TraumaSubtype | None = None,
    lesion_pattern: enum_defs.LesionPattern | None = None,
    timing_feature: str | None = Query(
        default=None,
        description="Match timing/healing features in observations, healing stage, or complications",  
    ),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    service: PublishedCaseService = Depends(get_published_case_service),
) -> LesionSearchResponse:
    return await service.search_published_lesions(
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

@router.get("/lesions/{lesion_id}", response_model=LesionFullRecordResponse)
async def get_published_lesion(
    lesion_id: UUID,
    service: PublishedCaseService = Depends(get_published_case_service),
) -> LesionFullRecordResponse:
    return await service.get_published_lesion(lesion_id)