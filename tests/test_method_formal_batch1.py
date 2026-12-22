"""pinch and prioritize: each stated as relations over givens the subject supplies. pinch keeps its Margin and
Binding line forms and prioritize its pinned opening sentence; a value the subject does not give is not invented."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["method"][token]


def test_pinch_states_margin_as_limit_minus_demand_and_couples_constraints():
    d = _d("pinch")
    assert d.startswith("The response names every constraint the subject operates under")
    assert "including the limits of whatever must hold, carry out, or receive it" in d
    assert "before assessing any of them" in d
    assert "Let K be those constraints, lim(c) the limit of c ∈ K, dem(c) the demand placed on it" in d
    assert "Marg(c) = lim(c) − dem(c) where both are stated or derivable, otherwise an ordering (tight, moderate, or loose) with a stated reason" in d
    assert "Coupled(c, c′) ⇔ relaxing c reduces Marg(c′)" in d
    assert "Each Coupled pair is named on both lines" in d
    assert "for the constraint with the least Marg" in d


def test_pinch_keeps_its_line_forms():
    d = _d("pinch")
    assert "'Margin: <constraint> — <distance between the demand placed on it and its limit, with the basis for both>'" in d
    assert "'Margin unknown: <constraint> — <what is missing>'" in d
    assert "is not ranked" in d
    assert "'Binding: <constraint> — <what the subject can no longer do once its margin is spent>'" in d
    assert "'Binding: none ranked'" in d


def test_pinch_names_no_other_token():
    d = _d("pinch").lower()
    for other in ("operations", "lever", "boom", "release", "capacity", "latency"):
        assert other not in d, other


def test_prioritize_keeps_its_sentence_and_states_rank_ties_and_the_unranked():
    d = _d("prioritize")
    assert d.startswith("The response ranks the elements of the subject, taken as one set, by a criterion it names before ranking, so the order is explicit.")
    assert "Let E be the elements of the subject, taken as one set, κ the criterion the response names before ranking, and κ(e) the value of e under κ where the subject gives it" in d
    assert "Above(a, b) ⇔ κ(a) > κ(b)" in d
    assert "Tied(a, b) ⇔ κ(a) = κ(b)" in d
    assert "Rank(e) = 1 + the number of elements Above e" in d
    assert "an element for which κ(e) is not given is listed unranked and not placed" in d


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {"pinch": ("Marg", "Coupled"), "prioritize": ("Above", "Tied", "Rank")}
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\(", _d(token)), (token, name)
