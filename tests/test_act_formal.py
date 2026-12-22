"""act: what is being done or intended, stated as relations over operations the subject gives. What is only
intended is never reported as done, and an input or output the subject does not give is undefined."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, duplicated


def _act():
    return AXIS_KEY_TO_VALUE["scope"]["act"]


def test_keeps_its_opening_sentence():
    assert _act().startswith("The response focuses on what is being done or intended—tasks, activities, operations, or work to be performed.")


def test_separates_what_is_performed_from_what_is_only_intended():
    d = _act()
    assert "Let K be the operations the subject performs or intends, in(k) what k takes and out(k) what it produces where the subject gives them" in d
    assert "Done(k) ⇔ the subject performs k" in d
    assert "Plan(k) ⇔ the subject intends k and does not yet perform it" in d
    assert "does not state as Done what the subject only intends" in d


def test_states_each_operation_with_its_input_and_output_and_leaves_missing_ones_undefined():
    d = _act()
    assert "The response states each k with Done or Plan and its in(k) and out(k)" in d
    assert "an in or out the subject does not give is undefined" in d


def test_prescribes_no_line_form_and_names_no_other_token():
    d = _act()
    for form in ("a line '", "'Done:", "'Plan:"):
        assert form not in d, form
    for other in ("thing", "jobs", "afford", "struct", "view"):
        assert not re.search(rf"(?<![A-Za-z]){other}(?![A-Za-z])", d), other


def test_predicate_names_are_defined_here_alone():
    assert duplicated(_repo_places()) == {}
    for name in ("Done", "Plan"):
        assert re.search(rf"(?<![A-Za-z_]){name}\(", _act()), name
