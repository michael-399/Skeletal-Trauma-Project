from enum import Enum

from fastapi import APIRouter

import models.enums as enum_defs
from models.user_cases import VocabulariesResponse, VocabularyOption

router = APIRouter(tags=["vocabularies"])

# Display labels for the shared missing-value codes (docs/data-schema.md, section 2).
_MISSING_LABELS = {"NR": "Not reported", "NA": "Not applicable", "NE": "Not assessable"}

# Vocabularies served to the guided form, keyed by the field name the form uses.
_VOCABULARIES: dict[str, type[Enum]] = {
    "sex": enum_defs.Sex,
    "age_category": enum_defs.AgeCategory,
    "bone": enum_defs.Bone,
    "side": enum_defs.Side,
    "portion": enum_defs.Portion,
    "aspect": enum_defs.Aspect,
    "examination_method": enum_defs.ExaminationMethod,
    "record_basis": enum_defs.RecordBasis,
    "lesion_pattern": enum_defs.LesionPattern,
    "cross_section": enum_defs.CrossSection,
    "margin": enum_defs.Margin,
    "yes_no_nr": enum_defs.YesNoNR,
    "fracture_completeness": enum_defs.FractureCompleteness,
    "fracture_configuration": enum_defs.FractureConfiguration,
    "fracture_mechanism": enum_defs.FractureMechanism,
    "timing": enum_defs.Timing,
    "certainty": enum_defs.Certainty,
    "healing_stage": enum_defs.HealingStage,
    "feature": enum_defs.Feature,
    "observation_status": enum_defs.ObservationStatus,
    "trauma_category": enum_defs.TraumaCategory,
    "trauma_subtype": enum_defs.TraumaSubtype,
    "differential": enum_defs.Differential,
    "cause_of_death": enum_defs.CauseOfDeath,
    "quantity": enum_defs.Quantity,
    "measurement_unit": enum_defs.MeasurementUnit,
    "measurement_status": enum_defs.MeasurementStatus,
    "image_view": enum_defs.ImageView,
}

_S = enum_defs.TraumaSubtype
# Which subtypes belong to which category, as grouped in models/enums.py.
# "other" and the missing-value codes apply to every category.
_SUBTYPES_BY_CATEGORY = {
    enum_defs.TraumaCategory.sharp_force: [_S.cut_incised, _S.stab_puncture, _S.stab_and_cut, _S.saw],
    enum_defs.TraumaCategory.sharp_blunt: [_S.chop],
    enum_defs.TraumaCategory.blunt_force: [
        _S.depressed_fracture,
        _S.patterned_depressed_fracture,
        _S.spider_web_fracture,
        _S.linear_fracture,
        _S.comminuted_fracture,
        _S.butterfly_fracture,
        _S.parry_fracture,
    ],
    enum_defs.TraumaCategory.projectile: [_S.gunshot, _S.arrowhead],
    enum_defs.TraumaCategory.stress_fracture: [_S.spondylolysis],
}


def _options(enum_cls: type[Enum]) -> list[VocabularyOption]:
    return [
        VocabularyOption(name=_MISSING_LABELS.get(member.value, member.value), value=member.value)
        for member in enum_cls
    ]


def build_vocabularies() -> VocabulariesResponse:
    return VocabulariesResponse(
        vocabularies={field: _options(enum_cls) for field, enum_cls in _VOCABULARIES.items()},
        hierarchies={
            "trauma_subtype_by_category": {
                category.value: [subtype.value for subtype in subtypes]
                for category, subtypes in _SUBTYPES_BY_CATEGORY.items()
            }
        },
    )


@router.get("/vocabularies", response_model=VocabulariesResponse)
async def get_vocabularies() -> VocabulariesResponse:
    return build_vocabularies()
