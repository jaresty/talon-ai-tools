"""depends+atomic: revert-on-resistance stated as targets; the Prerequisite blind-spot loop
becomes a Prerequisite line that carries the quote showing its condition absent."""

import re

from lib.compositionConfig import COMPOSITIONS


def _prose():
    return next(c["prose"] for c in COMPOSITIONS if c["name"] == "depends+atomic")


def test_targets_are_formal():
    p = _prose()
    assert p.startswith("When depends and atomic are both active, let k be a step with intended change Δ_k")
    assert "Unconfirmed(k) ⇔ r_k shows Δ_k did not take, with pos(r_k) < pos of any verdict about k" in p
    assert "Ordered(c, k) ⇔ c is its own step p with Δ_p = c, and a record r_p confirming Δ_p has pos(r_p) < pos(retry of k)" in p
    assert "Restored(k) ⇔ a line 'Restored: <record> \"<quoted text showing the current state matches K>\"' has pos(r_k) < pos(line) < pos(retry of k)" in p
    assert "a retry of k proceeds only when Ordered(c, k) ∧ Restored(k)" in p


def test_lines_carry_their_values():
    p = _prose()
    assert "a Prerequisite whose quote does not show c absent there supports nothing" in p
    assert "'Restored: unobserved' does not establish Restored(k)" in p
    assert "Prerequisite unsupported" not in p


def test_short_and_names_no_inference_tokens():
    p = _prose()
    assert len(p) < 1800
    assert not re.search(r"\b(induce|deduce)\b", p)


def test_absence_is_bounded_by_what_the_record_examined():
    p = _prose()
    assert "'Prerequisite: <c> — absent per: \"<quoted from r_k>\" — scope: <what r_k examined>'" in p
    assert "c is absent only within that scope" in p


def test_step_records_are_qualifying_results():
    assert "r_k a record of k's result from an earlier command, test, or endpoint result" in _prose()
