"""winnow with an optional budget: without one it keeps the single best candidate as before; with one the subject
gives, it funds Worth candidates in descending Score while each fits, names the first it cannot fund, and prices
scarcity by the budget alone, so the forgone-alternative term leaves Cost. A budget is never invented."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE, axis_token_metadata
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d():
    return AXIS_KEY_TO_VALUE["method"]["winnow"]


def test_the_single_best_choice_is_kept_for_when_no_budget_is_given():
    d = _d()
    assert "keeping, when no budget is given, the candidate whose expected decision-value is greatest relative to its total cost and dropping the rest" in d
    assert "Choose(c) ⇔ Worth(c) and Score(c) is the greatest among the candidates" in d
    assert "With no B the response selects the one candidate with Choose" in d


def test_the_forgone_alternative_is_priced_by_the_budget_alone_when_one_is_given():
    d = _d()
    assert "and, when no budget is given, the value of the best forgone alternative" in d
    assert "Cost(c) then omits the value of the best forgone alternative, which B already prices" in d


def test_a_budget_funds_worth_candidates_in_descending_score_and_names_the_brink():
    d = _d()
    assert "B the budget on total cost the subject gives, if any" in d
    assert "Fits(c, F) ⇔ Cost(c) does not exceed B less the total Cost of the candidates in F" in d
    assert "Fund(F) ⇔ F lists the Worth candidates in descending Score, each included when Fits(c, F) holds for the candidates listed before it and skipped otherwise" in d
    assert "Brink = the first Worth candidate Fund skips" in d
    assert "Lost(c) ⇔ c is Worth and not in Fund" in d
    assert "with B it states Fund, Brink, each Lost candidate with its V, and how Fund would change if B moved by Cost(Brink)" in d


def test_a_budget_is_never_invented_and_the_pinned_gates_stay():
    d = _d()
    assert "a budget is never invented" in d
    for kept in ("states their count as a numeral", "value-over-cost score", "Taking no action is always among the candidates", "Idle(C) ⇔ no candidate is Worth, and then the response selects taking no action"):
        assert kept in d, kept


def test_names_no_other_token():
    d = _d().lower()
    for other in ("pick", "prune", "earn", "collapse", "atomic", "pilot", "pinch", "prioritize"):
        assert not re.search(rf"\b{other}\b", d), other


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    for name in ("Fits", "Fund", "Brink", "Lost"):
        assert re.search(rf"(?<![A-Za-z_]){name}[ (]", _d()), name


def test_routing_and_reciprocal_distinction_with_the_constraint_token():
    meta = axis_token_metadata()["method"]
    heur = meta["winnow"]["heuristics"]
    assert "what fits within the budget" in heur and "where is the cut line" in heur
    assert "pinch" in {x["token"] for x in meta["winnow"]["distinctions"]}
    assert "winnow" in {x["token"] for x in meta["pinch"]["distinctions"]}
