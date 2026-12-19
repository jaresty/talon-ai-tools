"""lag: the return path stated as relations over events in the subject; a relation whose terms
the subject does not give is undefined, so the response cannot supply a value for it."""

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _lag():
    return AXIS_KEY_TO_VALUE["scope"]["lag"]


def test_keeps_the_return_path_focus():
    assert _lag().startswith("The response focuses on the return path from an action to the one who took it.")


def test_lag_is_an_interval_between_action_and_observable_result():
    d = _lag()
    assert "Let a be an action, o_a the result that reports on a to its actor" in d
    assert "Lag(a) = t(o_a) − t(a), the interval from the action to the point its result is observable" in d


def test_lag_splits_into_dead_and_settle():
    d = _lag()
    assert "Lag(a) = Dead(a) + Settle(a)" in d
    assert "Dead(a) is the interval in which no part of o_a is observable" in d
    assert "Settle(a) is the interval from the first observable part of o_a to its full value" in d


def test_path_elements_lengthen_only_when_removing_them_shortens():
    assert "an element c lengthens Lag(a) only when c ∈ Path(a) and removing c shortens it" in _lag()


def test_criticality_is_relative_to_the_rate_of_change_of_the_reported_state():
    assert "Crit(a) ⇔ Lag(a) is no shorter than the time over which the state that o_a reports on changes appreciably" in _lag()


def test_terms_the_subject_does_not_give_are_undefined():
    d = _lag()
    assert "A relation whose terms the subject does not give is undefined for a" in d
    assert "an action with no o_a in the subject has no finite Lag" in d


def test_prescribes_no_line_forms():
    d = _lag()
    for form in ("a line '", "'Lag:", "'Dead:"):
        assert form not in d, form
