"""Field-based similarity between a user's lesion and a published lesion (FR-23).

The score compares only what the user actually answered: a field left empty,
uncertain, not reported, not applicable or not assessable is skipped, so it
never counts as a match and never counts against one.

    score = matched weight / weight of the fields the user answered

Weights favour the fields experts look at first; they are fixed here until the
experts review them.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Iterable

# Single-value fields: (attribute, weight). Equal value = match.
SCALAR_WEIGHTS: tuple[tuple[str, float], ...] = (
    ("trauma_category", 3.0),
    ("bone", 3.0),
    ("timing", 2.0),
    ("lesion_pattern", 2.0),
    ("trauma_subtype", 2.0),
    ("portion", 1.0),
    ("healing_present", 1.0),
    ("healing_stage", 1.0),
)
# Multi-value fields: (attribute, weight). Overlap counts in proportion (Jaccard).
LIST_WEIGHTS: tuple[tuple[str, float], ...] = (
    ("aspects", 1.0),
    ("fracture_configuration", 1.0),
)
OBSERVATION_WEIGHT = 1.0

UNKNOWN = frozenset({"NR", "NA", "NE", "uncertain"})
OBSERVED = frozenset({"present", "absent"})


def _value(raw: Any) -> str | None:
    """Plain string for an enum or string, or None when the answer is unknown."""
    if raw is None:
        return None
    value = raw.value if isinstance(raw, Enum) else str(raw)
    return None if value in UNKNOWN else value


def _values(raw: Iterable[Any] | None) -> set[str]:
    return {v for v in (_value(item) for item in raw or []) if v is not None}


def _observations(lesion: Any) -> dict[str, str]:
    """Lesion-level observations scored present or absent, keyed by feature."""
    scored: dict[str, str] = {}
    for obs in getattr(lesion, "observations", None) or []:
        if getattr(obs, "mark_id", None) is not None:
            continue
        status = _value(obs.status)
        feature = _value(obs.feature)
        if feature and status in OBSERVED:
            scored[feature] = status
    return scored


def score_lesion(user: Any, published: Any) -> tuple[float, list[str]]:
    """Return (score in [0, 1], names of the fields that matched)."""
    answered = 0.0
    matched_weight = 0.0
    matched: list[str] = []

    for field, weight in SCALAR_WEIGHTS:
        mine = _value(getattr(user, field, None))
        if mine is None:
            continue
        answered += weight
        if mine == _value(getattr(published, field, None)):
            matched_weight += weight
            matched.append(field)

    for field, weight in LIST_WEIGHTS:
        mine = _values(getattr(user, field, None))
        if not mine:
            continue
        answered += weight
        theirs = _values(getattr(published, field, None))
        overlap = len(mine & theirs) / len(mine | theirs)
        if overlap:
            matched_weight += weight * overlap
            matched.append(field)

    theirs_obs = _observations(published)
    for feature, status in _observations(user).items():
        answered += OBSERVATION_WEIGHT
        if theirs_obs.get(feature) == status:
            matched_weight += OBSERVATION_WEIGHT
            matched.append(f"{feature} ({status})")

    if answered == 0:
        return 0.0, []
    return matched_weight / answered, matched


def rank_lesions(
    user: Any, candidates: Iterable[Any], limit: int, keep_zero: bool = False
) -> list[tuple[Any, float, list[str]]]:
    """Candidates best first, at most `limit`.

    Candidates scoring zero are dropped unless `keep_zero` is set (used when the
    candidates already come from a keyword search, so each is relevant anyway).
    """
    scored = []
    for candidate in candidates:
        score, matched = score_lesion(user, candidate)
        if score > 0 or keep_zero:
            scored.append((candidate, score, matched))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:limit]
