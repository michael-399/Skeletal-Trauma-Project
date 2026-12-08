"""Map one template record to API payloads, following docs/data-schema.md section 8."""

from __future__ import annotations

from dataclasses import dataclass, field

import models.enums as E
from models.published_cases import (
    FieldSourceCreate,
    LesionCreate,
    MarkCreate,
    MeasurementCreate,
    ObservationCreate,
    PublicationCreate,
)
from seed import normalize as N
from seed.template import TemplateRecord

# Template column -> Observation feature
OBSERVATION_COLUMNS: dict[str, E.Feature] = {
    "Periosteal callus": E.Feature.periosteal_callus,
    "Repair-related cortical bridging": E.Feature.cortical_bridging,
    "Repair-related resorption of the margins": E.Feature.margin_resorption,
    "Healing of the cortical cavity": E.Feature.cortical_cavity_healing,
    "Restoration of cortical continuity through healing": E.Feature.cortical_continuity_restored,
    "Repair-related remodelling": E.Feature.remodelling,
    "Endosteal callus": E.Feature.endosteal_callus,
    "Reorganisation of the medullary canal": E.Feature.medullary_canal_reorganisation,
    "Obliteration of the medullary canal": E.Feature.medullary_canal_obliteration,
    "Visible fracture line": E.Feature.visible_fracture_line,
    "Sclerosis": E.Feature.sclerosis,
    "Malunion": E.Feature.malunion,
    "Non-union": E.Feature.non_union,
    "Pseudoarthrosis": E.Feature.pseudoarthrosis,
    "Secondary infection": E.Feature.secondary_infection,
    "Visible cut marks": E.Feature.visible_cut_marks,
    "Associated fracture lines": E.Feature.associated_fracture_lines,
    "Impaction": E.Feature.impaction,
    "Crushing": E.Feature.crushing,
    "Hinging": E.Feature.hinging,
    "Peeling": E.Feature.peeling,
    "Segmental fracture": E.Feature.segmental_fracture,
    "Colour differences": E.Feature.colour_differences,
    "Puncture injury": E.Feature.puncture,
    "Chop injury": E.Feature.chop,
    "Cut injury": E.Feature.cut,
    "Stab-and-cut injury": E.Feature.stab_and_cut,
    "Patterned blunt-force injury": E.Feature.patterned_blunt_force,
    "Spider-web blunt-force injury": E.Feature.spider_web_blunt_force,
    "Projectile injury": E.Feature.projectile,
}

# Template column -> lesion-level Measurement quantity and unit
MEASUREMENT_COLUMNS: dict[str, tuple[E.Quantity, E.MeasurementUnit]] = {
    "Total bone length": (E.Quantity.total_bone_length, E.MeasurementUnit.mm),
    "Lesion position": (E.Quantity.lesion_position, E.MeasurementUnit.mm),
    "Percentage lesion position": (E.Quantity.lesion_position_percent, E.MeasurementUnit.percent),
    "Fracture-line length": (E.Quantity.fracture_line_extent, E.MeasurementUnit.mm),
    "Longitudinal extent": (E.Quantity.longitudinal_extent, E.MeasurementUnit.mm),
    "Callus length": (E.Quantity.callus_length, E.MeasurementUnit.mm),
    "Maximum callus width": (E.Quantity.callus_width, E.MeasurementUnit.mm),
    "Normal diameter": (E.Quantity.normal_diameter, E.MeasurementUnit.mm),
    "Diameter at callus": (E.Quantity.diameter_at_callus, E.MeasurementUnit.mm),
    "Shortening": (E.Quantity.shortening, E.MeasurementUnit.mm),
    "Displacement": (E.Quantity.displacement, E.MeasurementUnit.mm),
    "Angulation": (E.Quantity.angulation, E.MeasurementUnit.deg),
    "Rotation": (E.Quantity.rotation, E.MeasurementUnit.deg),
    "Surface area involved": (E.Quantity.area, E.MeasurementUnit.mm2),
    "Circumference involved": (E.Quantity.circumference_involved, E.MeasurementUnit.percent),
    "Volume": (E.Quantity.volume, E.MeasurementUnit.mm3),
    "Number of fragments or flakes": (E.Quantity.fragment_count, E.MeasurementUnit.count),
}

