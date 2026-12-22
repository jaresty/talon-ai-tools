"""operations, pilot, winnow: each stated as relations over givens the subject supplies. pilot and winnow keep
their existing text and line forms and gain the relations; a value the subject does not give is not invented."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["method"][token]


def test_operations_states_bounds_tensions_and_the_evaluation_of_a_decision():
    d = _d("operations")
    assert "naming the objective being optimized, the constraints that bound it, and the tradeoffs that must be navigated" in d
    assert "Let J be the objective the subject optimizes, C the constraints that bound it, and q(d, x) the effect of decision d on x ∈ {J} ∪ C where the subject gives it" in d
    assert "Bounds(c) ⇔ c ∈ C limits how far J can be improved" in d
    assert "Tens(x, y) ⇔ some decision d improves x and worsens y, for x, y ∈ {J} ∪ C" in d
    assert "Eval(d) = the effects q(d, x) for every x" in d
    assert "an effect the subject does not give is marked unknown and not estimated" in d


def test_pilot_states_a_rate_and_what_settles_an_uncertainty_and_keeps_its_forms():
    d = _d("pilot")
    assert "Let U be the open uncertainties, res(s) the part of U that carrying out step s would resolve, and obs(s) the time until that resolution can be observed" in d
    assert "Lrate(s) = res(s) per obs(s)" in d
    assert "Settled(u, r) ⇔ observed result r settles uncertainty u ∈ U" in d
    assert "'Unknown: <what is not yet known> — observable at <step or event> — Rate: <high | medium | low>'" in d
    assert "'Unknown: none'" in d
    assert "No reordering" in d
    assert "carries out the steps in descending order of the stated rate" in d


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {
        "operations": ("Bounds", "Tens", "Eval"),
        "pilot": ("Lrate", "Settled"),
    }
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\(", _d(token)), (token, name)
