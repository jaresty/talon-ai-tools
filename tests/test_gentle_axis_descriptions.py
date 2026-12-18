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
COMBINE = 'Tokens combine by precedence, like operators in an expression; completeness sets how far each method step goes. Operators: s₁ × s₂ (product) asks each scope\'s question of what the other scope names, so the scopes become one focus; m ∘ F (application) carries out method m on focus F, so m ∘ (s₁ × s₂) is one term and never m + (s₁ × s₂), and several methods apply jointly; ⟨κ, δ⟩ F (parameter) sets the depth and angle at which F is treated by the completeness and directional tokens; φ[ … ] (arrangement) lays out the whole by the form token; τ⟪ … ⟫ (audience) sets, by the topology token, who the arranged whole is written for and what supporting text it carries; c₁ ⊕ c₂ (sum) keeps channels as separate deliveries that do not join. Precedence, tightest first: × > ∘ > ⟨⟩ > φ[ ] > τ⟪ ⟫ > ⊕. A build therefore reads R = ⊕_c τ⟪ φ[ ⟨κ, δ⟩ ( M ∘ (s₁ × s₂ × …) ) ] ⟫. In every token definition, "the subject" denotes F, the focus the scopes form; it denotes the raw subject only when no scope is present. Where a product is not meaningful for some part, that part falls back to s₁ + s₂, listed side by side, and the response names it. A composition rule for a specific pair governs over these defaults by redefining that pair\'s join.'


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
