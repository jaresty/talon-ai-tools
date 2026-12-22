"""pinch+winnow: the interaction exists only when both are present, so it lives in a composition entry. pinch's
binding constraint sets the cost winnow scores against, the margins rule out forms that overspend, and a joint
total is reported only where consumption adds. No candidate is dropped or chosen; neither definition names the other."""

from lib.axisConfig import AXIS_KEY_TO_VALUE
from lib.compositionConfig import COMPOSITIONS
from tests.test_predicate_names_unique import _repo_places, definers, duplicated


def _entry():
    found = [c for c in COMPOSITIONS if c["name"] == "pinch+winnow"]
    assert len(found) == 1, "pinch+winnow entry must exist exactly once"
    return found[0]


def test_the_entry_names_both_tokens_and_has_one_key_for_the_pair():
    e = _entry()
    assert e["tokens"] == ["pinch", "winnow"]
    assert e["prose"].startswith("When pinch and winnow are both active,")
    assert not [c for c in COMPOSITIONS if c["name"] == "winnow+pinch"]


def test_pinch_runs_first_and_its_binding_resource_is_the_cost_winnow_scores_against():
    p = _entry()["prose"]
    assert "pinch's result precedes winnow's resizing, and b is the constraint named on pinch's 'Binding' line" in p
    assert "Score(f) takes use_b(f) as the cost of f, in the unit of the resource b limits, leaving out the value of the best forgone alternative, which that resource already prices" in p


def test_a_form_is_feasible_only_within_every_given_margin():
    p = _entry()["prose"]
    assert "A form is feasible only if use_k(f) does not exceed Marg(k) for every k whose use_k(f) is given" in p
    assert "winnow takes Best(c) among the feasible Worth forms of c, and Idle(c) holds when there is none" in p


def test_falls_back_to_total_cost_and_applies_no_test_where_nothing_binds():
    p = _entry()["prose"]
    assert "where use_b(f) is not given, the total cost is used" in p
    assert "'Binding: none ranked' applies no feasibility test and leaves the cost as total cost" in p


def test_the_joint_sum_is_reported_only_where_consumption_adds_and_chooses_nothing():
    p = _entry()["prose"]
    assert "Where the amounts of r consumed by different candidates add, the response also states the sum of use_k over the Best forms of all candidates and the amount by which it exceeds Marg(k), naming the candidates that contribute" in p
    assert "where they do not add, that sum is undefined for r and the response says so" in p
    assert "Neither the sum nor the overshoot drops or ranks any candidate" in p


def test_the_entry_defines_nothing_and_neither_definition_names_the_other():
    assert duplicated(_repo_places()) == {}
    owners = definers(_repo_places())
    assert not [name for name, places in owners.items() if "composition:pinch+winnow" in places]
    assert "winnow" not in AXIS_KEY_TO_VALUE["method"]["pinch"].lower().split()
    assert "pinch" not in AXIS_KEY_TO_VALUE["method"]["winnow"].lower().split()
