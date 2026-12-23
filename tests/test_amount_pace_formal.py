"""amount and pace: the magnitude of a quantity and how fast it changes over an interval, each stated as relations over
givens the subject supplies. amount is usable alone, with no driver; pace uses a driver with no meaningful zero."""

import re

from lib.axisConfig import (
    AXIS_KEY_TO_KANJI,
    AXIS_KEY_TO_LABEL,
    AXIS_KEY_TO_ROUTING_CONCEPT,
    AXIS_KEY_TO_VALUE,
    axis_token_metadata,
)
from tests.test_predicate_names_unique import _repo_places, definers, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["scope"][token]


def test_amount_states_value_per_unit_and_dominance():
    d = _d("amount")
    assert d.startswith("The response focuses on how much or how many of each relevant quantity there is.")
    assert "Let Q be the quantities of the subject that have a size, count, or amount, v_q the value of q ∈ Q in the unit the subject gives or, where it gives none, as an order of magnitude, and u a unit the subject names" in d
    assert "Val(q) = v_q in its unit" in d
    assert "Per(q, u) = v_q divided by the number of u, the amount of q for each u" in d
    assert "Dom(q) ⇔ v_q exceeds the sum of the values of the other quantities in the same unit" in d
    assert "a relation whose terms the subject does not give is undefined" in d


def test_amount_needs_no_driver_and_owns_per_alone():
    d = _d("amount")
    for gone in ("Gain(", "Lin(", "Knee(", "driver"):
        assert gone not in d, gone
    assert definers(_repo_places())["Per"] == {"scope.amount"}


def test_pace_states_change_rate_accumulation_and_direction_over_an_interval():
    d = _d("pace")
    assert d.startswith("The response focuses on how fast a quantity changes over an interval.")
    assert "Let q be a quantity, d a driver the subject gives that has no meaningful zero, such as a date or a position, v_q(d) the value of q at d, and I = [d0, d1] an interval of d" in d
    assert "Chg(q, I) = v_q(d1) − v_q(d0)" in d
    assert "Pace(q, I) = Chg(q, I) / (d1 − d0)" in d
    assert "Acc(q, I) = the total of q gained or lost across I where the subject gives the values in between" in d
    assert "Dir(q, I) is up when Chg(q, I) > 0, down when Chg(q, I) < 0, and flat when Chg(q, I) = 0" in d
    assert "a relation whose terms the subject does not give is undefined" in d


def test_neither_names_another_token_nor_prescribes_a_line_form():
    for token, others in (("amount", ("scale", "pace", "cost", "thing", "struct", "time")), ("pace", ("scale", "amount", "time", "cost", "grove", "lever"))):
        d = _d(token)
        for other in others:
            assert not re.search(rf"(?<![A-Za-z]){other}(?![A-Za-z])", d), (token, other)
        for form in ("a line '", "'Pace:", "'Amount:"):
            assert form not in d, (token, form)


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {"amount": ("Val", "Per", "Dom"), "pace": ("Chg", "Pace", "Acc", "Dir")}
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\(", _d(token)), (token, name)


def test_label_kanji_and_routing_concept():
    assert AXIS_KEY_TO_LABEL["scope"]["amount"] == "How much, how many, in what unit"
    assert AXIS_KEY_TO_KANJI["scope"]["amount"] == "量"
    assert AXIS_KEY_TO_ROUTING_CONCEPT["scope"]["amount"] == "Quantity and unit"
    assert AXIS_KEY_TO_LABEL["scope"]["pace"] == "How fast it changes over an interval"
    assert AXIS_KEY_TO_KANJI["scope"]["pace"] == "速"
    assert AXIS_KEY_TO_ROUTING_CONCEPT["scope"]["pace"] == "Rate of change"


def test_heuristics_and_reciprocal_distinctions():
    meta = axis_token_metadata()
    scope = meta["scope"]
    assert {"how big is it", "how many are there", "orders of magnitude"} <= set(scope["amount"]["heuristics"])
    assert {"how fast is it changing", "rate of change"} <= set(scope["pace"]["heuristics"])
    pairs = {"amount": ("scale", "pace", "cost", "thing", "struct"), "pace": ("scale", "amount", "time")}
    for token, others in pairs.items():
        targets = {d["token"] for d in scope[token]["distinctions"]}
        for other in others:
            assert other in targets, (token, other)
            assert token in {d["token"] for d in scope[other]["distinctions"]}, (other, token)
    assert "grove" in {d["token"] for d in scope["pace"]["distinctions"]}
    assert "pace" in {d["token"] for d in meta["method"]["grove"]["distinctions"]}
