from __future__ import annotations

from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator
from models.enums import (
    AgeCategory,
    Aspect,
    Basis,
    Bone,
    CauseOfDeath,
    Certainty,
    CrossSection,
    Differential,
    ExaminationMethod,
    Feature,
    FractureCompleteness,
    FractureConfiguration,
    FractureMechanism,
    HealingStage,
    ImageView,
    InterpretationBy,
    LesionPattern,
    Margin,
    MeasurementStatus,
    MeasurementUnit,
    ObservationStatus,
    Portion,
    Quantity,
    RecordBasis,
    RecordSource,
    Sex,
    Side,
    Timing,
    TraumaCategory,
    TraumaSubtype,
    YesNoNR,
)

class MeasurementCreate(BaseModel):
    quantity: Quantity
    value: Decimal | None = None
    unit: MeasurementUnit
    status: MeasurementStatus = MeasurementStatus.nr
    note: str | None = None

    @model_validator(mode="after")
    def validate_value_status(self) -> MeasurementCreate:
        if self.status == MeasurementStatus.reported and self.value is None:
            raise ValueError("value is required when status is 'reported'")
        if self.status != MeasurementStatus.reported and self.value is not None:
            raise ValueError("value must be null when status is not 'reported'")
        return self
    
class MeasurementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    mark_id: UUID | None = None
    quantity: Quantity
    value: Decimal | None = None
    unit: MeasurementUnit
    status: MeasurementStatus
    note: str | None = None
    
class ObservationCreate(BaseModel):
    feature: Feature
    status: ObservationStatus
    certainty: Certainty | None = None
    note: str | None = None

class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    mark_id: UUID | None = None
    feature: Feature
    status: ObservationStatus
    certainty: Certainty | None = None
    note: str | None = None

class FieldSourceCreate(BaseModel):
    field: str
    basis: Basis | None = None
    basis_text: str | None = None

class FieldSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    field: str
    basis: Basis | None = None
    basis_text: str | None = None


def _check_unique_features(observations: list[ObservationCreate]) -> None:
    features = [o.feature for o in observations]
    if len(features) != len(set(features)):
        raise ValueError("each feature may be scored only once per lesion or mark")


def _check_count_status(name: str, value: int | None, status: MeasurementStatus) -> None:
    if status == MeasurementStatus.reported and value is None:
        raise ValueError(f"{name} is required when {name}_status is 'reported'")
    if status != MeasurementStatus.reported and value is not None:
        raise ValueError(f"{name} must be null when {name}_status is not 'reported'")


