"""The topology axis is described by the text a response contains for its reader.

Sonnet 5.5's safeguard refused any prompt carrying the old opening ("Who the reasoning is
externalised for, and what must therefore be visible in the output"), isolated by bisection on
2026-12-15 with user settings excluded; the reworded opening ran normally under the same conditions.
"""

from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC


def test_topology_axis_names_reader_and_supporting_text():
    desc = AXIS_KEY_TO_AXIS_DESC["topology"]
    assert desc.startswith("τ fixes who R is written for, Reader(R)")
    assert "the support text sup(k) that Reader(R) needs in order to follow or test k" in desc


def test_topology_axis_drops_reasoning_externalisation_wording():
    desc = AXIS_KEY_TO_AXIS_DESC["topology"]
    assert "reasoning is externalised" not in desc
    assert "must therefore be visible in the output" not in desc


def test_method_axis_describes_the_work_not_the_thinking():
    desc = AXIS_KEY_TO_AXIS_DESC["method"]
    assert desc.startswith("Each method m constrains the steps that produce R from the first step, not only the final output;")
    assert "A step is complete iff the evidence it relies on is in the transcript." in desc
    assert "how to think through the problem" not in desc and "planning and intermediate steps" not in desc


def test_preamble_is_not_a_first_person_request():
    from lib.metaPromptConfig import PREAMBLE
    assert PREAMBLE.startswith("REQUEST says what the response does.")
    assert "I want my responses" not in PREAMBLE


def test_witness_documents_assumptions_rather_than_exposing_reasoning():
    from lib.axisConfig import AXIS_KEY_TO_VALUE, AXIS_KEY_TO_LABEL
    d = AXIS_KEY_TO_VALUE["topology"]["witness"]
    assert d.startswith("The response records the material assumptions a reader needs to understand its conclusions.")
    assert "not as a trace of intermediate deliberation" in d
    for old in ("epistemic basis", "advances the reasoning"):
        assert old not in d, old
    assert AXIS_KEY_TO_LABEL["topology"]["witness"] == "Documented assumptions"
