"""Parsers for the recording template, checked against real cell values from Trauma_UK_English.xlsx."""

from decimal import Decimal

import pytest

import models.enums as E
from seed import normalize as N


@pytest.mark.parametrize(
    ("cell", "status", "note"),
    [
        ("Present — external callus on the posterior surface", "present", "external callus on the posterior surface"),
        ("Absent", "absent", None),
        ("Not reported", "NR", None),
        ("Not applicable — cut marks without fracture", "NA", "cut marks without fracture"),
        ("Not assessable — original fracture margins obscured by healing", "NE", "original fracture margins obscured by healing"),
        ("Not reported; approximately 18 mm from measurements taken on the photograph", "NR", "approximately 18 mm from measurements taken on the photograph"),
    ],
)
def test_state(cell, status, note):
    parsed = N.state(cell)
    assert (parsed.status, parsed.note) == (status, note)


def test_state_keeps_hedge_as_certainty():
    parsed = N.state("Probably incomplete — external cortex and diploe only")
    assert parsed.certainty == E.Certainty.probable


def test_unrecognised_observation_counts_as_present_with_text():
    parsed = N.observation_status("Same perimortem stabbing event also involved L2")
    assert parsed.status == "present"
    assert parsed.note == "Same perimortem stabbing event also involved L2"


@pytest.mark.parametrize(
    ("cell", "bone", "side", "element"),
    [
        ("Right tibia", E.Bone.tibia, E.Side.right, None),
        ("L3 vertebra — right side", E.Bone.lumbar_vertebra, E.Side.right, "L3"),
        ("C4 vertebra — left side", E.Bone.cervical_vertebra, E.Side.left, "C4"),
        ("Left parietal; minor right parietal involvement at the obliterated sagittal suture", E.Bone.parietal, E.Side.left, None),
        ("Ulna — side not reported and not reliably assessable", E.Bone.ulna, E.Side.nr, None),
    ],
)
def test_bone_side(cell, bone, side, element):
    parsed = N.bone_side(cell)
    assert (parsed.bone, parsed.side, parsed.element) == (bone, side, element)


def test_bone_side_keeps_remainder_for_location_text():
    assert N.bone_side("Left parietal; minor right parietal involvement").remainder == "minor right parietal involvement"


@pytest.mark.parametrize(
    ("cell", "value", "status", "derived"),
    [
        ("12", Decimal("12"), E.MeasurementStatus.reported, False),
        ("1.4", Decimal("1.4"), E.MeasurementStatus.reported, False),
        ("1-2", Decimal("2"), E.MeasurementStatus.reported, False),
        ("Approx. 57 mm — visible branch only — derived from Figure 1A scale", Decimal("57"), E.MeasurementStatus.reported, True),
        ("Not reported; approximately 2.5 mm from measurements taken on the photograph", Decimal("2.5"), E.MeasurementStatus.reported, True),
        ("Not assessable", None, E.MeasurementStatus.ne, False),
        ("Not applicable", None, E.MeasurementStatus.na, False),
        ("Present — residual curvature visible in Figure 3", None, E.MeasurementStatus.nr, False),
    ],
)
def test_number(cell, value, status, derived):
    parsed = N.number(cell)
    assert (parsed.value, parsed.status, parsed.derived) == (value, status, derived)


def test_number_range_keeps_original_in_note():
    assert N.number("1-2").note == "reported as 1-2"


def test_count():
    assert N.count("1 documented on L3") == (1, E.MeasurementStatus.reported)
    assert N.count("Not applicable") == (None, E.MeasurementStatus.na)


@pytest.mark.parametrize(
    ("cell", "category"),
    [
        (">50 years", E.AgeCategory.old_adult),
        ("35-49 years", E.AgeCategory.middle_adult),
        ("25-30 years", E.AgeCategory.young_adult),
        ("20-35 years", E.AgeCategory.adult_unspecified),
        ("Adult", E.AgeCategory.adult_unspecified),
        ("Not reported", E.AgeCategory.nr),
    ],
)
def test_age_category(cell, category):
    assert N.age_category(cell) == category


@pytest.mark.parametrize(
    ("cell", "years"),
    [
        ("5th-3rd century BC", (-500, -201)),
        ("Iron Age II-III — 1100-550 BC", (-1100, -550)),
        ("Forensic", (None, None)),
    ],
)
def test_chronology(cell, years):
    assert N.chronology(cell) == years


def test_timing_with_hedge():
    assert N.timing("probably perimortem") == (E.Timing.perimortem, E.Certainty.probable)
    assert N.timing("antemortem") == (E.Timing.antemortem, E.Certainty.certain)


@pytest.mark.parametrize(
    ("cell", "subtype", "certainty"),
    [
        ("Cut injury", E.TraumaSubtype.cut_incised, E.Certainty.certain),
        ("Stab injury to the lumbar spine", E.TraumaSubtype.stab_puncture, E.Certainty.certain),
        ("Patterned blunt-force depressed fracture", E.TraumaSubtype.patterned_depressed_fracture, E.Certainty.certain),
        ("Possible initial-stage lumbar spondylolysis", E.TraumaSubtype.spondylolysis, E.Certainty.possible),
        ("Parry fracture of the ulna", E.TraumaSubtype.parry_fracture, E.Certainty.certain),
        ("Perimortem butterfly fracture of the femoral diaphysis", E.TraumaSubtype.butterfly_fracture, E.Certainty.certain),
    ],
)
def test_trauma_subtype(cell, subtype, certainty):
    assert N.trauma_subtype(cell) == (subtype, certainty)


def test_location_helpers():
    assert N.aspects("Posteromedial") == [E.Aspect.posterior, E.Aspect.medial]
    assert N.portion("Upper third of diaphysis") == E.Portion.diaphysis_proximal_third
    assert N.portion("Diaphysis") == E.Portion.diaphysis_unspecified
    assert N.healing_stage("Completely healed") == E.HealingStage.remodelling_5
    assert N.healing_stage("stage cannot be determined") == E.HealingStage.ne


def test_fracture_configuration_reads_only_the_leading_description():
    assert N.fracture_configuration("Oblique — butterfly fracture with associated longitudinal fracture lines") == [
        E.FractureConfiguration.oblique,
        E.FractureConfiguration.butterfly,
    ]
