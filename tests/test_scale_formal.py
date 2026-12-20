"""scale: magnitude stated as relations over the quantities of the subject and one varied driver; a
relation whose terms the subject does not give is undefined, so the response cannot supply a value."""

from lib.axisConfig import (
    AXIS_KEY_TO_KANJI,
    AXIS_KEY_TO_LABEL,
    AXIS_KEY_TO_ROUTING_CONCEPT,
    AXIS_KEY_TO_VALUE,
    axis_token_metadata,
)
from tests.test_predicate_names_unique import _repo_places, duplicated


def _scale():
    return AXIS_KEY_TO_VALUE["scope"]["scale"]


def test_keeps_the_magnitude_focus():
    assert _scale().startswith("The response focuses on the magnitude of the subject.")


def test_quantities_driver_and_value_are_the_only_givens():
    d = _scale()
    assert "Let Q be the quantities of the subject that have a size, count, or amount" in d
    assert "n the quantity whose value the response varies" in d
    assert "v_q(n) the value of q ∈ Q when n is the driver's value, in the unit the subject gives" in d


def test_gain_is_the_factor_for_a_multiple_of_the_driver():
    assert "Gain(q, n, k) = v_q(k·n) / v_q(n) for k > 1, the factor by which q changes when n is multiplied by k" in _scale()


def test_growth_classes_compare_gain_with_the_multiple():
    d = _scale()
    assert "Lin(q) ⇔ Gain(q, n, k) = k across the range" in d
    assert "Sub(q) ⇔ Gain(q, n, k) < k across the range" in d
    assert "Sup(q) ⇔ Gain(q, n, k) > k across the range" in d


def test_per_unit_amount():
    assert "Per(q, n) = v_q(n) / n, the amount of q for each unit of n" in _scale()


def test_knee_is_a_change_of_growth_class():
    assert "Knee(q, n*) ⇔ q is Lin, Sub, or Sup below n* and a different one of the three above it" in _scale()


def test_terms_the_subject_does_not_give_are_undefined():
    d = _scale()
    assert "A relation whose terms the subject does not give is undefined for q" in d
    assert "states no figure it was not given" in d


def test_names_no_other_token_and_prescribes_no_line_forms():
    d = _scale()
    for other in ("edges", "cause", "cost", "struct", "thing", "fail", "stable", "lag", "time"):
        assert other not in d.lower().split(), other
    for form in ("a line '", "'Scale:", "'Knee:"):
        assert form not in d, form


def test_predicate_names_are_defined_here_alone():
    assert duplicated(_repo_places()) == {}
    for name in ("Gain", "Lin", "Sub", "Sup", "Per", "Knee"):
        assert f"{name}(" in _scale(), name


def test_label_kanji_and_routing_concept():
    assert AXIS_KEY_TO_LABEL["scope"]["scale"] == "How much, how many, and how that changes with size"
    assert AXIS_KEY_TO_KANJI["scope"]["scale"] == "量"
    assert AXIS_KEY_TO_ROUTING_CONCEPT["scope"]["scale"] == "Magnitude and growth"


def test_reciprocal_distinctions_with_neighbours():
    """scale and the tokens it is read against (cost, time, struct, thing, fail, stable) name each other."""
    scope_meta = axis_token_metadata()["scope"]
    targets = {d["token"] for d in scope_meta["scale"]["distinctions"]}
    for other in ("cost", "time", "struct", "thing", "fail", "stable"):
        assert other in targets, other
        assert "scale" in {d["token"] for d in scope_meta[other]["distinctions"]}, other


def test_has_heuristics():
    assert axis_token_metadata()["scope"]["scale"]["heuristics"]
