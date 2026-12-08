from __future__ import annotations
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

import models.enums as enum_defs

class MeasurementCreate(BaseModel):
    quantity: enum_defs.Quantity
    value: Decimal | None = None
    unit: enum_defs.MeasurementUnit
    status: enum_defs.MeasurementStatus = enum_defs.MeasurementStatus.nr
    note: str | None = None

    @model_validator(mode="after")
    def validate_value_status(self) -> MeasurementCreate:
        if self.status == enum_defs.MeasurementStatus.reported and self.value is None:
            raise ValueError("value is required when status is 'reported'")
        if self.status != enum_defs.MeasurementStatus.reported and self.value is not None:
            raise ValueError("value must be null when status is not 'reported'")
        return self

class MeasurementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    mark_id: UUID | None = None
    quantity: enum_defs.Quantity
    value: Decimal | None = None
    unit: enum_defs.MeasurementUnit
    status: enum_defs.MeasurementStatus
    note: str | None = None

class ObservationCreate(BaseModel):
    feature: enum_defs.Feature
    status: enum_defs.ObservationStatus
    certainty: enum_defs.Certainty | None = None
    note: str | None = None

class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    mark_id: UUID | None = None
    feature: enum_defs.Feature
    status: enum_defs.ObservationStatus
    certainty: enum_defs.Certainty | None = None
    note: str | None = None

class FieldSourceCreate(BaseModel):
    field: str
    basis: enum_defs.Basis | None = None
    basis_text: str | None = None

class FieldSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    field: str
    basis: enum_defs.Basis | None = None
    basis_text: str | None = None


def _check_unique_features(observations: list[ObservationCreate]) -> None:
    features = [o.feature for o in observations]
    if len(features) != len(set(features)):
        raise ValueError("each feature may be scored only once per lesion or mark")


def _check_count_status(name: str, value: int | None, status: enum_defs.MeasurementStatus) -> None:
    if status == enum_defs.MeasurementStatus.reported and value is None:
        raise ValueError(f"{name} is required when {name}_status is 'reported'")
    if status != enum_defs.MeasurementStatus.reported and value is not None:
        raise ValueError(f"{name} must be null when {name}_status is not 'reported'")


