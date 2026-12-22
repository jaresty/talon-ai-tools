"""pinch+winnow: the interaction exists only when both are present, so it lives in a composition entry. pinch's
binding constraint supplies winnow's budget; neither definition names the other, and the entry defines no predicate."""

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


def test_the_binding_constraints_margin_is_the_budget_in_its_own_unit():
    p = _entry()["prose"]
    assert "pinch's result precedes winnow's selection, and b is the constraint named on pinch's 'Binding' line" in p
    assert "B is Marg(b), in the unit of the resource b limits, and each candidate's cost is stated in that unit" in p


def test_no_budget_is_derived_where_it_cannot_be_stated():
    p = _entry()["prose"]
    assert "where a candidate's cost cannot be stated in that unit, B is undefined for it" in p
    assert "'Binding: none ranked' derives no B, so winnow takes its no-budget mode" in p


def test_funding_keeps_every_coupled_margin_at_or_above_zero():
    p = _entry()["prose"]
    assert "Fund(F) must also leave Marg(c′) at or above zero for every c′ with Coupled(b, c′)" in p
    assert "a candidate that would take it below zero is skipped and named in Lost" in p


def test_the_entry_defines_nothing_and_neither_definition_names_the_other():
    assert duplicated(_repo_places()) == {}
    owners = definers(_repo_places())
    assert not [name for name, places in owners.items() if "composition:pinch+winnow" in places]
    assert "winnow" not in AXIS_KEY_TO_VALUE["method"]["pinch"].lower().split()
    assert "pinch" not in AXIS_KEY_TO_VALUE["method"]["winnow"].lower().split()
