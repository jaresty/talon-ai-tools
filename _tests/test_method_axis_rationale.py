"""Method-axis rationale: compression is set by completeness, and completion records need evidence."""
import re

from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC, AXIS_KEY_TO_VALUE

OBVIOUS = "How much a step is compressed is set by the completeness token, never by how obvious the result seems."
RECORD = "A record that a step is complete counts only when the evidence it relies on appears in the transcript."


def test_p1_obviousness_does_not_set_compression():
    assert OBVIOUS in AXIS_KEY_TO_AXIS_DESC["method"]


def test_p2_completion_records_need_evidence():
    assert RECORD in AXIS_KEY_TO_AXIS_DESC["method"]


def test_p3_no_method_token_licenses_self_judged_skipping():
    pat = re.compile(r"(skip|omit|compress)\w*[^.]{0,80}\b(obvious|self-evident|clear enough|trivial)", re.I)
    offenders = [t for t, d in AXIS_KEY_TO_VALUE["method"].items() if pat.search(d)]
    assert offenders == [], offenders


def test_p4_rationale_is_domain_agnostic():
    for s in (OBVIOUS, RECORD):
        assert not re.search(r"\b(tests?|implementation|code|files?|edits?)\b", s, re.I)

GATING = "is not deferred to reach the task faster"
NOSUMMARY = "are performed rather than summarized"


def test_p3_no_summary_rule_without_axis_gate():
    desc = AXIS_KEY_TO_AXIS_DESC["method"]
    # 'performed rather than summarized' was dropped with the gentle axis lines (Sonnet classifier).
    assert NOSUMMARY not in desc and GATING not in desc


def test_p6_method_text_domain_agnostic():
    assert not re.search(r"\b(tests?|implementation|code|files?|edits?|tool calls?)\b", AXIS_KEY_TO_AXIS_DESC["method"], re.I)