class MarkCreate(BaseModel):
    label: str | None = None
    orientation_text: str | None = None
    cross_section: CrossSection | None = None
    floor_text: str | None = None
    margins: list[Margin] | None = None
    flaking: YesNoNR = YesNoNR.nr
    description_text: str | None = None
    production_order: int | None = Field(default=None, ge=1)
    relationship_text: str | None = None
    measurements: list[MeasurementCreate] = Field(default_factory=list)
    observations: list[ObservationCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_observations(self) -> MarkCreate:
        _check_unique_features(self.observations)
        return self

class MarkUpdate(BaseModel):
    label: str | None = None
    orientation_text: str | None = None
    cross_section: CrossSection | None = None
    floor_text: str | None = None
    margins: list[Margin] | None = None
    flaking: YesNoNR | None = None
    description_text: str | None = None
    production_order: int | None = Field(default=None, ge=1)
    relationship_text: str | None = None

class MarkRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lesion_id: UUID
    label: str | None = None
    orientation_text: str | None = None
    cross_section: CrossSection | None = None
    floor_text: str | None = None
    margins: list[Margin] | None = None
    flaking: YesNoNR | None = None
    description_text: str | None = None
    production_order: int | None = None
    relationship_text: str | None = None
    measurements: list[MeasurementRead] = Field(default_factory=list)
    observations: list[ObservationRead] = Field(default_factory=list)

class LesionCreate(BaseModel):
    case_ref: str | None = None
    bone: Bone | None = None
    element_text: str | None = None
    side: Side | None = None
    portion: Portion | None = None
    aspects: list[Aspect] | None = None
    joint_involvement: YesNoNR = YesNoNR.nr
    location_text: str | None = None

    examination_methods: list[ExaminationMethod] | None = None
    preservation_text: str | None = None
    record_basis: list[RecordBasis] | None = None

    lesion_pattern: LesionPattern | None = None
    mark_count: int | None = Field(default=None, ge=0)
    mark_count_status: MeasurementStatus = MeasurementStatus.nr
    event_count: int | None = Field(default=None, ge=0)
    event_count_status: MeasurementStatus = MeasurementStatus.nr
    fragmentation: YesNoNR = YesNoNR.nr
    deformation: YesNoNR = YesNoNR.nr
    fracture_completeness: FractureCompleteness | None = None
    fracture_configuration: list[FractureConfiguration] | None = None
    fracture_mechanism: FractureMechanism | None = None
    morphology_text: str | None = None

    timing: Timing | None = None
    timing_certainty: Certainty | None = None
    healing_present: YesNoNR = YesNoNR.nr
    healing_stage: HealingStage | None = None
    complications_text: str | None = None

    trauma_category: TraumaCategory | None = None
    trauma_subtype: TraumaSubtype | None = None
    classification_certainty: Certainty | None = None
    differential: list[Differential] | None = None
    instrument_text: str | None = None
    dynamics_text: str | None = None
    vascular_involvement_text: str | None = None
    cause_of_death: CauseOfDeath = CauseOfDeath.nr
    sequence_text: str | None = None
    interpretation_by: InterpretationBy | None = InterpretationBy.user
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
            self.healing_present == YesNoNR.no
            and self.healing_stage is not None
            and self.healing_stage not in (HealingStage.na, HealingStage.none)
        ):
            raise ValueError("healing_stage must be 'none', 'NA', or null when healing_present is 'no'")
        return self

class LesionUpdate(BaseModel):
    case_ref: str | None = None
    bone: Bone | None = None
    element_text: str | None = None
    side: Side | None = None
    portion: Portion | None = None
    aspects: list[Aspect] | None = None
    joint_involvement: YesNoNR | None = None
    location_text: str | None = None
    examination_methods: list[ExaminationMethod] | None = None
    preservation_text: str | None = None
    record_basis: list[RecordBasis] | None = None
    lesion_pattern: LesionPattern | None = None
    mark_count: int | None = Field(default=None, ge=0)
    mark_count_status: MeasurementStatus | None = None
    event_count: int | None = Field(default=None, ge=0)
    event_count_status: MeasurementStatus | None = None
    fragmentation: YesNoNR | None = None
    deformation: YesNoNR | None = None
    fracture_completeness: FractureCompleteness | None = None
    fracture_configuration: list[FractureConfiguration] | None = None
    fracture_mechanism: FractureMechanism | None = None
    morphology_text: str | None = None
    timing: Timing | None = None
    timing_certainty: Certainty | None = None
    healing_present: YesNoNR | None = None
    healing_stage: HealingStage | None = None
    complications_text: str | None = None
    trauma_category: TraumaCategory | None = None
    trauma_subtype: TraumaSubtype | None = None
    classification_certainty: Certainty | None = None
    differential: list[Differential] | None = None
    instrument_text: str | None = None
    dynamics_text: str | None = None
    vascular_involvement_text: str | None = None
    cause_of_death: CauseOfDeath | None = None
    sequence_text: str | None = None
    interpretation_by: InterpretationBy | None = None
    interpretation_text: str | None = None
    alternative_diagnosis_text: str | None = None
    # When sent, each list replaces the lesion's current items (lesion-level ones for
    # measurements and observations; a mark carries its own). Omit a list to keep it.
    marks: list[MarkCreate] | None = None
    measurements: list[MeasurementCreate] | None = None
    observations: list[ObservationCreate] | None = None

    @model_validator(mode="after")
    def validate_children(self) -> LesionUpdate:
        if self.observations is not None:
            _check_unique_features(self.observations)
        return self

class LesionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    individual_id: UUID
    record_source: RecordSource
    case_ref: str | None = None
    bone: Bone | None = None
    element_text: str | None = None
    side: Side | None = None
    portion: Portion | None = None
    aspects: list[Aspect] | None = None
    joint_involvement: YesNoNR | None = None
    location_text: str | None = None
    examination_methods: list[ExaminationMethod] | None = None
    preservation_text: str | None = None
    record_basis: list[RecordBasis] | None = None
    lesion_pattern: LesionPattern | None = None
    mark_count: int | None = None
    mark_count_status: MeasurementStatus
    event_count: int | None = None
    event_count_status: MeasurementStatus
    fragmentation: YesNoNR | None = None
    deformation: YesNoNR | None = None
    fracture_completeness: FractureCompleteness | None = None
    fracture_configuration: list[FractureConfiguration] | None = None
    fracture_mechanism: FractureMechanism | None = None
    morphology_text: str | None = None
    timing: Timing | None = None
    timing_certainty: Certainty | None = None
    healing_present: YesNoNR | None = None
    healing_stage: HealingStage | None = None
    complications_text: str | None = None
    trauma_category: TraumaCategory | None = None
    trauma_subtype: TraumaSubtype | None = None
    classification_certainty: Certainty | None = None
    differential: list[Differential] | None = None
    instrument_text: str | None = None
    dynamics_text: str | None = None
    vascular_involvement_text: str | None = None
    cause_of_death: CauseOfDeath | None = None
    sequence_text: str | None = None
    interpretation_by: InterpretationBy | None = None
    interpretation_text: str | None = None
    alternative_diagnosis_text: str | None = None
    marks: list[MarkRead] = Field(default_factory=list)
    measurements: list[MeasurementRead] = Field(default_factory=list)
    observations: list[ObservationRead] = Field(default_factory=list)
    images: list[ImageRead] = Field(default_factory=list)
    field_sources: list[FieldSourceRead] = Field(default_factory=list)


# --- User Case (Individual + nested hierarchy) ---
class UserCaseCreate(BaseModel):
    label: str | None = None
    sex: Sex | None = None
    age_category: AgeCategory | None = None
    age_text: str | None = None
    site: str | None = None
    country: str | None = None
    chronology_text: str | None = None
    chronology_start_year: int | None = None
    chronology_end_year: int | None = None
    other_trauma: str | None = None
    lesions: list[LesionCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_chronology(self) -> UserCaseCreate:
        if (
            self.chronology_start_year is not None
            and self.chronology_end_year is not None
            and self.chronology_start_year > self.chronology_end_year
        ):
            raise ValueError("chronology_start_year must be <= chronology_end_year")
        return self


class UserCaseUpdate(BaseModel):
    label: str | None = None
    sex: Sex | None = None
    age_category: AgeCategory | None = None
    age_text: str | None = None
    site: str | None = None
    country: str | None = None
    chronology_text: str | None = None
    chronology_start_year: int | None = None
    chronology_end_year: int | None = None
    other_trauma: str | None = None


class UserCaseSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    label: str | None = None
    sex: Sex | None = None
    age_category: AgeCategory | None = None
    site: str | None = None
    country: str | None = None
    chronology_text: str | None = None


class UserCaseDetail(UserCaseSummary):
    age_text: str | None = None
    chronology_start_year: int | None = None
    chronology_end_year: int | None = None
    other_trauma: str | None = None
    lesions: list[LesionRead] = Field(default_factory=list)


class VocabularyOption(BaseModel):
    name: str
    value: str


class VocabulariesResponse(BaseModel):
    vocabularies: dict[str, list[VocabularyOption]]
    hierarchies: dict[str, Any]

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
    lesion_id: UUID
    publication_id: UUID | None = None
    label: str | None = None
    description_text: str | None = None
    file_path: str | None = None
    file_name: str | None = None
    file_type: str | None = None
    file_size: int | None = None
    view: ImageView | None = None
    presigned_url: str | None = None