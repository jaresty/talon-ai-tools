"""Guards: 'Ground unresolved:' carries the same attempted/result evidence as
'Ground blocked:', one line per open claim a 'Held:' line depends on, so an early
end cannot rest on an unchecked claim that no available check could settle.
"""
import json
import os

from lib.groundPrompt import build_ground_prompt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

UNRESOLVED_FORM = ("'Ground unresolved:' line followed by one '<claim> — attempted: <the check run to settle it> — "
                   "result: <text quoted from an earlier tool result>' line per open claim that a 'Held:' line depends on, "
                   "where the quoted result leaves the claim unsettled")
UNCHECKED = "an open claim with no attempted check is not unresolved: run a check on it before ending"
OLD_FORM = "'Ground unresolved: <claim and remaining uncertainty>'"
OLD_SECOND = "end with a 'Ground unresolved:' line stating"
BLOCKED = ("or with a 'Ground blocked:' line that quotes the Ground step needing an input, names that input, and records "
           "'attempted: <the action taken to obtain it> — result: <text quoted from an earlier tool result or the request>'")


def test_unresolved_requires_attempt_and_result_per_claim():
    assert UNRESOLVED_FORM in build_ground_prompt()


def test_unchecked_claim_is_not_unresolved():
    assert UNCHECKED in build_ground_prompt()


def test_no_unevidenced_unresolved_statement_remains():
    text = build_ground_prompt()
    assert OLD_FORM not in text
    assert OLD_SECOND not in text


def test_blocked_exit_unchanged():
    assert BLOCKED in build_ground_prompt()


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)


def test_shipped_grammar_carries_unresolved_evidence():
    with open(os.path.join(ROOT, "internal/barcli/embed/prompt-grammar.json")) as f:
        grammar = json.load(f)
    assert any(UNRESOLVED_FORM in s for s in _strings(grammar))
