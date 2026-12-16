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


def test_targets_are_formal_orderings():
    p = _prose()
    assert "let g be a 'Gate condition:' line with quoted string σ, source result q, and governed step s" in p
    assert "Boundary(s) ⇔ a line 'Boundary: <addressable location> — confirmed by: <identifier of w> \"<σ quoted from w>\" — step: <s>' has pos(g) < pos(line) < pos(s)" in p
    assert "s proceeds only when Boundary(s), for every s a g governs" in p


def test_authorization_lives_in_the_gate_line():
    p = _prose()
    assert "Authorized" not in p
    assert "A line whose quoted string is not σ, is not verbatim in the cited result, or cites a result at a later position supports nothing" in p


def test_does_not_restate_gate_qualifying_result_class():
    assert "running a test suite" not in _prose() and "file read" not in _prose()


def test_short_and_domain_agnostic():
    p = _prose()
    assert len(p) < 1200
    for s in re.split(r"(?<=[.;])\s+", p):
        assert not AGNOSTIC.search(s), s
