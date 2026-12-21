from __future__ import annotations

from typing import Any

import models.enums as enum_defs
from models.schemas import FieldSource, Lesion, Mark, Measurement, Observation

LESION_CHILDREN = {"marks", "measurements", "observations", "field_sources"}
_MARK_CHILDREN = {"measurements", "observations"}


def build_mark(mark_in: Any, lesion: Lesion) -> Mark:
    """Build a Mark with its own measurements and observations, all tied to `lesion`."""
    mark = Mark(**mark_in.model_dump(exclude=_MARK_CHILDREN))
    for meas_in in mark_in.measurements:
        mark.measurements.append(Measurement(lesion=lesion, **meas_in.model_dump()))
    for obs_in in mark_in.observations:
        mark.observations.append(Observation(lesion=lesion, **obs_in.model_dump()))
    return mark


def build_lesion(
    payload: Any,
    record_source: enum_defs.RecordSource,
    default_interpretation_by: enum_defs.InterpretationBy | None = None,
) -> Lesion:
    """Build a Lesion with its marks, measurements, observations and field sources.

    `payload` is a LesionCreate from either published_cases or user_cases; both share
    the same fields, which mirror the Lesion columns one to one.
    """
    lesion = Lesion(
        record_source=record_source,
        **payload.model_dump(exclude=LESION_CHILDREN),
    )
    if lesion.interpretation_by is None:
        lesion.interpretation_by = default_interpretation_by

    for mark_in in payload.marks:
        lesion.marks.append(build_mark(mark_in, lesion))
    for meas_in in payload.measurements:
        lesion.measurements.append(Measurement(**meas_in.model_dump()))
    for obs_in in payload.observations:
        lesion.observations.append(Observation(**obs_in.model_dump()))
    for source_in in payload.field_sources:
        lesion.field_sources.append(FieldSource(**source_in.model_dump()))

    return lesion