MARK_MEASUREMENTS = {
    "Length (mm)": E.Quantity.length,
    "Width (mm)": E.Quantity.width,
    "Maximum depth (mm)": E.Quantity.depth,
}
MARK_PREFIXES = ("S01", "S02")

# Columns stored in a Lesion or Individual field (for Field source rows)
FIELD_COLUMNS: dict[str, str] = {
    "Trauma ID": "case_ref",
    "Case ID": "individual.label",
    "Individual": "individual.label",
    "Article/Book": "publication.title",
    "Authors": "publication.authors",
    "DOI": "publication.doi",
    "Reference": "publication.citation",
    "Photo ID": "image.photo_ref",
    "Sex": "individual.sex",
    "Age at death": "individual.age_text",
    "Site": "individual.site",
    "Chronology": "individual.chronology_text",
    "Bone and side": "bone",
    "Anatomical portion": "portion",
    "Surface": "aspects",
    "Position along the bone": "location_text",
    "Joint involvement": "joint_involvement",
    "Preservation of the photographed specimen": "preservation_text",
    "Authors’ observation method": "examination_methods",
    "Documentation used for this record": "record_basis",
    "Radiograph / CT of the lesion": "examination_methods",
    "Associated image": "image.figure_ref",
    "Photographic scale": "image.has_scale",
    "Lesion timing": "timing",
    "Macroscopic healing": "healing_present",
    "Healing stage": "healing_stage",
    "Number of cut marks": "mark_count",
    "Number of traumatic events": "event_count",
    "Complete / incomplete fracture": "fracture_completeness",
    "Transverse / oblique / spiral / longitudinal": "fracture_configuration",
    "Comminution": "fragmentation",
    "Plastic deformation": "deformation",
    "Compression / avulsion / depression": "fracture_mechanism",
    "Orientation of marks": "mark.orientation_text",
    "Margins": "mark.margins",
    "Surface / floor": "mark.floor_text",
    "Flaking — detachment of cortical flakes": "mark.flaking",
    "V-shaped cross-section": "mark.cross_section",
    "General category": "trauma_category",
    "Specific subtype": "trauma_subtype",
    "Proposed weapon/tool": "instrument_text",
    "Proposed mechanism": "dynamics_text",
    "Proposed assailant handedness": "dynamics_text",
    "Possible vascular involvement": "vascular_involvement_text",
    "Established cause of death": "cause_of_death",
    "Other skeletal trauma in the same individual": "individual.other_trauma",
    "DESCRIPTIVE DIAGNOSIS": "interpretation_text",
    "ALTERNATIVE DIAGNOSIS": "alternative_diagnosis_text",
}
# Derived from category + bone, not stored (docs/data-schema.md section 8)
DERIVED_COLUMNS = {"Blunt-force injury to the vertebral column", "Blunt-force injury to the post-cranium"}

_KNOWN = (
    set(OBSERVATION_COLUMNS) | set(MEASUREMENT_COLUMNS) | set(FIELD_COLUMNS) | DERIVED_COLUMNS
)

_LESION_PATTERN = {
    E.TraumaSubtype.cut_incised: E.LesionPattern.cut_mark,
    E.TraumaSubtype.stab_and_cut: E.LesionPattern.cut_mark,
    E.TraumaSubtype.stab_puncture: E.LesionPattern.puncture,
    E.TraumaSubtype.chop: E.LesionPattern.chop_mark,
    E.TraumaSubtype.saw: E.LesionPattern.cut_mark,
    E.TraumaSubtype.depressed_fracture: E.LesionPattern.depressed_fracture,
    E.TraumaSubtype.patterned_depressed_fracture: E.LesionPattern.depressed_fracture,
    E.TraumaSubtype.spider_web_fracture: E.LesionPattern.radiating_fracture,
    E.TraumaSubtype.linear_fracture: E.LesionPattern.linear_fracture,
    E.TraumaSubtype.comminuted_fracture: E.LesionPattern.comminuted_fracture,
    E.TraumaSubtype.gunshot: E.LesionPattern.projectile_wound,
    E.TraumaSubtype.arrowhead: E.LesionPattern.projectile_wound,
}

