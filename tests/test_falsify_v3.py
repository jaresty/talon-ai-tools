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
    assert "Witness(A) ⇔ ∃ r_f, r_p of G on a itself: res_A(r_f) = fail ∧ res_A(r_p) = pass" in text
    assert "Structural(A) ⇔ no admissible change to a changes res_A" in text
    assert "Complete ⇔ ∀A ∈ E: Witness(A) ∨ Structural(A), and the last Overreach line is 'Overreach: not found'" in text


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
    assert len(text) < 4000
    for s in re.split(r"(?<=[.;])\s+", text):
        assert not AGNOSTIC.search(s), s


def test_records_may_come_from_addressable_related_executions():
    assert "a record may come from this execution or an addressable parent, child, or sibling execution" in _text()


def test_ground_falsify_names_only_steps_falsify_has():
    from lib.compositionConfig import COMPOSITIONS

    prose = next(c["prose"] for c in COMPOSITIONS if c["name"] == "ground+falsify")
    assert "Gate 1" not in prose and "Gate 2" not in prose
    assert "Overreach check" in prose and "falsify's Complete" in prose
