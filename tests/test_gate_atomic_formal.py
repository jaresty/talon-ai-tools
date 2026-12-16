"""gate+atomic: two ordering targets, with lines that carry the values they depend on.

Maps the procedural composition tests: Boundary receipt + write-confirming result distinct
from the gate result -> Boundary(g, s); Authorized by allow-list + license blind-spot ->
Authorized(s) and 'evidence the authorizing step itself undertakes to produce authorizes nothing';
off-transcript scope statement kept.
"""

import re

from lib.compositionConfig import COMPOSITIONS

AGNOSTIC = re.compile(r"\b(tests?|code|files?|edits?)\b", re.I)


def _prose():
    return next(c["prose"] for c in COMPOSITIONS if c["name"] == "gate+atomic")


def test_opens_with_what_each_token_contributes():
    assert _prose().startswith("When gate and atomic are both active, gate holds an action until evidence exists and atomic divides the work into numbered steps, so each gate holds one step.")


def test_gate_binds_to_an_atomic_step():
    p = _prose()
    assert "Governs(g, k) ⇔ g's governs field reads 'Step <k>' and pos(g) < pos(Step k line) < pos(k's action)" in p
    assert "Boundary(k) ⇔ a line 'Boundary: <addressable location> — confirmed by: <identifier of w> \"<σ quoted from w>\" — step: <k>' has pos(g) < pos(w) < pos(line) < pos(Step k line)" in p
    assert "step k's action proceeds only when Governs(g, k) ∧ Boundary(k) for a satisfied g" in p
    assert "Authorized" not in p and "other than q" not in p


def test_quoted_string_must_be_the_gate_string():
    assert "A line whose quoted string is not σ, is not verbatim in the cited result, or cites a result at a later position supports nothing" in _prose()


def test_does_not_restate_gate_qualifying_result_class():
    assert "running a test suite" not in _prose() and "file read" not in _prose()


def test_short_and_domain_agnostic():
    p = _prose()
    assert len(p) < 1200
    for s in re.split(r"(?<=[.;])\s+", p):
        assert not AGNOSTIC.search(s), s
