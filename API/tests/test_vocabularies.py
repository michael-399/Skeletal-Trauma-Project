import pytest
from pydantic import ValidationError

import models.enums as E
from models.user_cases import LesionUpdate
from routers.vocabularies import build_vocabularies


def test_vocabularies_cover_form_fields_with_missing_labels():
    vocab = build_vocabularies().vocabularies
    bones = {opt.value: opt.name for opt in vocab["bone"]}
    assert bones["femur"] == "femur"
    assert bones["NR"] == "Not reported"
    assert bones["NE"] == "Not assessable"
    assert len(vocab["feature"]) == len(E.Feature)


def test_subtype_hierarchy_uses_valid_values():
    hierarchy = build_vocabularies().hierarchies["trauma_subtype_by_category"]
    categories = {c.value for c in E.TraumaCategory}
    subtypes = {s.value for s in E.TraumaSubtype}
    assert set(hierarchy) <= categories
    assert all(set(values) <= subtypes for values in hierarchy.values())
    assert "cut (incised)" in hierarchy["sharp force"]


def test_lesion_update_rejects_duplicate_observations():
    with pytest.raises(ValidationError):
        LesionUpdate(
            observations=[
                {"feature": "sclerosis", "status": "present"},
                {"feature": "sclerosis", "status": "absent"},
            ]
        )


def test_lesion_update_without_lists_keeps_children():
    update = LesionUpdate(bone="femur")
    assert update.marks is None and update.measurements is None and update.observations is None
