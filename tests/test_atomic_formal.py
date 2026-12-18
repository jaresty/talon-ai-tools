"""atomic: step granularity and the enumerated ending states stated as targets over the obligation set.
The targets are conditions on the record; they prescribe no line forms."""

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _atomic():
    return AXIS_KEY_TO_VALUE["method"]["atomic"]


def test_defines_step_change_and_obligations():
    d = _atomic()
    assert d.startswith("The response makes one observable change per step, where a step is a single unit of change — not an assistant turn.")
    assert "Let Δ_k be the change step k makes, O the obligation set" in d
    assert "and e a record: text from an earlier command, test, or endpoint result" in d
    assert "Single(k) ⇔ Δ_k is one change, its result is observable on its own by a record, and the response states Δ_k before it takes the action" in d


def test_obligation_states_are_conditions_on_the_record():
    d = _atomic()
    assert "Met(o) ⇔ ∃e: e shows o holds" in d
    assert "Needs(o) ⇔ the response states the input o lacks, the action it attempted, and the record that action produced" in d
    assert "Outstanding(o) ⇔ ¬Met(o) ∧ ¬Needs(o); an outstanding obligation is outstanding work: it is performed before the response ends" in d


def test_ending_states_follow_the_obligation_states():
    d = _atomic()
    assert "the response ends in exactly one state, and says which" in d
    assert "complete ⇔ ∀o ∈ O: Met(o)" in d
    assert "blocked ⇔ ∀o ∈ O: Met(o) ∨ Needs(o), with some Needs(o)" in d


def test_terminal_and_requester_decision_endings():
    d = _atomic()
    assert "terminal, when another active token's definition names a terminal state, the response names that state and the record where it reached it" in d
    assert "requester decision, naming the decision, the verbatim request text it is open in, and the record that leaves it unsettled" in d


def test_ending_state_closes_the_task_content_before_format_sections():
    d = _atomic()
    assert "Sections the output format requires after the task content follow the ending state." in d
    assert "the response ends only with" not in d


def test_prescribes_no_line_forms():
    d = _atomic()
    for form in ("a line '", "'Exit:", "'Step:", "one line per obligation"):
        assert form not in d, form
