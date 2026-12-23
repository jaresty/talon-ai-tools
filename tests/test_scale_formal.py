"""scale: how a quantity depends on the size or count of the subject, stated as relations over a driver with a
meaningful zero. Magnitude moved to amount and change over an interval to pace; a relation whose terms the subject
does not give is undefined."""

import re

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


def test_asks_how_a_quantity_depends_on_a_size_or_count_driver():
    d = _scale()
    assert d.startswith("The response focuses on how a quantity depends on the size or count of the subject.")
    assert "Let q be a quantity, n a driver the subject gives that has a meaningful zero, such as a size or a count, and v_q(n) the value of q when the driver is n" in d


def test_gain_and_the_growth_classes_and_the_knee_are_kept():
    d = _scale()
    assert "Gain(q, n, k) = v_q(k·n) / v_q(n) for k > 1, the factor by which q changes when n is multiplied by k" in d
    assert "Lin(q) ⇔ Gain(q, n, k) = k across the range" in d
    assert "Sub(q) ⇔ Gain(q, n, k) < k across the range" in d
    assert "Sup(q) ⇔ Gain(q, n, k) > k across the range" in d
    assert "Knee(q, n*) ⇔ q is Lin, Sub, or Sup below n* and a different one of the three above it" in d


def test_a_driver_without_a_zero_is_not_used_and_missing_terms_are_undefined():
    d = _scale()
    assert "a driver without a meaningful zero is not used" in d
    assert "a relation whose terms the subject does not give is undefined" in d


def test_magnitude_and_per_unit_left_for_amount():
    d = _scale()
    for gone in ("Per(", "Val(", "order of magnitude", "magnitude of the subject"):
        assert gone not in d, gone


def test_names_no_other_token_and_prescribes_no_line_form():
    d = _scale()
    for other in ("amount", "pace", "cost", "struct", "thing", "fail", "stable", "lever", "time", "grove"):
        assert not re.search(rf"(?<![A-Za-z]){other}(?![A-Za-z])", d), other
    for form in ("a line '", "'Scale:", "'Knee:"):
        assert form not in d, form


def test_predicate_names_are_defined_here_alone():
    assert duplicated(_repo_places()) == {}
    for name in ("Gain", "Lin", "Sub", "Sup", "Knee"):
        assert re.search(rf"(?<![A-Za-z_]){name}\(", _scale()), name


def test_label_kanji_routing_and_heuristics():
    assert AXIS_KEY_TO_LABEL["scope"]["scale"] == "How a quantity depends on size or count"
    assert AXIS_KEY_TO_KANJI["scope"]["scale"] == "倍"
    assert AXIS_KEY_TO_ROUTING_CONCEPT["scope"]["scale"] == "Growth with size"
    heur = axis_token_metadata()["scope"]["scale"]["heuristics"]
    assert "how does this scale" in heur and "what happens at ten times the size" in heur
    for moved in ("how big is it", "how many are there", "orders of magnitude", "amount per unit"):
        assert moved not in heur, moved


def test_reciprocal_distinctions_with_its_neighbours():
    scope_meta = axis_token_metadata()["scope"]
    targets = {d["token"] for d in scope_meta["scale"]["distinctions"]}
    for other in ("amount", "pace", "cost", "fail", "stable"):
        assert other in targets, other
        assert "scale" in {d["token"] for d in scope_meta[other]["distinctions"]}, other