_MARGIN_WORDS = [
    ("sharp", E.Margin.sharp),
    ("rough", E.Margin.roughened),
    ("jagged", E.Margin.irregular),
    ("irregular", E.Margin.irregular),
    ("smooth", E.Margin.smoothed),
    ("bevel", E.Margin.bevelled),
    ("polish", E.Margin.polished),
]


@dataclass
class MappedRecord:
    trauma_id: str
    publication_key: str
    publication: PublicationCreate
    individual: dict
    lesion: LesionCreate
    photo_id: str | None
    figure_ref: str | None
    has_scale: E.YesNo | None
    warnings: list[str] = field(default_factory=list)
    placeholder: bool = False


class _Row:
    """Cell access that records every value which could not be mapped to a vocabulary."""

    def __init__(self, record: TemplateRecord) -> None:
        self.cells = record.cells
        self.warnings: list[str] = []

    def __getitem__(self, column: str) -> str | None:
        return self.cells.get(column)

    def text(self, column: str) -> str | None:
        """Verbatim value, or None when the template marks it as not reported / applicable / assessable."""
        value = self.cells.get(column)
        return None if N.is_missing(value) else value

    def unmapped(self, column: str, kept_in: str) -> None:
        value = self.cells.get(column)
        if value and not N.is_missing(value):
            self.warnings.append(f"{column}: '{value}' not mapped to a vocabulary value; kept in {kept_in}")


def _join(*parts: str | None, sep: str = ". ") -> str | None:
    joined = sep.join(p.rstrip(".") for p in parts if p)
    return joined or None


def _labelled(row: _Row, *columns: str) -> str | None:
    return _join(*(f"{c}: {row.text(c)}" for c in columns if row.text(c)))


def publication_key(record: TemplateRecord) -> str:
    doi = record.cells.get("DOI")
    return doi.strip() if N.is_doi(doi) else (record.cells.get("Article/Book") or record.trauma_id)


