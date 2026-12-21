"""same, swap, lacuna, stable, time, cost, fail: each stated as relations over givens the subject supplies,
with a relation whose terms the subject does not give undefined, so the response cannot supply a value."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["scope"][token]


def test_same_states_a_criterion_its_holder_twins_and_what_a_change_does():
    d = _d("same")
    assert d.startswith("The response focuses on what makes something one and the same.")
    assert "Let K be a criterion of identity the subject gives, Hold(K) the party whose criterion it is" in d
    assert "One(a, b) ⇔ encounters a and b count as one entity under K" in d
    assert "Twin(a, b) ⇔ a and b look alike by features the subject names ∧ ¬One(a, b)" in d
    assert "Surv(δ) ⇔ the entity is One to itself before and after change δ" in d
    assert "Brk(δ) ⇔ ¬Surv(δ)" in d
    assert "Forms(e) = the forms in which entity e appears" in d
    assert "Span(f) = the entities form f covers" in d


def test_swap_states_what_can_be_exchanged_for_a_purpose_and_what_cannot():
    d = _d("swap")
    assert d.startswith("The response focuses on what can be exchanged without making a difference.")
    assert "Xch(x, y) ⇔ substituting y for x, or reordering or relabeling them, leaves out_p(s) unchanged" in d
    assert "Lock(x, y) ⇔ x and y look alike by features the subject names ∧ ¬Xch(x, y)" in d
    assert "a purpose the subject does not give leaves Xch undefined" in d


def test_lacuna_names_only_regions_the_present_elements_imply():
    d = _d("lacuna")
    assert d.startswith("The response focuses on what the subject's present structure leaves unoccupied.")
    assert "Gap(r) ⇔ Bd(r) bound r ∧ no element of X occupies r ∧ Bd(r) imply Fill(r)" in d
    assert "a region for which any of the three does not hold is not named" in d


def test_stable_states_fixed_returning_and_preserved():
    d = _d("stable")
    assert d.startswith("The response focuses on equilibrium, persistence, and self-reinforcing states within a system.")
    assert "Fix(s) ⇔ the subject leaves s unchanged when nothing disturbs it" in d
    assert "Ret(s, d) ⇔ after disturbance d to s the subject returns to s" in d
    assert "Basin(s) = the disturbances d with Ret(s, d)" in d
    assert "Inv(q) ⇔ property q has the same value in every configuration the subject passes through" in d
    assert "Rein(s) ⇔ s produces a condition that keeps s" in d


def test_time_states_order_phases_and_turning_points():
    d = _d("time")
    assert d.startswith("The response focuses on when things occur and how they change over time.")
    assert "t(e) the time or step at which e ∈ E occurs" in d
    assert "Bef(x, y) ⇔ t(x) < t(y)" in d
    assert "Phase(f) ⇔ f is a maximal interval over which the subject has one form" in d
    assert "Turn(t0) ⇔ the form of the subject before t0 differs from its form after t0" in d
    assert "Seq = the events ordered by Bef" in d


def test_cost_states_amount_rate_bearer_and_what_is_forgone():
    d = _d("cost")
    assert d.startswith("The response focuses on what the subject consumes and who bears it.")
    assert "w(r) the amount of r ∈ R consumed in the subject's unit" in d
    assert "Rate(r) = w(r) per unit of the subject's own measure of duration or work" in d
    assert "Fgo(r) = the members of Alt(r) that spending r here excludes" in d
    assert "Load(p) = the resources r with Bear(r) = p" in d


def test_fail_states_stopping_conditions_their_nearest_edge_and_what_is_unknown():
    d = _d("fail")
    assert d.startswith("The response focuses on breakdowns, stress, uncertainty, or limits")
    assert "Stop(f, c) ⇔ f ∈ F stops holding under condition c" in d
    assert "Edge(f, c) ⇔ Stop(f, c) ∧ no condition nearer Ord than c has Stop(f, c′)" in d
    assert "Loss(f, c) = what is lost when Stop(f, c)" in d
    assert "Unk(f, c) ⇔ the subject does not say whether f holds under c" in d


def test_each_states_what_is_undefined_when_the_subject_does_not_give_it():
    for token in ("same", "swap", "lacuna", "stable", "time", "cost", "fail"):
        assert "undefined" in _d(token) or "not named" in _d(token) or "only by" in _d(token), token


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {
        "same": ("One", "Twin", "Surv", "Brk", "Forms", "Span"),
        "swap": ("Xch", "Lock"),
        "lacuna": ("Gap",),
        "stable": ("Fix", "Ret", "Basin", "Inv", "Rein"),
        "time": ("Bef", "Phase", "Turn", "Seq"),
        "cost": ("Rate", "Fgo", "Load"),
        "fail": ("Stop", "Edge", "Loss", "Unk"),
    }
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\b", _d(token)), (token, name)
