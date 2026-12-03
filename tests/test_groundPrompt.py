"""Tests for groundPrompt — spike/craft-token-refactor form (Ground properties: block)."""
from lib.groundPrompt import build_ground_prompt


# --- Attractor removal tests (keep: these verify old text is absent) ---

def test_attractor1_vro_stop_removed():
    """ADR-0181: attractor 1 (VRO-only stop) removed — subsumed by rung-entry gate."""
    text = build_ground_prompt()
    assert "Only validation artifacts may be produced at the executable validation rung" not in text


def test_attractor4_thread_serialization_removed():
    """ADR-0181: attractor 4 (thread serialization gate) removed — subsumed by rung-entry gate."""
    text = build_ground_prompt()
    assert "at most one thread is in progress at a time" not in text


def test_attractor6_obr_testrunner_removed():
    """ADR-0181: attractor 6 (OBR test-runner prohibition) removed — subsumed by rung-entry gate."""
    text = build_ground_prompt()
    assert "it does not satisfy the OBR gate — re-invoke the implemented artifact directly" not in text


def test_attractor7_final_report_transcript_gate_removed():
    """ADR-0181: attractor 7 (final report transcript gate) removed — subsumed by rung-entry gate."""
    text = build_ground_prompt()
    assert "before writing each section, locate the artifact in the prior transcript" not in text


def test_attractor8_reconciliation_gate_removed():
    """ADR-0181: attractor 8 (reconciliation loop) removed — subsumed by rung-entry gate."""
    text = build_ground_prompt()
    assert "Reconciliation gate:" not in text


def test_attractor5_enforcement_wrapper_removed():
    """ADR-0181: attractor 5 enforcement wrapper removed — definitional content retained."""
    text = build_ground_prompt()
    assert "it is invalid — split it before continuing" not in text


# --- Current structure tests (spike/craft-token-refactor ground definition) ---

def test_ground_properties_block_required():
    """Ground properties: block must be required before any action."""
    text = build_ground_prompt()
    assert "Ground properties:" in text


def test_interpretation_line_required():
    """Interpretation: line must be required for ambiguous requests."""
    text = build_ground_prompt()
    assert "Interpretation:" in text


def test_property_line_format():
    """Properties are written as 'property [N]:' lines."""
    text = build_ground_prompt()
    assert "property [N]:" in text


def test_split_test_sentinel():
    """§ split test: sentinel must appear in the definition."""
    text = build_ground_prompt()
    assert "§ split test:" in text


def test_split_test_atomic_form():
    """Atomic conclusion form must be present."""
    text = build_ground_prompt()
    assert "§ atomic:" in text


def test_completeness_check_sentinel():
    """§ completeness check: sentinel must appear."""
    text = build_ground_prompt()
    assert "§ completeness check:" in text


def test_properties_complete_yes():
    """§ properties complete? yes sentinel must appear."""
    text = build_ground_prompt()
    assert "§ properties complete? yes" in text


def test_observational_independence():
    """Observational independence check must be required."""
    text = build_ground_prompt()
    assert "observationally independent" in text


def test_ground_complete_sentinel():
    """§ ground complete must be the final sentinel of the block."""
    text = build_ground_prompt()
    assert "§ ground complete" in text


def test_formality_check_sentinel():
    """§ formality check: sentinel must appear before split test."""
    text = build_ground_prompt()
    assert "§ formality check:" in text
    assert text.index("§ formality check:") < text.index("§ split test:")


def test_formality_check_iterates():
    """Rewrite loop: rewritten definition must be re-checked until confirmed formal."""
    text = build_ground_prompt()
    assert "§ rewritten:" in text
    assert "confirmed formal" in text


def test_split_requires_request_granularity_distinction():
    """A split is valid only when the request itself distinguishes the two
    sub-constraints at its own granularity — logical distinctness alone is not
    sufficient. This prevents over-decomposition into immaterial properties."""
    text = build_ground_prompt()
    assert "distinguishes" in text
    assert "granularity" in text


def test_scope_and_nontriviality_clauses_preserved():
    """Editing the granularity clause must not remove the pre-existing
    scope-filter or nontriviality machinery."""
    text = build_ground_prompt()
    # scope filter (internal-mechanism rejection) still present
    assert "internal mechanism, architecture, algorithm, or representation" in text
    # nontriviality clause still present
    assert "decomposes the mathematical or definitional structure of a predicate" in text


