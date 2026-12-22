"""Axis descriptions state a relation and bind their operator symbol. With ground and falsify active and every
rendered axis line revised, a Sonnet run completed the task without a refusal (checked 2026-12-20); the operator
text below is unchanged from the version that passed Sonnet's classifier, except directional, which was revised on 2026-12-22
to define its framings once and has not been re-checked against it."""
import json, pathlib
from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC
from lib.metaPromptConfig import AXIS_INTERACTION

ROOT = pathlib.Path(__file__).resolve().parents[1]
WANT = {
    "completeness": "κ bounds how deeply the response R treats any part of F: for each part x of F, the treatment of x goes no further than κ allows. κ changes depth only; it does not change which parts of F are in scope.",
    "scope": "Each scope s names a question Q_s that can be asked of any part of the subject; up to three scopes. F is the subject with Q_{s₁}, …, Q_{s_k} asked together of each of its parts x: the answers A_i(x) form one finding about x, and the findings about F include at least one claim resting on more than one A_i.",
    "method": "Each method m constrains the steps that produce R from the first step, not only the final output; up to five methods m₁ … m_j hold jointly, together M. If step b relies on step a, a's result precedes b. A step is complete iff the evidence it relies on is in the transcript. Each step is taken to depth κ, however obvious its result.",
    "form": "R = φ(claims): φ rearranges the claims of R and neither adds nor removes any; connective text may be added. With a channel, the channel fixes the format and φ arranges the claims within it.",
    "channel": "Each active channel c is a separate delivery of R, and the deliveries do not join. Where a delivery has a construct that can carry text another axis requires, that text goes in the construct; where it has none, it goes in a block beside the delivery.",
    "directional": "δ is a position in the space spanned by abstract–concrete and reflect–act; a compound is a region of that space held at once. Facts(R) ⊆ Facts(F) ∪ Illustrations: δ changes the angle on F and adds no facts. δ = (δ_v, δ_h), each an end of its axis, the whole axis, or unset. Each fact f of R is presented in one framing on each axis: Gen(f) ⇔ f is presented as an instance of a pattern the response states; Con(f) ⇔ f is presented as a specific the subject gives; Str(f) ⇔ f is presented by how the parts it concerns are arranged and what that arrangement implies; Do(f) ⇔ f is presented by what to do about it or what it extends to; Free(f) ⇔ the subject allows either framing of f on that axis without loss. A coordinate at an end resolves every Free fact on its axis toward that end and presents at least one fact so; a coordinate at the whole axis presents some facts in each framing and ties each framing to a fact the other covers; an unset coordinate resolves none.",
    "topology": "τ fixes who R is written for, Reader(R), and for each conclusion k the support text sup(k) that Reader(R) needs in order to follow or test k, with pos(sup(k)) < pos(k); sup(k) is empty when no reader needs any. Under an absolute completeness cap, sup(k) is its shortest labelled form: the label and each conclusion's reference to sup(k) remain, and only the elaboration is suppressed.",
}
COMBINE = 'Tokens combine by precedence, like operators in an expression; completeness sets how far each method step goes. Operators: s₁ × s₂ (product) asks each scope\'s question of what the other scope names, so the scopes become one focus; m ∘ F (application) carries out method m on focus F, so m ∘ (s₁ × s₂) is one term and never m + (s₁ × s₂), and several methods apply jointly; ⟨κ, δ⟩ F (parameter) sets the depth and angle at which F is treated by the completeness and directional tokens; φ[ … ] (arrangement) lays out the whole by the form token; τ⟪ … ⟫ (audience) sets, by the topology token, who the arranged whole is written for and what supporting text it carries; c₁ ⊕ c₂ (sum) keeps channels as separate deliveries that do not join. Precedence, tightest first: × > ∘ > ⟨⟩ > φ[ ] > τ⟪ ⟫ > ⊕. A build therefore reads R = ⊕_c τ⟪ φ[ ⟨κ, δ⟩ ( M ∘ (s₁ × s₂ × …) ) ] ⟫. In every token definition, "the subject" denotes F, the focus the scopes form; it denotes the raw subject only when no scope is present. Where a product is not meaningful for some part, that part falls back to s₁ + s₂, listed side by side, and the response names it. A composition rule for a specific pair governs over these defaults by redefining that pair\'s join.'


def _body(line):
    return line


def test_axis_descriptions_are_gentle():
    assert {k: AXIS_KEY_TO_AXIS_DESC[k] for k in WANT} == {k: _body(v) for k, v in WANT.items()}


def test_axis_interaction_is_gentle():
    assert AXIS_INTERACTION == COMBINE


def test_shipped_grammar_carries_them():
    g = json.loads((ROOT / "internal/barcli/embed/prompt-grammar.json").read_text())
    assert {k: g["axes"]["axis_descriptions"][k] for k in WANT} == {k: _body(v) for k, v in WANT.items()}
    assert g["axis_interaction"] == COMBINE