def map_record(record: TemplateRecord, publication_overrides: dict | None = None) -> MappedRecord:
    row = _Row(record)
    trauma_id = record.trauma_id
    overrides = publication_overrides or {}

    unknown = [c for c in record.cells if c not in _KNOWN and not c.startswith(MARK_PREFIXES)]
    extra_columns = [c for c in unknown if row.text(c)]

    # Publication
    authors = row["Authors"]
    year = overrides.get("year")
    title = overrides.get("title") or row["Article/Book"]
    doi = row["DOI"] if N.is_doi(row["DOI"]) else None
    citation = overrides.get("citation") or _join(
        f"{authors} ({year or 'n.d.'})" if authors else None, title
    ) or trauma_id
    publication = PublicationCreate(
        citation=citation,
        authors=authors,
        year=year,
        title=title,
        journal=overrides.get("journal"),
        doi=doi,
    )

    # Individual
    case_id = row.text("Case ID")
    site = row.text("Site")
    start, end = N.chronology(row["Chronology"])
    if row.text("Chronology") and start is None:
        row.unmapped("Chronology", "chronology_text only")
    sex = N.sex(row["Sex"])
    if sex is None:
        row.unmapped("Sex", "nothing (unknown value)")
    individual = {
        "label": case_id or f"{trauma_id} (individual not reported)",
        "sex": sex,
        "age_category": N.age_category(row["Age at death"]),
        "age_text": row.text("Age at death"),
        "site": site,
        "country": site.split("—")[-1].strip() if site and "—" in site else None,
        "chronology_text": row.text("Chronology"),
        "chronology_start_year": start,
        "chronology_end_year": end,
        "other_trauma": row["Other skeletal trauma in the same individual"],
    }

    # Location
    location = N.bone_side(row["Bone and side"])
    if location.bone is None:
        row.unmapped("Bone and side", "location_text")
    portion = N.portion(row["Anatomical portion"]) or N.portion(row["Position along the bone"])
    location_text = _join(
        f"Bone and side: {row['Bone and side']}" if location.remainder or location.bone is None else None,
        _labelled(row, "Anatomical portion", "Surface", "Position along the bone"),
    )

    # Classification
    category = N.trauma_category(row["General category"])
    if category is None:
        row.unmapped("General category", "interpretation_text")
    subtype, subtype_certainty = N.trauma_subtype(row["Specific subtype"])
    if subtype is None:
        row.unmapped("Specific subtype", "interpretation_text")
    timing, timing_certainty = N.timing(row["Lesion timing"])
    if timing is None:
        row.unmapped("Lesion timing", "nothing (unknown value)")
    completeness, _ = N.fracture_completeness(row["Complete / incomplete fracture"])
    mark_count, mark_count_status = N.count(row["Number of cut marks"])
    event_count, event_count_status = N.count(row["Number of traumatic events"])

    healing_present = N.yes_no(row["Macroscopic healing"])
    healing_stage = N.healing_stage(row["Healing stage"])
    if healing_present == E.YesNoNR.no and healing_stage not in (None, E.HealingStage.na, E.HealingStage.none):
        healing_stage = E.HealingStage.na

    observations = []
    for column, feature in OBSERVATION_COLUMNS.items():
        if row[column] is None:
            continue
        parsed = N.observation_status(row[column])
        observations.append(
            ObservationCreate(feature=feature, status=parsed.status, certainty=parsed.certainty, note=parsed.note)
        )

    measurements = []
    for column, (quantity, unit) in MEASUREMENT_COLUMNS.items():
        if row[column] is None:
            continue
        parsed = N.number(row[column])
        measurements.append(
            MeasurementCreate(quantity=quantity, value=parsed.value, unit=unit, status=parsed.status, note=parsed.note)
        )

    marks = _marks(row)

    lesion = LesionCreate(
        case_ref=trauma_id,
        bone=location.bone,
        element_text=location.element,
        side=location.side,
        portion=portion,
        aspects=N.aspects(row["Surface"]),
        joint_involvement=N.yes_no(row["Joint involvement"]) or E.YesNoNR.nr,
        location_text=location_text,
        examination_methods=N.examination_methods(
            row["Authors’ observation method"], row["Radiograph / CT of the lesion"]
        ),
        preservation_text=row.text("Preservation of the photographed specimen"),
        record_basis=N.record_basis(row["Documentation used for this record"]),
        lesion_pattern=_LESION_PATTERN.get(subtype, E.LesionPattern.other if subtype else None),
        mark_count=mark_count,
        mark_count_status=mark_count_status,
        event_count=event_count,
        event_count_status=event_count_status,
        fragmentation=N.yes_no(row["Comminution"]) or E.YesNoNR.nr,
        deformation=N.yes_no(row["Plastic deformation"]) or E.YesNoNR.nr,
        fracture_completeness=completeness,
        fracture_configuration=N.fracture_configuration(row["Transverse / oblique / spiral / longitudinal"]),
        fracture_mechanism=N.fracture_mechanism(row["Compression / avulsion / depression"]),
        morphology_text=_join(
            _labelled(row, "Transverse / oblique / spiral / longitudinal", "Complete / incomplete fracture"),
            None if marks else _labelled(row, "Orientation of marks", "Margins", "Surface / floor"),
            _labelled(row, *extra_columns),
        ),
        timing=timing,
        timing_certainty=timing_certainty,
        healing_present=healing_present or E.YesNoNR.nr,
        healing_stage=healing_stage,
        trauma_category=category,
        trauma_subtype=subtype,
        classification_certainty=subtype_certainty,
        instrument_text=row.text("Proposed weapon/tool"),
        dynamics_text=_labelled(row, "Proposed mechanism", "Proposed assailant handedness"),
        vascular_involvement_text=row.text("Possible vascular involvement"),
        cause_of_death=N.cause_of_death(row["Established cause of death"]) or E.CauseOfDeath.nr,
        interpretation_by=E.InterpretationBy.source_authors,
        interpretation_text=_join(
            f"General category: {row['General category']}" if category is None else None,
            f"Specific subtype: {row['Specific subtype']}" if row["Specific subtype"] else None,
            row.text("DESCRIPTIVE DIAGNOSIS"),
        ),
        alternative_diagnosis_text=row.text("ALTERNATIVE DIAGNOSIS"),
        marks=marks,
        measurements=measurements,
        observations=observations,
        field_sources=_field_sources(record),
    )

    scale = N.state(row["Photographic scale"]).status
    return MappedRecord(
        trauma_id=trauma_id,
        publication_key=publication_key(record),
        publication=publication,
        individual=individual,
        lesion=lesion,
        photo_id=row.text("Photo ID"),
        figure_ref=row.text("Associated image"),
        has_scale={"present": E.YesNo.yes, "absent": E.YesNo.no}.get(scale),
        warnings=row.warnings,
    )


