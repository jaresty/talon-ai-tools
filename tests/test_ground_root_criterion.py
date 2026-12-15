"""Ground v8.1: root criterion R ⇔ ⋀P plus independence, challenged by rows.

Maps the concerns of the retired procedural tests (split test, minimality,
completeness check, witness evaluation) onto the rows that replace them:
minimality → S rows (R ⇒ P), completeness/discharge → W rows (P ⇒ R),
observational independence → I rows.
"""

import re

from lib.groundPrompt import build_ground_prompt

AGNOSTIC = re.compile(r"\b(tests?|implementation|tool calls?|code|files?|edits?)\b", re.I)


def _text():
    return build_ground_prompt()


def test_root_criterion_leads():
    text = _text()
    assert text.startswith("The response evaluates a specification, not a proposed answer.")
    assert "∀x∈X: R(x) ⇔ P(x)" in text
    assert "one witness per i satisfying every other property but not Pᵢ" in text


def test_rows_cover_both_directions_and_independence():
    text = _text()
    assert "seek R(x) ∧ ¬Pᵢ(x)" in text  # too strong: was minimality
    assert "seek P(x) ∧ ¬Cⱼ(x), or P(x) ∧ ¬R(x)" in text  # too weak: was completeness/discharge
    assert "seek ¬Pᵢ(x) ∧ ⋀_{j≠i} Pⱼ(x)" in text  # was observational independence


def test_each_row_ends_in_one_terminal_that_follows_its_values():
    text = _text()
    assert "a line naming a range or several IDs counts for none of them" in text
    for terminal in ("'→ counterexample'", "'→ witness'", "'→ none found'", "'→ ESTABLISHED — <argument>'", "'→ OPEN — <gap>'"):
        assert terminal in text, terminal
    assert "Terminals follow from the recorded values" in text
    assert "cites no single candidate" in text


def test_counterexample_blocks_closure():
    text = _text()
    assert "a counterexample, or an I row showing Pᵢ entailed, requires revision and a new version, not closure" in text
    assert "'Retained properties: set k / <property IDs>' followed immediately by '§ ground complete'" in text


def test_ordering_and_void_rule_preserved():
    text = _text()
    assert "This evaluation precedes any action that produces or modifies the requested outcome or a mechanism that observes it" in text
    assert "that action is void: name it, withdraw its effect or set it aside, complete the evaluation, then redo it" in text


def test_blocked_exit_carries_evidence():
    """Was test_ground_continuation / test_ground_unresolved_evidence: stopping early needs a quoted attempt."""
    text = _text()
    assert "— attempted: <action taken to obtain it> — result: <text quoted from an earlier tool result or the request>'" in text
    assert "it ends the response only when that quoted result appears verbatim at an earlier transcript position" in text


def test_open_rows_replace_the_unresolved_exit():
    """Was the 'Ground unresolved:' exit: uncertainty now closes as OPEN rows, the open claims."""
    text = _text()
    assert "they and every '→ none found' row are the open claims" in text
    assert "'Ground unresolved:'" not in text


def test_retired_procedure_is_gone():
    text = _text()
    for old in ("Ground properties:", "§ split test:", "§ formality check:", "§ completeness check:", "§ witness evaluation:"):
        assert old not in text, old


def test_ground_falsify_does_not_restate_ground_ordering():
    """ground orders itself before any mechanism that observes the outcome; the pair must not repeat it."""
    from lib.compositionConfig import COMPOSITIONS

    prose = next(c["prose"] for c in COMPOSITIONS if c["name"] == "ground+falsify")
    assert "Ground properties:" not in prose
    assert "property set falsify governs is exactly and only the properties declared in the 'Retained properties:' line" in prose


def test_ground_falsify_connector_names_only_what_ground_emits():
    """Every ground artifact the pair refers to must be one ground writes."""
    from lib.compositionConfig import COMPOSITIONS

    prose = next(c["prose"] for c in COMPOSITIONS if c["name"] == "ground+falsify")
    text = _text()
    for emitted in ("'Retained properties:", "'§ ground complete'", "'§ set"):
        assert emitted.strip("'") in text, emitted
        assert emitted in prose, emitted
    for retired in ("property [N]", "[P N.m]", "canonicalization", "canonical definition", "recursive decomposition", "retained formal property"):
        assert retired not in prose, retired


def test_definition_is_short_and_domain_agnostic():
    text = _text()
    assert len(text) < 6000
    for sentence in re.split(r"(?<=[.;])\s+", text):
        assert not AGNOSTIC.search(sentence), sentence
