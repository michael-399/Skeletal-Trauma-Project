from __future__ import annotations

from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

import models.enums as enum_defs
from models.published_cases import (  # or wherever LesionRead / ImageRead / PublishedCaseSummary live
    ImageRead,
    LesionRead,
    PublishedCaseSummary,
)


class LesionSearchHit(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lesion: LesionRead
    individual_id: UUID
    individual_label: str | None = None
    site: str | None = None
    country: str | None = None
    publication: PublishedCaseSummary
    thumbnail_url: str | None = None


class LesionSearchResponse(BaseModel):
    items: list[LesionSearchHit]
    total: int
    limit: int
    offset: int


class LesionFullRecordResponse(BaseModel):
    """Full record for one published lesion, including its individual and publication citation."""

    lesion: LesionRead
    individual_id: UUID
    individual_label: str | None = None
    sex: enum_defs.Sex | None = None
    age_category: enum_defs.AgeCategory | None = None
    age_text: str | None = None
    site: str | None = None
    country: str | None = None
    chronology_text: str | None = None
    chronology_start_year: int | None = None
    chronology_end_year: int | None = None
    publication: PublishedCaseSummary
    images: list[ImageRead] = Field(default_factory=list)

class SimilarLesionHit(LesionSearchHit):
    score: float = Field(ge=0, le=1, description="Matched weight / weight of the fields the user answered")
    matched_fields: list[str] = Field(default_factory=list)


class SimilarLesionsResponse(BaseModel):
    items: list[SimilarLesionHit]
    compared: int = Field(description="Number of published lesions scored")