# --- Write-gate boundary: block precedes artifact-changing actions; premature actions are void ---

import re

_TRIGGER = (
    "The response must produce a 'Ground properties:' block before any action that produces or modifies "
    "the requested artifact or outcome, or any mechanism that observes it."
)
_INSPECT = (
    "Actions that only inspect existing state to identify the request, or that load this definition, "
    "may precede the block; they may inform the Interpretation: line but are not task work."
)
_VOID = (
    "If any action that produces or modifies the requested artifact or outcome, or a mechanism that observes it, "
    "occurs before '§ ground complete' without being valid under every still-possible answer to every open claim, that action is void: name each void action, withdraw its effect or set it aside, "
    "complete Ground in full, then redo the action justified from the retained properties. "
    "An action is valid when a '§ ground complete' derived for the current request precedes it, or when the relevant constraints for it have been evaluated and it is valid under every still-possible answer to every open claim recorded for that request."
)


def test_p1_block_precedes_artifact_changing_actions_not_every_tool_call():
    """Retained property [1]."""
    text = build_ground_prompt()
    assert _TRIGGER in text
    assert "before any test, implementation step, tool call, or task reasoning" not in text


def test_p2_inspection_and_definition_loading_may_precede_block():
    """Retained property [2]."""
    assert _INSPECT in build_ground_prompt()


def test_p3_premature_actions_are_void_and_redone():
    """Retained property [3]."""
    assert _VOID.split(" An action is valid")[0] in build_ground_prompt()


def test_p4_post_hoc_ground_does_not_validate():
    """Retained property [4]."""
    text = build_ground_prompt()
    assert "emit the Ground properties block in full and '§ ground complete' before continuing" not in text
    assert "An action is valid when a '§ ground complete' derived for the current request precedes it, or when the relevant constraints for it have been evaluated and it is valid under every still-possible answer to every open claim recorded for that request." in text


def test_p5_write_gate_text_is_domain_agnostic():
    """Retained property [5]."""
    for sentence in (_TRIGGER, _INSPECT, _VOID):
        assert not re.search(r"\b(tests?|implementation|tool calls?|code|files?|edits?)\b", sentence, re.I), sentence


# --- Evaluation records: completeness discharge and independence-witness evaluation ---

_DISCHARGE = "Before '§ properties complete? yes', emit one line per explicit request constraint, in the form '§ discharge: \"<constraint>\" ⇐ property [K]: <a state built so the quoted constraint fails while every retained property holds> — counterexample: found — <that state>' or the same line ending 'counterexample: not found — <the clause of a quoted canonical definition that the state violates>' or the same line ending 'unresolved — <the case that could be neither constructed nor excluded>', where each quoted constraint is a verbatim substring of the request constraints quoted in the '§ completeness check:' line; if found, emit '§ properties complete? no' and proceed as for any unentailed constraint; '§ properties complete? yes' is valid only when every explicit request constraint has its own '§ discharge:' line ending 'counterexample: not found'; a line ending 'unresolved — <the case>' never counts as 'counterexample: not found', and the verdict is then '§ properties complete? unresolved — <the case>', which is not complete; when no further construction can settle the case, record 'Open claim: <claim> — affects: <decision>' and continue the remaining Ground checks."
_WITNESS_EVAL = "For each retained property [K], state its independence witness W and, for every retained property [J], emit '§ witness evaluation: property [K] on W — property [J]: \"<verbatim canonical definition of [J]>\": <true | false>', then attempt to name an element of W for which the quoted definition yields the opposite value, and end the line 'counterexample: found — <that element>' or 'counterexample: not found — <the clause of the quoted definition that fixes the value>' or 'unresolved — <the case>'; if found, correct the value or replace W and repeat; W witnesses the independence of [K] only when its own line reads false, every other line reads true, and every line ends 'counterexample: not found'."


def test_p1_completeness_requires_per_constraint_discharge():
    """Retained property [1]."""
    assert _DISCHARGE in build_ground_prompt()


def test_p2_independence_requires_per_property_witness_evaluation():
    """Retained property [2]."""
    assert _WITNESS_EVAL in build_ground_prompt()


def test_p3_evaluation_records_are_domain_agnostic():
    """Retained property [3]."""
    for sentence in (_DISCHARGE, _WITNESS_EVAL):
        assert not re.search(r"\b(tests?|implementation|tool calls?|code|files?|edits?)\b", sentence, re.I), sentence
