"""good: the criteria a judgment rests on, stated as relations over criteria the subject itself gives; a
criterion with no source in the subject is not named, so the response cannot import a generic standard."""

from lib.axisConfig import AXIS_KEY_TO_VALUE, axis_token_metadata
from tests.test_predicate_names_unique import _repo_places, duplicated


def _good():
    return AXIS_KEY_TO_VALUE["scope"]["good"]


def test_keeps_the_criteria_focus():
    assert _good().startswith("The response focuses on the criteria by which the subject is judged.")


def test_criteria_come_from_the_subject_with_a_source_and_a_judgment():
    d = _good()
    assert "Let C be the criteria that the subject's own purpose, audience, and context give" in d
    assert "Src(c) the part of them that gives c ∈ C" in d
    assert "j_c(s) the judgment of a state s of the subject under c" in d


def test_meets_is_acceptability_under_one_criterion():
    assert "Meets(s, c) ⇔ j_c(s) is acceptable under c" in _good()


def test_conflict_is_a_change_that_improves_one_and_worsens_another():
    assert "Conf(c, c′) ⇔ some change to s improves j_c(s) and worsens j_c′(s)" in _good()


def test_a_criterion_with_no_source_is_not_named():
    assert "a criterion with no Src(c) in the subject is not in C, and the response does not name one" in _good()


def test_each_conflict_is_ranked_by_the_subject_or_left_open():
    d = _good()
    assert "For each Conf(c, c′), the response names which of c and c′ the subject's purpose, audience, or context ranks higher" in d
    assert "or states that it does not say" in d


def test_leaves_measurement_to_other_tokens():
    d = _good().lower()
    for word in ("metric", "gauge", "measure"):
        assert word not in d, word


def test_names_no_other_token_and_prescribes_no_line_forms():
    d = _good().lower().split()
    for other in ("act", "cause", "check", "cost", "fail", "jobs", "mean", "must", "norm", "percept", "product", "sense", "stable", "struct", "thing", "time", "view"):
        assert other not in d, other
    for form in ("a line '", "'Good:", "'Conf:"):
        assert form not in _good(), form


def test_predicate_names_are_defined_here_alone():
    assert duplicated(_repo_places()) == {}
    for name in ("Meets", "Conf", "Src"):
        assert f"{name}(" in _good(), name


def test_keeps_its_reciprocal_distinctions():
    scope_meta = axis_token_metadata()["scope"]
    targets = {d["token"] for d in scope_meta["good"]["distinctions"]}
    for other in ("gauge", "percept", "mean", "check", "norm"):
        assert other in targets, other
