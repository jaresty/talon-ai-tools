"""Guards: an incomplete Ground continues; an early stop carries an attempt with earlier evidence."""
import re

from lib.groundPrompt import build_ground_prompt

CONT = "An incomplete Ground is a construction state, and the response continues the derivation."
STOP = ("The response ends before '§ ground complete' only with a 'Ground blocked:' line that quotes the Ground step needing an input, "
        "names that input, and records 'attempted: <the action taken to obtain it> — result: <text quoted from an earlier tool result or the request>'")
ROUTE = "when the attempt yields the input, emit 'Ground blocked: not found' and continue the derivation"
POS = "the line ends the response only when its quoted result appears verbatim at an earlier transcript position."


def test_p1_incomplete_ground_continues():
    assert CONT in build_ground_prompt()


def test_p2_early_stop_records_attempt():
    assert STOP in build_ground_prompt()


def test_p3_found_routes_back():
    assert ROUTE in build_ground_prompt()


def test_p4_evidence_precedes_stop():
    assert POS in build_ground_prompt()


def test_p5_domain_agnostic():
    for s in (CONT, STOP, ROUTE, POS):
        assert not re.search(r"\b(tests?|implementation|code|files?|edits?|tool calls?)\b", s, re.I), s