def _marks(row: _Row) -> list[MarkCreate]:
    marks = []
    for prefix in MARK_PREFIXES:
        mark_id = row.text(f"{prefix} — Mark ID")
        if not mark_id:
            continue
        first = not marks
        order = N.number(row[f"{prefix} — Order of production"])
        measurements = []
        for suffix, quantity in MARK_MEASUREMENTS.items():
            cell = row[f"{prefix} — {suffix}"]
            if cell is None:
                continue
            parsed = N.number(cell)
            note = parsed.note or ("maximum" if quantity == E.Quantity.depth and parsed.value is not None else None)
            measurements.append(
                MeasurementCreate(
                    quantity=quantity, value=parsed.value, unit=E.MeasurementUnit.mm, status=parsed.status, note=note
                )
            )
        margins_text = row.text("Margins") if first else None
        margins = [v for word, v in _MARGIN_WORDS if margins_text and word in margins_text.lower()]
        marks.append(
            MarkCreate(
                label=mark_id,
                orientation_text=row.text(f"{prefix} — Orientation") or (row.text("Orientation of marks") if first else None),
                cross_section=N.cross_section(row[f"{prefix} — V-shaped cross-section"])
                or (N.cross_section(row["V-shaped cross-section"]) if first else None),
                floor_text=row.text("Surface / floor") if first else None,
                margins=list(dict.fromkeys(margins)) or None,
                flaking=(N.yes_no(row["Flaking — detachment of cortical flakes"]) if first else None) or E.YesNoNR.nr,
                description_text=f"Margins: {margins_text}" if margins_text else None,
                production_order=int(order.value) if order.value is not None and order.value >= 1 else None,
                relationship_text=row.text(f"{prefix} — Relationship to the other mark"),
                measurements=measurements,
            )
        )
    return marks


def _field_name(column: str) -> str:
    if column in OBSERVATION_COLUMNS:
        return f"observation:{OBSERVATION_COLUMNS[column].value}"
    if column in MEASUREMENT_COLUMNS:
        return f"measurement:{MEASUREMENT_COLUMNS[column][0].value}"
    for prefix in MARK_PREFIXES:
        if column.startswith(prefix):
            suffix = column.split("—", 1)[-1].strip()
            if suffix in MARK_MEASUREMENTS:
                return f"mark {prefix} measurement:{MARK_MEASUREMENTS[suffix].value}"
            return f"mark {prefix}: {suffix}"
    return FIELD_COLUMNS.get(column, f"template: {column}")


def _field_sources(record: TemplateRecord) -> list[FieldSourceCreate]:
    return [
        FieldSourceCreate(field=_field_name(column), basis=N.basis(text), basis_text=text)
        for column, text in record.legend.items()
    ]

