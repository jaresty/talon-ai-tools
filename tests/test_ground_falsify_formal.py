"""ground+falsify: formal targets for the interactions only the pair has.

Maps the retired procedural composition tests: assertion-to-property bijection -> Total(M);
adequacy by counterexample construction (R_P vs R_A) -> Measures(Pᵢ) with a rival reading and
a guard record on S; guard-edit entry point -> GuardChange; more/less loop and surplus ->
Behaviors requirement and 'Audit: implementation surplus'; 'Audit: implementation complete'
before 'Coverage: complete' -> kept; frozen set / supersession -> new '§ ground complete'.
"""

import re

from lib.compositionConfig import COMPOSITIONS

AGNOSTIC = re.compile(r"\b(tests?|code|files?|edits?)\b", re.I)


def _prose():
    return next(c["prose"] for c in COMPOSITIONS if c["name"] == "ground+falsify")


def test_targets_are_formal():
    p = _prose()
    assert "Total(M) ⇔ ∀A ∃! i: M(A) = Pᵢ, and ∀i ∃A: M(A) = Pᵢ" in p
    assert "Measures(Pᵢ) ⇔ ∃S: Pᵢ(S) ≠ Rᵢ(S) ∧ (Pᵢ(S) = T ⇔ ∀A ∈ M⁻¹(Pᵢ): res_A(r_S) = pass)" in p
    assert "Complete ⇔ falsify's Complete ∧ Total(M) ∧ ∀i Measures(Pᵢ) ∧ no unresolved surplus" in p


def test_adequacy_line_carries_rival_reading_and_record_on_s():
    p = _prose()
    assert "rival: <Rᵢ> ⇒ F|T — guard on S: <record of G applied to S>" in p
    assert "S distinguishes only when the two classifications differ, and the cited record names S" in p


def test_guard_change_needs_a_retained_reason():
    assert "GuardChange(Δ) ⇒ reason(Δ) names some Pᵢ, or a new '§ set k'" in _prose()


def test_surplus_and_audit_sentinels_kept():
    p = _prose()
    assert "'Audit: implementation surplus — <behavior>'" in p
    assert "Write 'Audit: implementation complete' immediately before 'Coverage: complete'" in p


def test_order_independent_witnessing():
    assert "Records may be produced in any order relative to the change to a" in _prose()


def test_short_and_domain_agnostic():
    p = _prose()
    assert len(p) < 3000
    for s in re.split(r"(?<=[.;])\s+", p):
        assert not AGNOSTIC.search(s), s
