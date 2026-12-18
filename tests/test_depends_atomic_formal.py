"""depends+atomic: revert-on-resistance stated as targets over records; the rule prescribes no line forms.
Restored is a condition on a later record that shows the current state matches the last confirmed one."""

import re

from lib.compositionConfig import COMPOSITIONS


def _prose():
    return next(c["prose"] for c in COMPOSITIONS if c["name"] == "depends+atomic")


def test_targets_are_formal():
    p = _prose()
    assert p.startswith("When depends and atomic are both active, let k be a step with intended change Δ_k")
    assert "Unconfirmed(k) ⇔ r_k shows Δ_k did not take, with pos(r_k) < pos of any verdict about k" in p
    assert "Ordered(c, k) ⇔ c is its own step p with Δ_p = c, and a record r_p confirming Δ_p has pos(r_p) < pos(retry of k)" in p
    assert "Restored(k) ⇔ ∃r′: pos(r_k) < pos(r′) < pos(retry of k) ∧ r′ shows the current state matches K" in p
    assert "a retry of k proceeds only when Ordered(c, k) ∧ Restored(k)" in p


def test_restoration_is_observed():
    p = _prose()
    assert "a restoration the response did not observe does not establish Restored(k): the restoration is performed and observed" in p
    assert "a line 'Restored" not in p


def test_unconfirmed_step_establishes_known_good_blocked_and_prerequisite():
    p = _prose()
    assert "the response establishes K by quoting r_K, that k is blocked by what r_k shows, and a prerequisite c absent within the scope r_k examined" in p
    assert "a prerequisite whose record does not show c absent there supports nothing" in p


def test_short_and_names_no_inference_tokens():
    p = _prose()
    assert len(p) < 1800
    assert not re.search(r"\b(induce|deduce)\b", p)


def test_prescribes_no_line_forms():
    p = _prose()
    for form in ("a line '", "'Known-good:", "'Blocked:", "'Prerequisite:", "'Restored:"):
        assert form not in p, form


def test_step_records_are_qualifying_results():
    assert "r_k a record of k's result from an earlier command, test, or endpoint result" in _prose()
