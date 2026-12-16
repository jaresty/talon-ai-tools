"""Axis descriptions are one gentle sentence each (they passed Sonnet's classifier with ground)."""
import json, pathlib
from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC
from lib.metaPromptConfig import AXIS_INTERACTION

ROOT = pathlib.Path(__file__).resolve().parents[1]
WANT = {
    "completeness": "Completeness: how much of the subject the response covers, and how deeply.",
    "scope": "Scope: which aspect of the subject the response concentrates on. Up to three.",
    "method": "Method: the steps the work includes; a step's results appear before the work that relies on them. How much a step is compressed is set by the completeness token, never by how obvious the result seems. A record that a step is complete counts only when the evidence it relies on appears in the transcript.",
    "form": "Form: the shape the response takes.",
    "channel": "Channel: the medium the output is delivered in. Where the channel has a construct that can carry text another axis requires, that text goes in the construct; where it has none, it goes in a block beside the output.",
    "directional": "Directional: the angle the response takes toward the subject. A directional changes the angle from which the subject is treated, never the facts about it: it introduces no detail about the subject that the subject or input does not supply, except where that detail is presented as an illustration rather than as part of the subject.",
    "topology": "Topology: who the response is written for — a future reader picking the work up later, a live observer following each step, a challenger testing each claim, or no reader at all — and what supporting text it includes for them. Where a completeness token caps depth absolutely, that text compresses to its shortest labelled form; only the elaboration is suppressed.",
}
COMBINE = "Tokens on different axes apply together; completeness sets how far each method step goes, and composition rules govern interactions."


def _body(line):
    return line.split(": ", 1)[1][0].upper() + line.split(": ", 1)[1][1:]


def test_axis_descriptions_are_gentle():
    assert {k: AXIS_KEY_TO_AXIS_DESC[k] for k in WANT} == {k: _body(v) for k, v in WANT.items()}


def test_axis_interaction_is_gentle():
    assert AXIS_INTERACTION == COMBINE


def test_shipped_grammar_carries_them():
    g = json.loads((ROOT / "internal/barcli/embed/prompt-grammar.json").read_text())
    assert {k: g["axes"]["axis_descriptions"][k] for k in WANT} == {k: _body(v) for k, v in WANT.items()}
    assert g["axis_interaction"] == COMBINE
