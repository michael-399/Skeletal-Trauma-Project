"""Turn the curators' wording in the recording template into schema values.

Every parser is pure and returns None (or an empty result) when it cannot map a
value; callers then keep the verbatim text and report it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

import models.enums as E

# --- states ---------------------------------------------------------------

_STATE_PREFIXES: list[tuple[str, str]] = [
    ("not reported", "NR"),
    ("not applicable", "NA"),
    ("not assessable", "NE"),
    ("not quantifiable", "NE"),
    ("not determined", "NE"),
    ("not established", "NE"),
    ("cannot be determined", "NE"),
    ("stage cannot be determined", "NE"),
    ("present", "present"),
    ("absent", "absent"),
    ("yes", "present"),
    ("no", "absent"),
]
_CERTAINTY_PREFIXES = {"probably": E.Certainty.probable, "possible": E.Certainty.possible}
_SEPARATORS = re.compile(r"\s*(?:—|–|;|:)\s*")


@dataclass
class State:
    status: str | None  # present | absent | NR | NA | NE, or None if not recognised
    certainty: E.Certainty | None
    note: str | None


def state(cell: str | None) -> State:
    """'Present — external callus' -> present + note; 'Probably incomplete' -> certainty."""
    if cell is None:
        return State(None, None, None)
    text = cell.strip()
    certainty = None
    for word, value in _CERTAINTY_PREFIXES.items():
        if text.lower().startswith(word + " "):
            certainty, text = value, text[len(word) + 1 :]
            break
    lowered = text.lower()
    for prefix, status in _STATE_PREFIXES:
        if lowered == prefix or re.match(rf"{re.escape(prefix)}\b", lowered):
            rest = _SEPARATORS.sub(" ", text[len(prefix) :], count=1).strip(" .—–;,")
            return State(status, certainty, rest or None)
    return State(None, certainty, cell)


def observation_status(cell: str | None) -> State:
    """State for an Observation row; unrecognised wording counts as present with the text as note."""
    parsed = state(cell)
    if parsed.status is None and cell:
        return State("present", parsed.certainty, cell)
    return parsed


def yes_no(cell: str | None) -> E.YesNoNR | None:
    status = state(cell).status
    return {
        "present": E.YesNoNR.yes,
        "absent": E.YesNoNR.no,
        "NR": E.YesNoNR.nr,
        "NA": E.YesNoNR.na,
        "NE": E.YesNoNR.ne,
    }.get(status)


def missing_status(cell: str | None) -> E.MeasurementStatus:
    """Status to store when a cell holds no usable number."""
    return {"NA": E.MeasurementStatus.na, "NE": E.MeasurementStatus.ne}.get(
        state(cell).status, E.MeasurementStatus.nr
    )


# --- numbers --------------------------------------------------------------

_NUMBER = r"\d+(?:[.,]\d+)?"
_LEADING_NUMBER = re.compile(rf"^(?:approx\.?\s*|approximately\s*|c\.\s*)?({_NUMBER})(?:\s*[-–]\s*({_NUMBER}))?", re.I)
_APPROX_NUMBER = re.compile(rf"approx(?:\.|imately)\s*({_NUMBER})", re.I)


def _decimal(text: str) -> Decimal:
    return Decimal(text.replace(",", "."))


@dataclass
class Number:
    value: Decimal | None
    status: E.MeasurementStatus
    note: str | None
    derived: bool  # measured by the curator (e.g. on a photograph), not given by the source


def number(cell: str | None) -> Number:
    """'12' -> 12; '1-2' -> 2 (range kept in note); 'Approx. 6 mm — derived from …' -> 6, derived;
    'Not reported; approximately 18 mm from … photograph' -> 18, derived; 'Not assessable' -> NE."""
    if cell is None:
        return Number(None, E.MeasurementStatus.nr, None, False)
    leading = _LEADING_NUMBER.match(cell.strip())
    if leading:
        low, high = leading.group(1), leading.group(2)
        approx = cell.lower().startswith("approx")
        note = cell if (high or approx or len(cell) > len(leading.group(0)) + 4) else None
        if high:
            note = f"reported as {low}-{high}" + (f"; {cell}" if cell != leading.group(0) else "")
        return Number(_decimal(high or low), E.MeasurementStatus.reported, note, approx)
    approx = _APPROX_NUMBER.search(cell)
    if approx:
        return Number(_decimal(approx.group(1)), E.MeasurementStatus.reported, cell, True)
    parsed = state(cell)
    note = cell if parsed.status in (None, "present") else parsed.note
    return Number(None, missing_status(cell), note, False)


def count(cell: str | None) -> tuple[int | None, E.MeasurementStatus]:
    parsed = number(cell)
    if parsed.value is not None:
        return int(parsed.value), E.MeasurementStatus.reported
    return None, parsed.status


# --- vocabularies ---------------------------------------------------------

_SIDES = {"left": E.Side.left, "right": E.Side.right, "midline": E.Side.midline, "bilateral": E.Side.bilateral}
_VERTEBRA = re.compile(r"\b([CTL])(\d{1,2})\b")
_VERTEBRA_BONE = {"C": E.Bone.cervical_vertebra, "T": E.Bone.thoracic_vertebra, "L": E.Bone.lumbar_vertebra}
# Longest names first so "os coxae" or "hand phalanx" win over shorter matches.
_BONE_NAMES = sorted(
    (b for b in E.Bone if b.value not in ("NR", "NA", "NE")), key=lambda b: -len(b.value)
)


@dataclass
class BoneSide:
    bone: E.Bone | None
    side: E.Side | None
    element: str | None
    remainder: str | None


def bone_side(cell: str | None) -> BoneSide:
    """'Right tibia' -> tibia/right; 'L3 vertebra — right side' -> lumbar vertebra, L3, right."""
    if not cell:
        return BoneSide(None, None, None, None)
    main, _, rest = cell.partition(";")
    main, _, detail = main.partition("—")
    lowered = main.lower()
    side = next((value for word, value in _SIDES.items() if re.search(rf"\b{word}\b", lowered)), None)
    if side is None and detail:
        side = next((value for word, value in _SIDES.items() if re.search(rf"\b{word}\b", detail.lower())), None)
    bone, element = None, None
    vertebra = _VERTEBRA.search(main)
    if vertebra:
        bone, element = _VERTEBRA_BONE[vertebra.group(1)], vertebra.group(0)
    else:
        bone = next((b for b in _BONE_NAMES if re.search(rf"\b{b.value}\b", lowered)), None)
    remainder = "; ".join(part.strip() for part in (detail, rest) if part.strip()) or None
    if "not reported" in cell.lower() and side is None:
        side = E.Side.nr
    return BoneSide(bone, side, element, remainder)


_PORTIONS = [
    (r"\b(upper|proximal) third\b", E.Portion.diaphysis_proximal_third),
    (r"\b(middle|mid)[- ]?(third|diaphysis)\b", E.Portion.diaphysis_middle_third),
    (r"\b(lower|distal) third\b", E.Portion.diaphysis_distal_third),
    (r"^diaphysis$", E.Portion.diaphysis_unspecified),
    (r"proximal epiphysis", E.Portion.proximal_epiphysis),
    (r"distal epiphysis", E.Portion.distal_epiphysis),
    (r"proximal metaphysis", E.Portion.proximal_metaphysis),
    (r"distal metaphysis", E.Portion.distal_metaphysis),
]


def portion(cell: str | None) -> E.Portion | None:
    if not cell:
        return None
    lowered = cell.lower().strip()
    return next((value for pattern, value in _PORTIONS if re.search(pattern, lowered)), None)


_ASPECT_WORDS = {
    "antero": E.Aspect.anterior, "anterior": E.Aspect.anterior,
    "postero": E.Aspect.posterior, "posterior": E.Aspect.posterior,
    "medial": E.Aspect.medial, "lateral": E.Aspect.lateral,
    "superior": E.Aspect.superior, "inferior": E.Aspect.inferior,
    "ectocranial": E.Aspect.ectocranial, "endocranial": E.Aspect.endocranial,
    "internal": E.Aspect.internal, "external": E.Aspect.external,
}


def aspects(cell: str | None) -> list[E.Aspect] | None:
    """'Posteromedial' -> [posterior, medial]; 'Anterolateral' -> [anterior, lateral]."""
    if not cell or state(cell).status in ("NR", "NA", "NE"):
        return None
    lowered = cell.lower().split(";")[0]
    found: list[E.Aspect] = []
    for word, value in _ASPECT_WORDS.items():
        if word in lowered and value not in found:
            found.append(value)
    return found or None


_SEX = {
    "male": E.Sex.male, "female": E.Sex.female,
    "probable male": E.Sex.probable_male, "probable female": E.Sex.probable_female,
    "probably male": E.Sex.probable_male, "probably female": E.Sex.probable_female,
    "indeterminate": E.Sex.indeterminate, "not reported": E.Sex.nr,
}


def sex(cell: str | None) -> E.Sex | None:
    return _SEX.get((cell or "").lower().strip())


# age ranges in years from docs/data-schema.md
_AGE_CATEGORIES = [
    (0, 2, E.AgeCategory.infant),
    (3, 12, E.AgeCategory.child),
    (13, 19, E.AgeCategory.adolescent),
    (20, 34, E.AgeCategory.young_adult),
    (35, 49, E.AgeCategory.middle_adult),
    (50, 200, E.AgeCategory.old_adult),
]


def age_category(cell: str | None) -> E.AgeCategory | None:
    """'>50 years' -> old adult; '35-49' -> middle adult; '20-35' -> adult (unspecified)."""
    if not cell:
        return None
    lowered = cell.lower()
    if "not reported" in lowered:
        return E.AgeCategory.nr
    numbers = [int(n) for n in re.findall(r"\d+", lowered)]
    if lowered.startswith((">", "over")) and numbers:
        low, high = numbers[0], 200
    elif numbers:
        low, high = numbers[0], numbers[-1]
    elif "adult" in lowered:
        return E.AgeCategory.adult_unspecified
    else:
        return None
    for start, end, category in _AGE_CATEGORIES:
        if start <= low <= end and start <= high <= end:
            return category
    return E.AgeCategory.adult_unspecified if low >= 20 else None


def _century_bounds(n: int, bc: bool) -> tuple[int, int]:
    # 5th century BC = -500..-401; 3rd century AD = 201..300
    return (-n * 100, -(n - 1) * 100 - 1) if bc else ((n - 1) * 100 + 1, n * 100)


def chronology(cell: str | None) -> tuple[int | None, int | None]:
    """'5th-3rd century BC' -> (-500, -201); '1100-550 BC' -> (-1100, -550)."""
    if not cell:
        return None, None
    lowered = cell.lower()
    bc = "bc" in lowered
    centuries = re.search(r"(\d+)(?:st|nd|rd|th)\s*[-–]\s*(\d+)(?:st|nd|rd|th)\s*centur", lowered)
    if centuries:
        first = _century_bounds(int(centuries.group(1)), bc)
        last = _century_bounds(int(centuries.group(2)), bc)
        return min(first[0], last[0]), max(first[1], last[1])
    years = re.search(r"(\d{3,4})\s*[-–]\s*(\d{3,4})\s*(bc|ad|ce|bce)?", lowered)
    if years:
        a, b = int(years.group(1)), int(years.group(2))
        sign = -1 if bc else 1
        return min(sign * a, sign * b), max(sign * a, sign * b)
    return None, None


def timing(cell: str | None) -> tuple[E.Timing | None, E.Certainty | None]:
    parsed = state(cell)
    text = (parsed.note if parsed.status is None else cell or "").lower()
    for value in (E.Timing.antemortem, E.Timing.perimortem, E.Timing.postmortem):
        if value.value in text:
            return value, parsed.certainty or E.Certainty.certain
    if parsed.status in ("NR", "NA", "NE"):
        return E.Timing(parsed.status), None
    return None, None


def healing_stage(cell: str | None) -> E.HealingStage | None:
    lowered = (cell or "").lower()
    if "remodel" in lowered or "completely healed" in lowered:
        return E.HealingStage.remodelling_5
    if "hard callus" in lowered:
        return E.HealingStage.hard_callus_4
    if "soft callus" in lowered:
        return E.HealingStage.soft_callus_3
    status = state(cell).status
    if status in ("NR", "NA", "NE"):
        return E.HealingStage(status)
    return None


def trauma_category(cell: str | None) -> E.TraumaCategory | None:
    lowered = (cell or "").lower()
    for word, value in [
        ("sharp-blunt", E.TraumaCategory.sharp_blunt),
        ("sharp", E.TraumaCategory.sharp_force),
        ("blunt", E.TraumaCategory.blunt_force),
        ("projectile", E.TraumaCategory.projectile),
        ("stress", E.TraumaCategory.stress_fracture),
    ]:
        if word in lowered:
            return value
    return None


_SUBTYPES = [
    ("stab-and-cut", E.TraumaSubtype.stab_and_cut),
    ("stab", E.TraumaSubtype.stab_puncture),
    ("puncture", E.TraumaSubtype.stab_puncture),
    ("chop", E.TraumaSubtype.chop),
    ("saw", E.TraumaSubtype.saw),
    ("patterned", E.TraumaSubtype.patterned_depressed_fracture),
    ("spider-web", E.TraumaSubtype.spider_web_fracture),
    ("depressed", E.TraumaSubtype.depressed_fracture),
    ("parry", E.TraumaSubtype.parry_fracture),
    ("butterfly", E.TraumaSubtype.butterfly_fracture),
    ("comminuted", E.TraumaSubtype.comminuted_fracture),
    ("linear", E.TraumaSubtype.linear_fracture),
    ("spondylolysis", E.TraumaSubtype.spondylolysis),
    ("gunshot", E.TraumaSubtype.gunshot),
    ("arrow", E.TraumaSubtype.arrowhead),
    ("cut", E.TraumaSubtype.cut_incised),
    ("sharp-force injury", E.TraumaSubtype.other),
]


def trauma_subtype(cell: str | None) -> tuple[E.TraumaSubtype | None, E.Certainty | None]:
    if not cell:
        return None, None
    lowered = cell.lower()
    certainty = E.Certainty.possible if lowered.startswith("possible") else (
        E.Certainty.probable if lowered.startswith("probabl") else E.Certainty.certain
    )
    subtype = next((value for word, value in _SUBTYPES if word in lowered), None)
    return subtype, certainty


def cause_of_death(cell: str | None) -> E.CauseOfDeath | None:
    lowered = (cell or "").lower()
    if lowered.startswith("not established") and "probable" in lowered:
        return E.CauseOfDeath.possible
    status = state(cell).status
    return {
        "present": E.CauseOfDeath.yes,
        "absent": E.CauseOfDeath.no,
        "NR": E.CauseOfDeath.nr,
        "NA": E.CauseOfDeath.na,
        "NE": E.CauseOfDeath.uncertain,
    }.get(status)


_METHODS = [
    ("magnif", E.ExaminationMethod.magnification_lens),
    ("stereomicroscop", E.ExaminationMethod.stereomicroscope),
    ("sem", E.ExaminationMethod.sem),
    ("micro-ct", E.ExaminationMethod.micro_ct),
    ("radiograph", E.ExaminationMethod.radiograph),
    ("x-ray", E.ExaminationMethod.radiograph),
    ("histolog", E.ExaminationMethod.histology),
    ("macroscop", E.ExaminationMethod.macroscopic),
    ("naked eye", E.ExaminationMethod.macroscopic),
    ("osteological", E.ExaminationMethod.macroscopic),
]


def examination_methods(observation_method: str | None, imaging: str | None) -> list[E.ExaminationMethod] | None:
    found: list[E.ExaminationMethod] = []
    lowered = (observation_method or "").lower()
    for word, value in _METHODS:
        if re.search(rf"\b{re.escape(word)}", lowered) and value not in found:
            found.append(value)
    imaging_state = state(imaging)
    if imaging_state.status == "present" or (imaging and imaging_state.status is None):
        imaging_lower = imaging.lower()
        if "ct" in imaging_lower.split():
            found.append(E.ExaminationMethod.ct)
        if "radiograph" in imaging_lower or "x-ray" in imaging_lower:
            found.append(E.ExaminationMethod.radiograph)
    return found or None


def record_basis(cell: str | None) -> list[E.RecordBasis] | None:
    lowered = (cell or "").lower()
    found = []
    if "article" in lowered or "text" in lowered:
        found.append(E.RecordBasis.source_text)
    if "figure" in lowered or "table" in lowered:
        found.append(E.RecordBasis.source_figure)
    if "supplement" in lowered:
        found.append(E.RecordBasis.supplementary_material)
    return found or None


def fracture_completeness(cell: str | None) -> tuple[E.FractureCompleteness | None, E.Certainty | None]:
    parsed = state(cell)
    text = (cell or "").lower()
    if parsed.status in ("NR", "NA", "NE"):
        return E.FractureCompleteness(parsed.status), None
    if "incomplete" in text:
        return E.FractureCompleteness.incomplete, parsed.certainty
    if "complete" in text:
        return E.FractureCompleteness.complete, parsed.certainty
    return None, None


def fracture_configuration(cell: str | None) -> list[E.FractureConfiguration] | None:
    """Only the leading description counts: 'Oblique — butterfly fracture with … longitudinal lines'
    is oblique + butterfly, not longitudinal."""
    if not cell or state(cell).status in ("NR", "NA", "NE"):
        return None
    head = cell.lower().split(" with ")[0]
    found = [
        value
        for value in E.FractureConfiguration
        if value.value not in ("NR", "NA", "NE") and re.search(rf"\b{value.value}\b", head)
    ]
    return found or None


def fracture_mechanism(cell: str | None) -> E.FractureMechanism | None:
    lowered = (cell or "").lower()
    for value in (E.FractureMechanism.compression, E.FractureMechanism.avulsion, E.FractureMechanism.depression):
        if value.value in lowered:
            return value
    status = state(cell).status
    return E.FractureMechanism(status) if status in ("NR", "NA", "NE") else None


def cross_section(cell: str | None) -> E.CrossSection | None:
    """Template column 'V-shaped cross-section' is a presence flag."""
    status = state(cell).status
    if status == "present":
        return E.CrossSection.v_shaped
    return E.CrossSection(status) if status in ("NR", "NA", "NE") else None


def basis(text: str | None) -> E.Basis | None:
    lowered = (text or "").lower()
    if "derived" in lowered or "measured on" in lowered or "photograph" in lowered:
        return E.Basis.derived
    if "table" in lowered:
        return E.Basis.source_table
    if "figure" in lowered:
        return E.Basis.source_figure
    if "supplement" in lowered:
        return E.Basis.supplementary_material
    if any(word in lowered for word in ("article", "title page", "caption", "authors", "text")):
        return E.Basis.source_text
    if lowered:
        return E.Basis.curator_assessment
    return None


def is_doi(text: str | None) -> bool:
    return bool(text and re.match(r"^10\.\d{4,9}/\S+$", text.strip()))


def is_missing(cell: str | None) -> bool:
    return cell is None or state(cell).status in ("NR", "NA", "NE")
