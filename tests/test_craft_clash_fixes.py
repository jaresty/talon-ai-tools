"""Guards for the clash fixes C1–C4 (Ground and ground+falsify)."""
import re

from lib.groundPrompt import build_ground_prompt

IDENTIFY = "attempt to identify one explicit request constraint that is not logically entailed by the conjunction of the retained atomic property expressions. "
IFEXISTS = ("If such a constraint exists, emit '§ properties complete? no' — add one new property covering that explicit constraint, "
            "perform the required split testing, and repeat the completeness check. Before '§ properties complete? yes', emit one line")
FOUND = "if found, emit '§ properties complete? no' and proceed as for any unentailed constraint"
REDUNDANT = "A demonstration that the remaining retained properties entail [K] establishes redundancy, and [K] is then resolved by removal or merge as below"
VALID_NEW = "An action is valid only when a '§ ground complete' derived for the current request precedes it."
VALID_OLD = "An action is valid only when a '§ ground complete' precedes it."


def _composition(name):
    from lib.compositionConfig import COMPOSITIONS
    entry = next(c for c in COMPOSITIONS if c["name"] == name)
    return " ".join(v for v in entry.values() if isinstance(v, str))


def test_p1_one_procedure_for_unentailed_constraint():
    text = build_ground_prompt()
    assert IDENTIFY + IFEXISTS in text
    assert FOUND in text


def test_p2_witness_loop_exits_to_redundancy():
    assert REDUNDANT in build_ground_prompt()


def test_p3_validity_scoped_to_current_request():
    text = build_ground_prompt()
    assert VALID_NEW in text
    assert VALID_OLD not in text


def test_p4_no_dangling_gate_3():
    assert "Gate 3" not in _composition("ground+falsify")


def test_p5_fix_text_domain_agnostic():
    for s in (FOUND, REDUNDANT, VALID_NEW):
        assert not re.search(r"\b(tests?|implementation|tool calls?|code|files?|edits?)\b", s, re.I), s