class MarkCreate(BaseModel):
    label: str | None = None
    orientation_text: str | None = None
    cross_section: enum_defs.CrossSection | None = None
    floor_text: str | None = None
    margins: list[enum_defs.Margin] | None = None
    flaking: enum_defs.YesNoNR = enum_defs.YesNoNR.nr
    description_text: str | None = None
    production_order: int | None = Field(default=None, ge=1)
    relationship_text: str | None = None
    measurements: list[MeasurementCreate] = Field(default_factory=list)
    observations: list[ObservationCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_observations(self) -> MarkCreate:
        _check_unique_features(self.observations)
        return self
    
class MarkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    label: str | None = None
    orientation_text: str | None = None
    cross_section: enum_defs.CrossSection | None = None
    floor_text: str | None = None
    margins: list[enum_defs.Margin] | None = None
    flaking: enum_defs.YesNoNR | None = None
    description_text: str | None = None
    production_order: int | None = None
    relationship_text: str | None = None
    measurements: list[MeasurementRead] = Field(default_factory=list)
    observations: list[ObservationRead] = Field(default_factory=list)

class LesionCreate(BaseModel):
    case_ref: str | None = None
    bone: enum_defs.Bone | None = None
    element_text: str | None = None
    side: enum_defs.Side | None = None
    portion: enum_defs.Portion | None = None
    aspects: list[enum_defs.Aspect] | None = None
    joint_involvement: enum_defs.YesNoNR = enum_defs.YesNoNR.nr
    location_text: str | None = None

    examination_methods: list[enum_defs.ExaminationMethod] | None = None
    preservation_text: str | None = None
    record_basis: list[enum_defs.RecordBasis] | None = None

    lesion_pattern: enum_defs.LesionPattern | None = None
    mark_count: int | None = Field(default=None, ge=0)
    mark_count_status: enum_defs.MeasurementStatus = enum_defs.MeasurementStatus.nr
    event_count: int | None = Field(default=None, ge=0)
    event_count_status: enum_defs.MeasurementStatus = enum_defs.MeasurementStatus.nr
    fragmentation: enum_defs.YesNoNR = enum_defs.YesNoNR.nr
    deformation: enum_defs.YesNoNR = enum_defs.YesNoNR.nr
    fracture_completeness: enum_defs.FractureCompleteness | None = None
    fracture_configuration: list[enum_defs.FractureConfiguration] | None = None
    fracture_mechanism: enum_defs.FractureMechanism | None = None
    morphology_text: str | None = None

    timing: enum_defs.Timing | None = None
    timing_certainty: enum_defs.Certainty | None = None
    healing_present: enum_defs.YesNoNR = enum_defs.YesNoNR.nr
    healing_stage: enum_defs.HealingStage | None = None
    complications_text: str | None = None

    trauma_category: enum_defs.TraumaCategory | None = None
    trauma_subtype: enum_defs.TraumaSubtype | None = None
    classification_certainty: enum_defs.Certainty | None = None
    differential: list[enum_defs.Differential] | None = None
    instrument_text: str | None = None
    dynamics_text: str | None = None
    vascular_involvement_text: str | None = None
    cause_of_death: enum_defs.CauseOfDeath = enum_defs.CauseOfDeath.nr
    sequence_text: str | None = None
    interpretation_by: enum_defs.InterpretationBy | None = enum_defs.InterpretationBy.source_authors
    interpretation_text: str | None = None
    alternative_diagnosis_text: str | None = None

    marks: list[MarkCreate] = Field(default_factory=list)
    measurements: list[MeasurementCreate] = Field(default_factory=list)
    observations: list[ObservationCreate] = Field(default_factory=list)
    field_sources: list[FieldSourceCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_lesion_rules(self) -> LesionCreate:
        _check_count_status("mark_count", self.mark_count, self.mark_count_status)
        _check_count_status("event_count", self.event_count, self.event_count_status)
        _check_unique_features(self.observations)
        if (
            self.healing_present == enum_defs.YesNoNR.no
            and self.healing_stage is not None
            and self.healing_stage not in (enum_defs.HealingStage.na, enum_defs.HealingStage.none)
        ):
            raise ValueError("healing_stage must be 'none', 'NA', or null when healing_present is 'no'")
        return self


class LesionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    individual_id: UUID
    record_source: enum_defs.RecordSource
    case_ref: str | None = None
    bone: enum_defs.Bone | None = None
    element_text: str | None = None
    side: enum_defs.Side | None = None
    portion: enum_defs.Portion | None = None
    aspects: list[enum_defs.Aspect] | None = None
    joint_involvement: enum_defs.YesNoNR | None = None
    location_text: str | None = None
    examination_methods: list[enum_defs.ExaminationMethod] | None = None
    preservation_text: str | None = None
    record_basis: list[enum_defs.RecordBasis] | None = None
    lesion_pattern: enum_defs.LesionPattern | None = None
    mark_count: int | None = None
    mark_count_status: enum_defs.MeasurementStatus
    event_count: int | None = None
    event_count_status: enum_defs.MeasurementStatus
    fragmentation: enum_defs.YesNoNR | None = None
    deformation: enum_defs.YesNoNR | None = None
    fracture_completeness: enum_defs.FractureCompleteness | None = None
    fracture_configuration: list[enum_defs.FractureConfiguration] | None = None
    fracture_mechanism: enum_defs.FractureMechanism | None = None
    morphology_text: str | None = None
    timing: enum_defs.Timing | None = None
    timing_certainty: enum_defs.Certainty | None = None
    healing_present: enum_defs.YesNoNR | None = None
    healing_stage: enum_defs.HealingStage | None = None
    complications_text: str | None = None
    trauma_category: enum_defs.TraumaCategory | None = None
    trauma_subtype: enum_defs.TraumaSubtype | None = None
    classification_certainty: enum_defs.Certainty | None = None
    differential: list[enum_defs.Differential] | None = None
    instrument_text: str | None = None
    dynamics_text: str | None = None
    vascular_involvement_text: str | None = None
    cause_of_death: enum_defs.CauseOfDeath | None = None
    sequence_text: str | None = None
    interpretation_by: enum_defs.InterpretationBy | None = None
    interpretation_text: str | None = None
    alternative_diagnosis_text: str | None = None
    marks: list[MarkRead] = Field(default_factory=list)
    measurements: list[MeasurementRead] = Field(default_factory=list)
    observations: list[ObservationRead] = Field(default_factory=list)
    images: list[ImageRead] = Field(default_factory=list)
    field_sources: list[FieldSourceRead] = Field(default_factory=list)


class PublicationCreate(BaseModel):
    citation: str
    authors: str | None = None
    year: int | None = None
    title: str | None = None
    journal: str | None = None
    doi: str | None = None


class PublicationUpdate(BaseModel):
    citation: str | None = None
    authors: str | None = None
    year: int | None = None
    title: str | None = None
    journal: str | None = None
    doi: str | None = None


class PublishedIndividualCreate(BaseModel):
    label: str | None = None
    sex: enum_defs.Sex | None = None
    age_category: enum_defs.AgeCategory | None = None
    age_text: str | None = None
    site: str | None = None
    country: str | None = None
    chronology_text: str | None = None
    chronology_start_year: int | None = None
    chronology_end_year: int | None = None
    other_trauma: str | None = None
    lesions: list[LesionCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_chronology(self) -> PublishedIndividualCreate:
        if (
            self.chronology_start_year is not None
            and self.chronology_end_year is not None
            and self.chronology_start_year > self.chronology_end_year
        ):
            raise ValueError("chronology_start_year must be <= chronology_end_year")
        return self


class PublishedCaseCreate(BaseModel):
    publication: PublicationCreate
    individuals: list[PublishedIndividualCreate] = Field(default_factory=list)


class PublishedIndividualRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    publication_id: UUID | None = None
    label: str | None = None
    sex: enum_defs.Sex | None = None
    age_category: enum_defs.AgeCategory | None = None
    age_text: str | None = None
    site: str | None = None
    country: str | None = None
    chronology_text: str | None = None
    chronology_start_year: int | None = None
    chronology_end_year: int | None = None
    other_trauma: str | None = None
    lesions: list[LesionRead] = Field(default_factory=list)


class PublishedCaseSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    citation: str
    authors: str | None = None
    year: int | None = None
    title: str | None = None
    journal: str | None = None
    doi: str | None = None


class PublishedCaseDetail(PublishedCaseSummary):
    individuals: list[PublishedIndividualRead] = Field(default_factory=list)


class ImageUploadResponse(BaseModel):
    id: UUID
    lesion_id: UUID
    publication_id: UUID | None = None
    bucket: str
    object_key: str
    presigned_url: str
    
class ImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID | None = None
    publication_id: UUID | None = None
    photo_ref: str | None = None
    figure_ref: str | None = None
    bucket: str
    object_key: str
    file_path: str | None = None
    view: enum_defs.ImageView | None = None
    licence: enum_defs.Licence | None = None
    usable: enum_defs.ImageUsable | None = None
    presigned_url: str | None = None