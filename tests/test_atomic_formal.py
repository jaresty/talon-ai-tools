"""atomic: step granularity and the enumerated exits stated as targets over the obligation set."""

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _atomic():
    return AXIS_KEY_TO_VALUE["method"]["atomic"]


def test_defines_step_change_and_obligations():
    d = _atomic()
    assert d.startswith("The response makes one observable change per step, where a step is a single unit of change — not an assistant turn.")
    assert "Let Δ_k be the change step k makes, O the obligation set" in d
    assert "precedes step k's action, Δ_k is one change, and its result is observable on its own" in d


def test_obligation_states_are_formal():
    d = _atomic()
    assert "Met(o) ⇔ a line '\"<o>\" met by: \"<e, or text from this response's own output>\"'" in d
    assert "Needs(o) ⇔ a line '\"<o>\" — needs: <input> — attempted: <action> — result: \"<e>\"'" in d
    assert "Outstanding(o) ⇔ ¬Met(o) ∧ ¬Needs(o); an outstanding obligation is outstanding work: perform it before exiting" in d


def test_exits_follow_the_obligation_states():
    d = _atomic()
    assert "'Exit: complete', when ∀o ∈ O: Met(o)" in d
    assert "'Exit: blocked', when ∀o ∈ O: Met(o) ∨ Needs(o) and ∃o: Needs(o)" in d


def test_exit_closes_the_task_content_before_format_sections():
    d = _atomic()
    assert "the task content ends with an 'Exit:' line in one of these forms" in d
    assert "Sections the output format requires after the task content follow the Exit line." in d
    assert "the response ends only with" not in d


def test_each_step_is_marked_before_its_action():
    assert "a line 'Step: <k> — change: \"<Δ_k>\"' precedes step k's action" in _atomic()
