"""falsify+atomic: one script resolves every unseen failure, each record bound to its assertion.

Maps the old economy-only entry (single-script observe/perturb/restore cycle, ephemeral runner,
each pair witnesses its own assertion) onto the Record check route it now serves.
"""

from lib.compositionConfig import COMPOSITIONS


def _prose():
    return next(c["prose"] for c in COMPOSITIONS if c["name"] == "falsify+atomic")


def test_script_is_the_route_for_unseen_failures():
    p = _prose()
    assert "Check(A) = not found for every A in a set N ⊆ E may be resolved by one script" in p
    assert "changes a to a′ with res_A(G(a′)) = fail ∧ ∀B ≠ A: res_B(G(a′)) = pass, applies G, restores a, applies G" in p


def test_each_printed_record_serves_its_own_check():
    p = _prose()
    assert "prints each record with A's identity" in p
    assert "Each printed record is a record of G on a for the Record check of its A" in p


def test_script_is_not_retained():
    assert "The script is not retained; the guards it drives are" in _prose()
