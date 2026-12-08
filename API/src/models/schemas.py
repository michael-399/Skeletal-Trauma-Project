from __future__ import annotations

from decimal import Decimal
import uuid

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, ENUM, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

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
    ImageUsable,
    ImageView,
    InterpretationBy,
    LesionPattern,
    Licence,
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
    YesNo,
    YesNoNR,
)

def pg_enum(enum_cls, name: str) -> ENUM:
    """Map a Python Enum to an existing PostgreSQL ENUM type without re-creating it."""
    return ENUM(
        enum_cls,
        name=name,
        create_type=False,
        values_callable=lambda obj: [e.value for e in obj],
    )

class Base(DeclarativeBase):
    pass

class Publication(Base):
    __tablename__ = "publication"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    citation: Mapped[str] = mapped_column(Text, nullable=False)
    authors: Mapped[str | None] = mapped_column(Text)
    year: Mapped[int | None] = mapped_column(Integer)
    title: Mapped[str | None] = mapped_column(Text)
    journal: Mapped[str | None] = mapped_column(Text)
    doi: Mapped[str | None] = mapped_column(Text, unique=True)

    individuals: Mapped[list[Individual]] = relationship(back_populates="publication", cascade="all, delete-orphan", passive_deletes=True)
    images: Mapped[list[Image]] = relationship(back_populates="publication", cascade="all, delete-orphan", passive_deletes=True)

