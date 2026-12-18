"""depends: dependency tracing stated as targets over records; no line forms are prescribed."""

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _depends():
    return AXIS_KEY_TO_VALUE["method"]["depends"]


def test_defines_edges_and_records():
    d = _depends()
    assert d.startswith("The response enhances the task by tracing dependency relationships.")
    assert "a ⇝ b mean b cannot hold or work without a" in d
    assert "r a record — text from the subject or from an earlier command, test, or result" in d


def test_edges_are_supported_by_a_record_or_marked_assumed():
    d = _depends()
    assert "Supported(a ⇝ b) ⇔ ∃r: pos(r) < pos(the first step that relies on a ⇝ b)" in d
    assert "Assumed(a ⇝ b) ⇔ ¬Supported(a ⇝ b); a response that relies on an assumed edge says it is assumed where it relies on it" in d


def test_changes_account_for_what_they_reach():
    d = _depends()
    assert "Reach(c) is every b joined to c by a path of Supported or Assumed edges" in d
    assert "each b ∈ Reach(c) is accounted for before the next step relies on b" in d


def test_edges_learned_late_bind_only_later_steps():
    assert "an edge learned from a record joins the set at that record's pos; no step before it is held to it" in _depends()


def test_prescribes_no_line_forms():
    d = _depends()
    for form in ("a line '", "'Depends:", "'Propagates:"):
        assert form not in d, form
