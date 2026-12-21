from types import SimpleNamespace

import pytest

import models.enums as E
from services.similarity import rank_lesions, score_lesion


def lesion(**fields):
    defaults = dict(
        trauma_category=None,
        bone=None,
        timing=None,
        lesion_pattern=None,
        trauma_subtype=None,
        portion=None,
        healing_present=None,
        healing_stage=None,
        aspects=None,
        fracture_configuration=None,
        observations=[],
    )
    defaults.update(fields)
    return SimpleNamespace(**defaults)


def obs(feature, status, mark_id=None):
    return SimpleNamespace(feature=feature, status=status, mark_id=mark_id)


FEMUR_CUT = dict(
    trauma_category=E.TraumaCategory.sharp_force,
    bone=E.Bone.femur,
    timing=E.Timing.perimortem,
    lesion_pattern=E.LesionPattern.cut_mark,
    trauma_subtype=E.TraumaSubtype.cut_incised,
    portion=E.Portion.diaphysis_middle_third,
    healing_present=E.YesNoNR.no,
    healing_stage=E.HealingStage.none,
    aspects=[E.Aspect.posterior, E.Aspect.medial],
    observations=[obs(E.Feature.visible_cut_marks, E.ObservationStatus.present)],
)


def test_copy_of_published_lesion_scores_one():
    score, matched = score_lesion(lesion(**FEMUR_CUT), lesion(**FEMUR_CUT))
    assert score == 1.0
    assert "bone" in matched and "trauma_category" in matched
    assert "visible cut marks (present)" in matched


def test_unknown_answers_are_skipped():
    published = lesion(**FEMUR_CUT)
    only_bone = lesion(bone=E.Bone.femur)
    bone_plus_unknowns = lesion(
        bone=E.Bone.femur,
        timing=E.Timing.uncertain,
        trauma_category=E.TraumaCategory.nr,
        side=E.Side.ne,
        aspects=[E.Aspect.nr],
        observations=[obs(E.Feature.sclerosis, E.ObservationStatus.ne)],
    )
    assert score_lesion(only_bone, published) == (1.0, ["bone"])
    assert score_lesion(bone_plus_unknowns, published) == (1.0, ["bone"])


def test_empty_lesion_scores_zero():
    assert score_lesion(lesion(), lesion(**FEMUR_CUT)) == (0.0, [])


def test_published_unknown_does_not_match():
    user = lesion(bone=E.Bone.femur, timing=E.Timing.perimortem)
    published = lesion(bone=E.Bone.femur, timing=E.Timing.nr)
    score, matched = score_lesion(user, published)
    # bone (3) matches, timing (2) answered but unmatched
    assert score == pytest.approx(3 / 5)
    assert matched == ["bone"]


def test_list_fields_count_by_overlap():
    user = lesion(aspects=[E.Aspect.posterior, E.Aspect.medial])
    published = lesion(aspects=[E.Aspect.posterior, E.Aspect.lateral])
    score, matched = score_lesion(user, published)
    assert score == pytest.approx(1 / 3)  # 1 shared of 3 distinct aspects
    assert matched == ["aspects"]


def test_observations_need_same_status_and_ignore_mark_level():
    user = lesion(
        observations=[
            obs(E.Feature.sclerosis, E.ObservationStatus.present),
            obs(E.Feature.remodelling, E.ObservationStatus.absent),
            obs(E.Feature.hinging, E.ObservationStatus.present, mark_id="m1"),
        ]
    )
    published = lesion(
        observations=[
            obs(E.Feature.sclerosis, E.ObservationStatus.absent),
            obs(E.Feature.remodelling, E.ObservationStatus.absent),
            obs(E.Feature.hinging, E.ObservationStatus.present),
        ]
    )
    score, matched = score_lesion(user, published)
    assert score == pytest.approx(1 / 2)
    assert matched == ["remodelling (absent)"]


def test_changing_bone_changes_ranking():
    femur = lesion(**FEMUR_CUT, id="femur")
    tibia = lesion(**{**FEMUR_CUT, "bone": E.Bone.tibia}, id="tibia")
    user = lesion(bone=E.Bone.tibia, trauma_category=E.TraumaCategory.sharp_force)

    ranked = rank_lesions(user, [femur, tibia], limit=10)
    assert [c.id for c, _, _ in ranked] == ["tibia", "femur"]

    user.bone = E.Bone.femur
    ranked = rank_lesions(user, [femur, tibia], limit=10)
    assert [c.id for c, _, _ in ranked] == ["femur", "tibia"]


def test_rank_drops_zero_scores_and_respects_limit():
    user = lesion(bone=E.Bone.femur)
    candidates = [lesion(bone=E.Bone.femur, id=i) for i in range(5)] + [lesion(bone=E.Bone.rib, id="rib")]
    ranked = rank_lesions(user, candidates, limit=3)
    assert len(ranked) == 3
    assert all(c.id != "rib" for c, _, _ in ranked)


def test_works_with_plain_strings():
    user = lesion(bone="femur", timing="perimortem")
    published = lesion(bone=E.Bone.femur, timing=E.Timing.perimortem)
    assert score_lesion(user, published)[0] == 1.0


def test_keep_zero_keeps_keyword_hits_best_first():
    user = lesion(bone=E.Bone.femur)
    candidates = [lesion(bone=E.Bone.rib, id="rib"), lesion(bone=E.Bone.femur, id="femur")]
    ranked = rank_lesions(user, candidates, limit=5, keep_zero=True)
    assert [c.id for c, _, _ in ranked] == ["femur", "rib"]


def test_unsaved_draft_scores_like_a_stored_lesion():
    from models.user_cases import LesionCreate, ObservationCreate

    draft = LesionCreate(
        bone="femur",
        timing="perimortem",
        observations=[ObservationCreate(feature="crushing", status="present")],
    )
    published = lesion(
        bone=E.Bone.femur,
        timing=E.Timing.perimortem,
        observations=[SimpleNamespace(feature="crushing", status="present", mark_id=None)],
    )
    assert score_lesion(draft, published) == (1.0, ["bone", "timing", "crushing (present)"])
