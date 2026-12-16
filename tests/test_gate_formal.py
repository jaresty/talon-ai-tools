"""gate: the hard-blocking checkpoint stated as targets over blocks, results, and positions.

Maps the procedural clauses: per-action block -> Own(s); only composition-required records
intervening -> Clear(s); named string verbatim in an earlier qualifying result -> Satisfied(g).
"""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _gate():
    return AXIS_KEY_TO_VALUE["method"]["gate"]


def test_opens_with_the_checkpoint_and_defines_its_terms():
    d = _gate()
    assert d.startswith("The response applies a hard-blocking checkpoint before each governed action.")
    assert "Write each g as one line in the form 'Gate condition: \"<σ>\" — in: <identifier of q> — governs: <s>'" in d
    assert "A qualifying prior-executed result q is a tool-call result produced by executing a command, running a test suite, or invoking an endpoint; a file read, file write, edit, or search result does not qualify regardless of its content." in d


def test_targets_are_formal():
    d = _gate()
    assert "The targets are:" in d
    assert "Own(s) ⇔ a g naming s has pos(g) < pos(s)" in d
    assert "Clear(s) ⇔ every record between that g and s is one an active composition requires" in d
    assert "Satisfied(g) ⇔ the q named in g is qualifying ∧ σ ⊑ text(q) ∧ pos(q) < pos(g)" in d
    assert "s proceeds only when Own(s) ∧ Clear(s) ∧ Satisfied(g)" in d


def test_unsatisfied_blocks_hold_the_action():
    d = _gate()
    assert "When no qualifying result contains σ, the next action is one that produces such a result, and g is written after it." in d
    assert "A g whose quoted σ is not in its named q, or whose q is not qualifying, is unsatisfied." in d
    assert "waits" not in d


def test_names_no_other_method_token():
    d = _gate()
    others = [t for t in AXIS_KEY_TO_VALUE["method"] if t not in {"gate", "own"}]
    assert [t for t in others if re.search(rf"\b{re.escape(t)}\b", d)] == []


def test_states_the_action_order():
    assert "First obtain q, then write g, then perform s; a g written after s governs nothing." in _gate()
