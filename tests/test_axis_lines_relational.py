"""Per-axis explanation lines: each states a relation, binds its operator symbol, and lists no closed set of
values (the values belong to the tokens). The six axes without an operator symbol are unchanged one-line glosses.

These lines are read by models in every build and shown to people in the web app, so the wording is pinned.
"""

from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC as D

UNCHANGED = {
    "audience": "Who this is for — shapes vocabulary, depth, and framing.",
    "intent": "The purpose of the response — the motivation the speaker has.",
    "persona_preset": "A bundled preset combining voice, audience, and tone in one choice.",
    "task": "What the response does — the primary action to perform.",
    "tone": "The emotional register — how the response sounds.",
    "voice": "Who is speaking — the perspective and expertise level.",
}


# [P1.1] completeness is an upper bound on depth that leaves scope alone
def test_completeness_bounds_depth_only():
    d = D["completeness"]
    assert d.startswith("κ bounds how deeply the response R treats any part of F")
    assert "κ changes depth only; it does not change which parts of F are in scope." in d


# [P1.2] scope asks every question of the same parts, and the findings join them
def test_scope_is_a_joint_finding():
    d = D["scope"]
    assert "Each scope s names a question Q_s that can be asked of any part of the subject; up to three scopes." in d
    assert "the answers A_i(x) form one finding about x" in d
    assert "at least one claim resting on more than one A_i" in d


# [P1.3] method constrains steps by order and evidence, jointly
def test_method_orders_steps_and_requires_evidence():
    d = D["method"]
    assert "up to five methods m₁ … m_j hold jointly, together M" in d
    assert "If step b relies on step a, a's result precedes b." in d
    assert "A step is complete iff the evidence it relies on is in the transcript." in d
    assert "Each step is taken to depth κ, however obvious its result." in d


# [P1.4] directional adds an angle and no facts
def test_directional_changes_the_angle_not_the_facts():
    d = D["directional"]
    assert d.startswith("δ is a position in the space spanned by abstract–concrete and reflect–act")
    assert "Facts(R) ⊆ Facts(F) ∪ Illustrations" in d


# [P1.5] topology fixes a reader and puts support before conclusions
def test_topology_puts_support_before_conclusions():
    d = D["topology"]
    assert d.startswith("τ fixes who R is written for, Reader(R)")
    assert "pos(sup(k)) < pos(k)" in d
    assert "sup(k) is empty when no reader needs any." in d


# [P1.5b] under an absolute completeness cap the support text keeps its label and reference
def test_topology_cap_keeps_label_and_reference():
    d = D["topology"]
    assert "Under an absolute completeness cap, sup(k) is its shortest labelled form" in d
    assert "the label and each conclusion's reference to sup(k) remain, and only the elaboration is suppressed" in d


# [P1.6] form rearranges claims and never changes them
def test_form_rearranges_claims():
    d = D["form"]
    assert d.startswith("R = φ(claims)")
    assert "neither adds nor removes any" in d


# [P1.7] channels are separate deliveries; the two-branch construct rule is kept
def test_channel_deliveries_are_separate_and_keep_the_two_branches():
    d = D["channel"]
    assert "separate delivery of R, and the deliveries do not join" in d
    assert "has a construct that can carry text another axis requires" in d
    assert "where it has none" in d


# [P1.8] persona changes expression only
def test_persona_changes_expression_only():
    d = D["persona"]
    assert d.startswith("Persona fixes how R is voiced")
    assert "Facts(R) and the steps of M are unchanged" in d


# [P2.1] the symbols the operator text uses are bound to their axes
def test_operator_symbols_are_bound_to_axes():
    for axis, sym in (("completeness", "κ"), ("scope", "s"), ("method", "m"), ("directional", "δ"),
                      ("form", "φ"), ("topology", "τ"), ("channel", "c")):
        assert sym in D[axis], (axis, sym)
    assert "M" in D["method"]


# [P3.1] no axis line lists the values its tokens supply
def test_no_closed_lists_of_values():
    forbidden = {
        "topology": ["future reader", "live observer", "challenger", "no reader at all"],
        "directional": ["abstract↑", "concrete↓", "reflect←", "act→", "jog is no push"],
        "form": ["bullets, table, recipe", "etc."],
        "channel": ["diagram, script, slides", "etc."],
    }
    for axis, phrases in forbidden.items():
        for p in phrases:
            assert p not in D[axis], (axis, p)


# [P3.2] the wording the model-provider safeguard refused stays out
def test_safeguard_refused_wording_stays_out():
    for axis in ("topology", "method"):
        assert "reasoning is externalised" not in D[axis]
        assert "must therefore be visible in the output" not in D[axis]
        assert "how to think through the problem" not in D[axis]


# [P4.1] the six glosses without an operator symbol are untouched
def test_other_axis_glosses_are_unchanged():
    for axis, text in UNCHANGED.items():
        assert D[axis] == text, axis
