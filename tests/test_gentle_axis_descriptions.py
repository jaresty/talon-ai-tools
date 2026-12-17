"""Axis descriptions are one gentle sentence each (they passed Sonnet's classifier with ground)."""
import json, pathlib
from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC
from lib.metaPromptConfig import AXIS_INTERACTION

ROOT = pathlib.Path(__file__).resolve().parents[1]
WANT = {
    "completeness": "Completeness: how much of the subject the response covers, and how deeply.",
    "scope": "Scope: which aspect of the subject the response concentrates on. Up to three.",
    "method": "Method: the approach the work takes — the way of proceeding applied to the problem, from the first step rather than only in the final output. Up to five can be combined. A step's results appear before the work that relies on them. How much a step is compressed is set by the completeness token, never by how obvious the result seems. A record that a step is complete counts only when the evidence it relies on appears in the transcript.",
    "form": "Form: how the response is organised (bullets, table, recipe, story, map, etc.). With a channel, the channel sets the format and the form organises the content within it.",
    "channel": "Channel: the artifact type or platform the response targets (diagram, script, slides, HTML, image/video, etc.). Where the channel has a construct that can carry text another axis requires, that text goes in the construct; where it has none, it goes in a block beside the output.",
    "directional": "Directional: the angle the response takes toward the subject, on a compass: abstract↑ concrete↓ reflect← act→; jog is no push. A compound spans its directions at once, not in turn: fly = abstract, dip = concrete, fip = both, combined with rog (reflect), ong (act) or bog (both). A directional changes the angle from which the subject is treated, never the facts about it: it introduces no detail about the subject that the subject or input does not supply, except where that detail is presented as an illustration rather than as part of the subject.",
    "topology": "Topology: who the response is written for — a future reader picking the work up later, a live observer following each step, a challenger testing each claim, or no reader at all — and what supporting text it includes for them; that text comes before the conclusions that depend on it. Where a completeness token caps depth absolutely, that text compresses to its shortest labelled form; the label and each conclusion's reference to it survive, and only the elaboration is suppressed.",
}
COMBINE = "Tokens apply together as one lens, combined by gravity: a lighter token attaches to a heavier one and never replaces it; completeness sets how far each method step goes. Let S, M, κ, δ, φ, C be the active scope, method, completeness, directional, form and channel tokens; I the items the response examines; R the response; at(i) the part of R about item i; scopes(σ) ⊆ S the scopes a part σ of R addresses; Rec(m) the records method m's definition requires. Gravity: S ≻ M ≻ {κ, δ} ≻ φ; C does not combine. G1: when S ≠ ∅, I is built from S, and for every i ∈ I and s ∈ S, at(i) addresses s(i) or states at i why s does not apply. G2: when |S| ≥ 2, every section or list σ of R has scopes(σ) ∈ {S, ∅}. G3: for every m ∈ M and i ∈ I, m's result for i appears in at(i); Rec(m) may stand beside I, and Rec(m) ∩ I = ∅. G4: κ and δ set the depth and angle of every at(i). G5: R = φ(I with its attachments); φ arranges I and does not define it. G6: each channel in C names its own delivery target, outside G1–G5. G7: When S = ∅, I is what the task names, and G1–G2 hold trivially. G8: a composition rule for a specific pair governs over G1–G7."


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
