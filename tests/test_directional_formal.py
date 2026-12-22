"""directional: the axis text defines the framings once and each token states only its position, so a lean is
a resolution of the discretionary framing choices, not an addition of facts. A compound is two positions."""

import re

from lib.axisConfig import AXIS_KEY_TO_AXIS_DESC, AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, definers, duplicated

VGEN = "δ_v = Gen: every Free fact on the abstract–concrete axis is presented Gen, and at least one fact is."
VCON = "δ_v = Con: every Free fact on the abstract–concrete axis is presented Con, and at least one fact is."
VALL = "δ_v is the whole axis: some facts are presented Gen and some Con, and each framing is tied to a fact the other covers."
HSTR = "δ_h = Str: every Free fact on the reflect–act axis is presented Str, and at least one fact is."
HDO = "δ_h = Do: every Free fact on the reflect–act axis is presented Do, and at least one fact is."
HALL = "δ_h is the whole axis: some facts are presented Str and some Do, and each framing is tied to a fact the other covers."

VERT = {"fog": VGEN, "dig": VCON, "fig": VALL, "fly": VGEN, "dip": VCON, "fip": VALL}
HORIZ = {"rog": HSTR, "ong": HDO, "bog": HALL}
SOLO = {"fog": (VGEN, None), "dig": (VCON, None), "fig": (VALL, None), "rog": (None, HSTR), "ong": (None, HDO), "bog": (None, HALL)}
COMPOUNDS = {f"{v} {h}": (VERT[v], HORIZ[h]) for v in ("fly", "dip", "fip") for h in ("rog", "ong", "bog")}
NAMES = ("fog", "dig", "fig", "rog", "ong", "bog", "fly", "dip", "fip", "jog")


def _ax():
    return AXIS_KEY_TO_AXIS_DESC["directional"]


def _d(token):
    return AXIS_KEY_TO_VALUE["directional"][token]


def test_axis_text_keeps_the_position_model_and_the_no_facts_rule():
    d = _ax()
    assert d.startswith("δ is a position in the space spanned by abstract–concrete and reflect–act; a compound is a region of that space held at once.")
    assert "Facts(R) ⊆ Facts(F) ∪ Illustrations: δ changes the angle on F and adds no facts." in d


def test_axis_text_defines_each_framing_and_the_discretionary_choice_once():
    d = _ax()
    assert "δ = (δ_v, δ_h), each an end of its axis, the whole axis, or unset." in d
    assert "Gen(f) ⇔ f is presented as an instance of a pattern the response states" in d
    assert "Con(f) ⇔ f is presented as a specific the subject gives" in d
    assert "Str(f) ⇔ f is presented by how the parts it concerns are arranged and what that arrangement implies" in d
    assert "Do(f) ⇔ f is presented by what to do about it or what it extends to" in d
    assert "Free(f) ⇔ the subject allows either framing of f on that axis without loss" in d


def test_axis_text_states_the_lean_with_an_observable_floor():
    d = _ax()
    assert "A coordinate at an end resolves every Free fact on its axis toward that end and presents at least one fact so" in d
    assert "a coordinate at the whole axis presents some facts in each framing and ties each framing to a fact the other covers" in d
    assert "an unset coordinate resolves none" in d


def test_framing_names_are_defined_at_axis_level_alone():
    places = _repo_places()
    assert "axis:directional" in places
    owners = definers(places)
    for name in ("Gen", "Con", "Str", "Do", "Free"):
        assert owners[name] == {"axis:directional"}, name
    assert duplicated(places) == {}


def test_each_solo_token_states_only_its_own_position():
    for token, (v, h) in SOLO.items():
        d = _d(token)
        assert d.startswith("The response additionally orients"), token
        assert (v in d) if v else ("δ_v" not in d), token
        assert (h in d) if h else ("δ_h" not in d), token


def test_each_compound_is_the_pair_of_its_two_positions():
    assert len(COMPOUNDS) == 9
    for token, (v, h) in COMPOUNDS.items():
        d = _d(token)
        assert d.startswith("The response additionally orients"), token
        assert v in d and h in d, token


def test_jog_leaves_delta_unset():
    d = _d("jog")
    assert d.startswith("The response applies no directional orientation.")
    assert "δ is unset: no framing is resolved." in d
    assert "δ_v" not in d and "δ_h" not in d


def test_tokens_define_nothing_and_name_no_other_token():
    for token, d in AXIS_KEY_TO_VALUE["directional"].items():
        assert "⇔" not in d, token
        for name in NAMES:
            assert not re.search(rf"(?<![A-Za-z]){name}(?![A-Za-z])", d), (token, name)
