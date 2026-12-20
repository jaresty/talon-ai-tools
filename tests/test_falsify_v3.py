"""falsify v3: formal targets, and verdict lines that carry the values they depend on.

Retired tests/test_falsify_definition.py mapped here: Gate 1 / overreach-needs-attempt ->
Minimal(a) + quoted Overreach result; Gate 2 / A-fail-A-pass pair / assertion binding ->
Witness(A) + quoted fail/pass lines; enumerate verbatim -> E and the Assertion count;
structural Unobservable -> Structural(A); provenance closure / prose is not evidence ->
verdict follows quoted values; Unwitnessed / unobserved-is-not-unavailable / coverage
honesty -> Unwitnessed line + Complete; mandatory construction -> minimal change to a itself;
committed guard / persistence -> committed G, re-applies on its own; record lineage kept.
"""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE

AGNOSTIC = re.compile(r"\b(tests?|code|files?|edits?|implementation)\b", re.I)


def _text():
    return AXIS_KEY_TO_VALUE["method"]["falsify"]


def test_formal_targets_lead():
    text = _text()
    assert "E = { A : res_A(r₀) ≠ ⊥ }" in text
    assert "Witness(A) ⇔ ∃ ℓ: Cites(ℓ, A), where the record in ℓ's pass slot is the last record" in text
    assert "Structural(A) ⇔ no admissible change to a changes res_A" in text
    assert "Complete ⇔ N_F = ∅ ∧ N_P = ∅ ∧ ∀A ∈ E: Witness(A) ∨ Structural(A), and the last Overreach line is 'Overreach: not found'" in text


def test_lines_carry_quoted_values():
    text = _text()
    assert "'Artifact: <identifier of a>'" in text and "'Guard record: <the tool call that produced r₀>'" in text
    assert "fail: <record> \"<A's quoted result line>\" / pass: <record> \"<A's quoted result line>\"" in text
    assert "the number of Assertion lines equals the number of assertions r₀ reports" in text


def test_verdict_follows_quoted_values():
    text = _text()
    assert "A line's verdict follows from the values it quotes" in text
    assert "an 'Overreach: not found' line whose quoted result shows every assertion passing is 'Overreach: found'" in text


def test_perturbation_is_on_the_artifact_itself():
    assert "change a itself minimally, at the identifier on the Artifact line and not in a copy" in _text()


def test_short_and_domain_agnostic():
    text = _text()
    assert len(text) < 4500
    for s in re.split(r"(?<=[.;])\s+", text):
        assert not AGNOSTIC.search(s), s


def test_records_may_come_from_addressable_related_executions():
    assert "a record may come from this execution or an addressable parent, child, or sibling execution" in _text()


def test_ground_falsify_names_only_steps_falsify_has():
    from lib.compositionConfig import COMPOSITIONS

    prose = next(c["prose"] for c in COMPOSITIONS if c["name"] == "ground+falsify")
    assert "Gate 1" not in prose and "Gate 2" not in prose
    assert "Overreach check" in prose and "falsify's Complete" in prose


def test_witness_is_defined_by_cited_records():
    text = _text()
    assert "Cites(ℓ, A) ⇔ for each slot σ ∈ {fail, pass} of Failure line ℓ: σ names a record r of G on a, quote(σ) ⊑ text(r), and res_A(r) = σ" in text
    assert "Witness(A) ⇔ ∃ ℓ: Cites(ℓ, A)" in text
    assert "a slot describing a state that was not run names no record, so its assertion is Unwitnessed" in text


def test_record_check_line_is_retired():
    """Record check was a model-authored second source of truth; evidence is defined by records."""
    assert "Record check" not in _text()


def test_construction_is_triggered_by_record_state():
    text = _text()
    assert "FailSet(A) = { r of G on a : res_A(r) = fail } and PassSet(A) = { r of G on a : res_A(r) = pass }" in text
    assert "FailSet(A) = ∅ ⇒ the next action on A is a change of a to a′ with res_A(G(a′)) = fail ∧ ∀B ≠ A: res_B(G(a′)) = pass, then apply G" in text
    assert "no line about A establishes membership in FailSet(A) or PassSet(A)" in text


def test_baseline_observation_before_first_change():
    text = _text()
    assert "a will be changed ∧ G exists ⇒ before the first change to a, apply G to a and retain its record r_base" in text
    assert "r_base ∈ FailSet(A) for every A with res_A(r_base) = fail" in text
    assert "not an order on writing guards and artifacts" in text


def test_task_is_to_empty_the_residual_sets():
    text = _text()
    assert "N_F = { behavioral A ∈ E : FailSet(A) = ∅ } and N_P = { behavioral A ∈ E : PassSet(A) = ∅ }; a passing record does not remove A from N_F" in text
    assert "The response's task is to empty N_F and N_P; the report is written only after both are empty, or when no applicable guard can be applied" in text