class Individual(Base):
    __tablename__ = "individual"
    __table_args__ = (
        CheckConstraint(
            "chronology_start_year IS NULL OR chronology_end_year IS NULL "
            "OR chronology_start_year <= chronology_end_year",
            name="chk_chronology_range",
        ),
        Index("idx_individual_publication_id", "publication_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    publication_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("publication.id", ondelete="SET NULL"),
    )
    label: Mapped[str | None] = mapped_column(Text)
    sex: Mapped[Sex | None] = mapped_column(pg_enum(Sex, "sex_enum"))
    age_category: Mapped[AgeCategory | None] = mapped_column(
        pg_enum(AgeCategory, "age_category_enum")
    )
    age_text: Mapped[str | None] = mapped_column(Text)
    site: Mapped[str | None] = mapped_column(Text)
    country: Mapped[str | None] = mapped_column(Text)
    chronology_text: Mapped[str | None] = mapped_column(Text)
    chronology_start_year: Mapped[int | None] = mapped_column(Integer)
    chronology_end_year: Mapped[int | None] = mapped_column(Integer)
    other_trauma: Mapped[str | None] = mapped_column(Text)

    publication: Mapped[Publication | None] = relationship(back_populates="individuals")
    lesions: Mapped[list[Lesion]] = relationship(
        back_populates="individual",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

class Lesion(Base):
    __tablename__ = "lesion"
    __table_args__ = (
        CheckConstraint(
            "(mark_count_status = 'reported' AND mark_count IS NOT NULL AND mark_count >= 0) "
            "OR (mark_count_status <> 'reported' AND mark_count IS NULL)",
            name="chk_mark_count_status",
        ),
        CheckConstraint(
            "(event_count_status = 'reported' AND event_count IS NOT NULL AND event_count >= 0) "
            "OR (event_count_status <> 'reported' AND event_count IS NULL)",
            name="chk_event_count_status",
        ),
        CheckConstraint(
            "healing_present <> 'no' OR healing_stage IS NULL "
            "OR healing_stage IN ('NA', 'none')",
            name="chk_healing_stage_when_no_healing",
        ),
        Index("idx_lesion_individual_id", "individual_id"),
        Index(
            "idx_lesion_filters",
            "bone",
            "side",
            "portion",
            "timing",
            "trauma_category",
            "trauma_subtype",
            "lesion_pattern",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    individual_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("individual.id", ondelete="CASCADE"),
        nullable=False,
    )
    record_source: Mapped[RecordSource] = mapped_column(
        pg_enum(RecordSource, "record_source_enum"),
        nullable=False,
    )
    case_ref: Mapped[str | None] = mapped_column(Text)

    # Anatomical location
    bone: Mapped[Bone | None] = mapped_column(pg_enum(Bone, "bone_enum"))
    element_text: Mapped[str | None] = mapped_column(Text)
    side: Mapped[Side | None] = mapped_column(pg_enum(Side, "side_enum"))
    portion: Mapped[Portion | None] = mapped_column(pg_enum(Portion, "portion_enum"))
    aspects: Mapped[list[Aspect] | None] = mapped_column(
        ARRAY(pg_enum(Aspect, "aspect_enum"))
    )
    joint_involvement: Mapped[YesNoNR | None] = mapped_column(
        pg_enum(YesNoNR, "yes_no_nr_enum"),
        server_default=text("'NR'::yes_no_nr_enum"),
    )
    location_text: Mapped[str | None] = mapped_column(Text)

    # Documentation
    examination_methods: Mapped[list[ExaminationMethod] | None] = mapped_column(
        ARRAY(pg_enum(ExaminationMethod, "examination_method_enum"))
    )
    preservation_text: Mapped[str | None] = mapped_column(Text)
    record_basis: Mapped[list[RecordBasis] | None] = mapped_column(
        ARRAY(pg_enum(RecordBasis, "record_basis_enum"))
    )

    # Morphology
    lesion_pattern: Mapped[LesionPattern | None] = mapped_column(
        pg_enum(LesionPattern, "lesion_pattern_enum")
    )
    mark_count: Mapped[int | None] = mapped_column(Integer)
    mark_count_status: Mapped[MeasurementStatus] = mapped_column(
        pg_enum(MeasurementStatus, "measurement_status_enum"),
        nullable=False,
        server_default=text("'NR'::measurement_status_enum"),
    )
    event_count: Mapped[int | None] = mapped_column(Integer)
    event_count_status: Mapped[MeasurementStatus] = mapped_column(
        pg_enum(MeasurementStatus, "measurement_status_enum"),
        nullable=False,
        server_default=text("'NR'::measurement_status_enum"),
    )
    fragmentation: Mapped[YesNoNR | None] = mapped_column(
        pg_enum(YesNoNR, "yes_no_nr_enum"),
        server_default=text("'NR'::yes_no_nr_enum"),
    )
    deformation: Mapped[YesNoNR | None] = mapped_column(
        pg_enum(YesNoNR, "yes_no_nr_enum"),
        server_default=text("'NR'::yes_no_nr_enum"),
    )
    fracture_completeness: Mapped[FractureCompleteness | None] = mapped_column(
        pg_enum(FractureCompleteness, "fracture_completeness_enum")
    )
    fracture_configuration: Mapped[list[FractureConfiguration] | None] = mapped_column(
        ARRAY(pg_enum(FractureConfiguration, "fracture_configuration_enum"))
    )
    fracture_mechanism: Mapped[FractureMechanism | None] = mapped_column(
        pg_enum(FractureMechanism, "fracture_mechanism_enum")
    )
    morphology_text: Mapped[str | None] = mapped_column(Text)

    # Timing and healing (timing evidence and healing indicators: Observation)
    timing: Mapped[Timing | None] = mapped_column(pg_enum(Timing, "timing_enum"))
    timing_certainty: Mapped[Certainty | None] = mapped_column(
        pg_enum(Certainty, "certainty_enum")
    )
    healing_present: Mapped[YesNoNR | None] = mapped_column(
        pg_enum(YesNoNR, "yes_no_nr_enum"),
        server_default=text("'NR'::yes_no_nr_enum"),
    )
    healing_stage: Mapped[HealingStage | None] = mapped_column(
        pg_enum(HealingStage, "healing_stage_enum")
    )
    complications_text: Mapped[str | None] = mapped_column(Text)

    # Classification and interpretation
    trauma_category: Mapped[TraumaCategory | None] = mapped_column(
        pg_enum(TraumaCategory, "trauma_category_enum")
    )
    trauma_subtype: Mapped[TraumaSubtype | None] = mapped_column(
        pg_enum(TraumaSubtype, "trauma_subtype_enum")
    )
    classification_certainty: Mapped[Certainty | None] = mapped_column(
        pg_enum(Certainty, "certainty_enum")
    )
    differential: Mapped[list[Differential] | None] = mapped_column(
        ARRAY(pg_enum(Differential, "differential_enum"))
    )
    instrument_text: Mapped[str | None] = mapped_column(Text)
    dynamics_text: Mapped[str | None] = mapped_column(Text)
    vascular_involvement_text: Mapped[str | None] = mapped_column(Text)
    cause_of_death: Mapped[CauseOfDeath | None] = mapped_column(
        pg_enum(CauseOfDeath, "cause_of_death_enum"),
        server_default=text("'NR'::cause_of_death_enum"),
    )
    sequence_text: Mapped[str | None] = mapped_column(Text)
    interpretation_by: Mapped[InterpretationBy | None] = mapped_column(
        pg_enum(InterpretationBy, "interpretation_by_enum")
    )
    interpretation_text: Mapped[str | None] = mapped_column(Text)
    alternative_diagnosis_text: Mapped[str | None] = mapped_column(Text)

    individual: Mapped[Individual] = relationship(back_populates="lesions")
    marks: Mapped[list[Mark]] = relationship(
        back_populates="lesion",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    measurements: Mapped[list[Measurement]] = relationship(
        back_populates="lesion",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    observations: Mapped[list[Observation]] = relationship(
        back_populates="lesion",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    images: Mapped[list[Image]] = relationship(
        back_populates="lesion",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    field_sources: Mapped[list[FieldSource]] = relationship(
        back_populates="lesion",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

class Mark(Base):
    __tablename__ = "mark"
    __table_args__ = (Index("idx_mark_lesion_id", "lesion_id"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    lesion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lesion.id", ondelete="CASCADE"),
        nullable=False,
    )
    label: Mapped[str | None] = mapped_column(Text)
    orientation_text: Mapped[str | None] = mapped_column(Text)
    cross_section: Mapped[CrossSection | None] = mapped_column(
        pg_enum(CrossSection, "cross_section_enum")
    )
    floor_text: Mapped[str | None] = mapped_column(Text)
    margins: Mapped[list[Margin] | None] = mapped_column(
        ARRAY(pg_enum(Margin, "margin_enum"))
    )
    flaking: Mapped[YesNoNR | None] = mapped_column(
        pg_enum(YesNoNR, "yes_no_nr_enum"),
        server_default=text("'NR'::yes_no_nr_enum"),
    )
    description_text: Mapped[str | None] = mapped_column(Text)
    production_order: Mapped[int | None] = mapped_column(
        Integer, CheckConstraint("production_order >= 1")
    )
    relationship_text: Mapped[str | None] = mapped_column(Text)

    lesion: Mapped[Lesion] = relationship(back_populates="marks")
    measurements: Mapped[list[Measurement]] = relationship(
        back_populates="mark",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    observations: Mapped[list[Observation]] = relationship(
        back_populates="mark",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

class Measurement(Base):
    __tablename__ = "measurement"
    __table_args__ = (
        CheckConstraint(
            "(status = 'reported' AND value IS NOT NULL) "
            "OR (status <> 'reported' AND value IS NULL)",
            name="chk_measurement_value_status",
        ),
        Index("idx_measurement_lesion_id", "lesion_id"),
        Index("idx_measurement_mark_id", "mark_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    lesion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lesion.id", ondelete="CASCADE"),
        nullable=False,
    )
    mark_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("mark.id", ondelete="CASCADE"),
    )
    quantity: Mapped[Quantity] = mapped_column(
        pg_enum(Quantity, "quantity_enum"),
        nullable=False,
    )
    value: Mapped[Decimal | None] = mapped_column(Numeric)
    unit: Mapped[MeasurementUnit] = mapped_column(
        pg_enum(MeasurementUnit, "measurement_unit_enum"),
        nullable=False,
    )
    status: Mapped[MeasurementStatus] = mapped_column(
        pg_enum(MeasurementStatus, "measurement_status_enum"),
        nullable=False,
        server_default=text("'NR'::measurement_status_enum"),
    )
    note: Mapped[str | None] = mapped_column(Text)

    lesion: Mapped[Lesion] = relationship(back_populates="measurements")
    mark: Mapped[Mark | None] = relationship(back_populates="measurements")


class Observation(Base):
    __tablename__ = "observation"
    __table_args__ = (
        UniqueConstraint(
            "lesion_id",
            "mark_id",
            "feature",
            name="uq_observation_feature",
            postgresql_nulls_not_distinct=True,
        ),
        Index("idx_observation_mark_id", "mark_id"),
        Index("idx_observation_feature_status", "feature", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    lesion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lesion.id", ondelete="CASCADE"),
        nullable=False,
    )
    mark_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("mark.id", ondelete="CASCADE"),
    )
    feature: Mapped[Feature] = mapped_column(
        pg_enum(Feature, "feature_enum"),
        nullable=False,
    )
    status: Mapped[ObservationStatus] = mapped_column(
        pg_enum(ObservationStatus, "observation_status_enum"),
        nullable=False,
    )
    certainty: Mapped[Certainty | None] = mapped_column(
        pg_enum(Certainty, "certainty_enum")
    )
    note: Mapped[str | None] = mapped_column(Text)

    lesion: Mapped[Lesion] = relationship(back_populates="observations")
    mark: Mapped[Mark | None] = relationship(back_populates="observations")


class FieldSource(Base):
    __tablename__ = "field_source"
    __table_args__ = (Index("idx_field_source_lesion_id", "lesion_id"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    lesion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lesion.id", ondelete="CASCADE"),
        nullable=False,
    )
    field: Mapped[str] = mapped_column(Text, nullable=False)
    basis: Mapped[Basis | None] = mapped_column(pg_enum(Basis, "basis_enum"))
    basis_text: Mapped[str | None] = mapped_column(Text)

    lesion: Mapped[Lesion] = relationship(back_populates="field_sources")


class Image(Base):
    __tablename__ = "image"
    __table_args__ = (
        UniqueConstraint("bucket", "object_key", name="uq_image_bucket_object"),
        CheckConstraint(
            "clean_version_id IS NULL OR clean_version_id <> id",
            name="chk_image_not_self_clean",
        ),
        Index("idx_image_lesion_id", "lesion_id"),
        Index("idx_image_publication_id", "publication_id"),
        Index("idx_image_clean_version_id", "clean_version_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    lesion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lesion.id", ondelete="CASCADE"),
        nullable=False,
    )
    publication_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("publication.id", ondelete="SET NULL"),
    )
    photo_ref: Mapped[str | None] = mapped_column(Text)
    figure_ref: Mapped[str | None] = mapped_column(Text)
    bucket: Mapped[str] = mapped_column(Text, nullable=False)
    object_key: Mapped[str] = mapped_column(Text, nullable=False)
    file_path: Mapped[str | None] = mapped_column(Text)
    view: Mapped[ImageView | None] = mapped_column(
        pg_enum(ImageView, "image_view_enum"),
        server_default=text("'NR'::image_view_enum"),
    )
    has_scale: Mapped[YesNo | None] = mapped_column(pg_enum(YesNo, "yes_no_enum"))
    has_annotations: Mapped[YesNo | None] = mapped_column(
        pg_enum(YesNo, "yes_no_enum")
    )
    clean_version_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("image.id", ondelete="SET NULL"),
    )
    licence: Mapped[Licence | None] = mapped_column(
        pg_enum(Licence, "licence_enum"),
        server_default=text("'unknown'::licence_enum"),
    )
    licence_note: Mapped[str | None] = mapped_column(Text)
    usable: Mapped[ImageUsable] = mapped_column(
        pg_enum(ImageUsable, "image_usable_enum"),
        nullable=False,
        server_default=text("'none'::image_usable_enum"),
    )

    lesion: Mapped[Lesion] = relationship(back_populates="images")
    publication: Mapped[Publication | None] = relationship(back_populates="images")
    clean_version: Mapped[Image | None] = relationship(
        remote_side=[id],
        post_update=True,
    )