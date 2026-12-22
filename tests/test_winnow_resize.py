"""winnow: resize each candidate to the form with the best value over cost, and stop there. It does not rank, select
or fund among candidates, so the budget, the cut line and the pinch link left with the choosing."""

import re

from lib.axisConfig import AXIS_KEY_TO_LABEL, AXIS_KEY_TO_ROUTING_CONCEPT, AXIS_KEY_TO_VALUE, axis_token_metadata
from lib.compositionConfig import COMPOSITIONS
from tests.test_predicate_names_unique import _repo_places, definers, duplicated


def _d():
    return AXIS_KEY_TO_VALUE["method"]["winnow"]


def test_keeps_its_opening_and_names_the_score_that_sizes_each_candidate():
    d = _d()
    assert d.startswith("The response first lists each candidate under consideration and states their count as a numeral, then resizes each candidate")
    assert "resizes each candidate to the form with the greatest value-over-cost score that the response must name" in d
    assert "the value of the best forgone alternative" in d


def test_states_the_per_candidate_relations_and_nothing_across_candidates():
    d = _d()
    assert "Score(f) = V(f) / Cost(f)" in d
    assert "Worth(f) ⇔ V(f) > Cost(f)" in d
    assert "Best(c) = the Worth form of c with the greatest Score(f)" in d
    assert "Idle(c) ⇔ no form of c is Worth" in d
    assert "The response does not rank, select, or fund among the candidates" in d
    for gone in ("Fund", "Brink", "Lost", "Choose", "Fits"):
        assert gone not in d, gone
    assert "budget" not in d.lower()


def test_a_candidate_worth_no_form_is_reported_and_neither_dropped_nor_compared():
    d = _d()
    assert "reports that taking no action is the best form" in d
    assert "neither dropped nor compared with the others" in d
    assert "A value or cost the subject does not give is stated as unknown and not estimated into the score" in d


def test_label_routing_and_heuristics_describe_resizing_only():
    meta = axis_token_metadata()["method"]["winnow"]
    assert AXIS_KEY_TO_LABEL["method"]["winnow"] == "Resize each candidate to its best value-over-cost form"
    assert AXIS_KEY_TO_ROUTING_CONCEPT["method"]["winnow"] == "Resize each candidate to its best value per cost"
    for gone in ("keep the best, drop the rest", "what fits within the budget", "where is the cut line"):
        assert gone not in meta["heuristics"], gone
    assert "resize before deciding" in meta["heuristics"]


def test_no_distinction_says_winnow_chooses_or_funds():
    for axis, entries in axis_token_metadata().items():
        for tok, e in entries.items():
            for dist in e["distinctions"]:
                note = dist["note"]
                if "winnow" in note:
                    for phrase in ("choose among", "keeps the best", "then select", "funds them", "selection-time", "may select"):
                        assert phrase not in note, (axis, tok, dist["token"], phrase)


def test_the_pinch_link_left_with_the_budget():
    assert not [c for c in COMPOSITIONS if c["name"] == "pinch+winnow"]
    meta = axis_token_metadata()["method"]
    assert "pinch" not in {d["token"] for d in meta["winnow"]["distinctions"]}
    assert "winnow" not in {d["token"] for d in meta["pinch"]["distinctions"]}


def test_predicates_are_defined_here_alone_and_the_choosing_ones_are_gone():
    places = _repo_places()
    assert duplicated(places) == {}
    owners = definers(places)
    for name in ("Score", "Worth", "Best", "Idle"):
        assert owners[name] == {"method.winnow"}, name
    for name in ("Choose", "Fits", "Fund", "Brink", "Lost"):
        assert name not in owners, name
