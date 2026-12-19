"""lever: intervention points stated as relations over the subject's influence structure; a lever is
a place where a relation holds, and the response names no change to it."""

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _lever():
    return AXIS_KEY_TO_VALUE["scope"]["lever"]


def test_defines_influence_structure_and_strength_only_where_given():
    d = _lever()
    assert d.startswith("The response focuses on intervention points.")
    assert "elements with influence relations x → y, y a behaviour or stable state of interest" in d
    assert "G(x → y) the strength of an influence where the subject gives one" in d


def test_reach_cut_and_strength_are_relations():
    d = _lever()
    assert "Reach(x, y) ⇔ a path of influences leads from x to y" in d
    assert "Cut(x, y) ⇔ every such path passes through x" in d
    assert "G(x, y) is the product of the strengths along a path of influences from x to y" in d


def test_lever_holds_by_cut_loop_gain_or_strength():
    d = _lever()
    assert "Lever(x, y) ⇔ Reach(x, y) ∧ (Cut(x, y) ∨ x lies on a feedback loop whose gain changes with x ∨ G(x, y) exceeds G(x′, y) for each other x′ with Reach(x′, y))" in d


def test_order_follows_meadows():
    assert "a lever's order follows Meadows' ordering, from parameter through delay, loop, information flow, rule and goal" in _lever()


def test_a_lever_is_a_place_not_a_proposal():
    d = _lever()
    assert "A lever is a place where Lever(x, y) holds" in d
    assert "which of Reach, Cut, loop gain or G makes it hold, and names no change to x" in d


def test_comparisons_without_strengths_are_decided_by_structure_or_left_undefined():
    assert "A comparison the subject gives no strengths for is decided by structure alone, and left undefined if structure does not decide it" in _lever()
