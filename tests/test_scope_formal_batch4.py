"""motifs, view, assume, thing, mean: each stated as relations over givens the subject supplies. mean keeps
definition and categorization and thing keeps the units in view; purpose, interpretation and exclusion
belong to the tokens that already own them, so their wording and routing moved with them."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE, axis_token_metadata
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["scope"][token]


def _meta():
    return axis_token_metadata()["scope"]


def test_motifs_states_structure_preserving_recurrence_and_near_misses():
    d = _d("motifs")
    assert "identifying repeated configurations or isomorphic patterns" in d
    assert "Match(l, l′) ⇔ a one-to-one map of parts(l) onto parts(l′) carries every relation of rel(l) to a relation of rel(l′)" in d
    assert "Rec(f) ⇔ f is a structure with Match between at least two places that exhibit it" in d
    assert "Near(l, l′) ⇔ ¬Match(l, l′) and a one-to-one map carries every relation of rel(l) except those of one named part" in d
    assert "undefined" in d


def test_view_attributes_every_statement_to_a_position():
    d = _d("view")
    assert "making that viewpoint explicit without asserting it as definitive" in d
    assert "Vis(v, x) ⇔ x is observable from position v ∈ V or acts on v" in d
    assert "Hid(v, x) ⇔ ¬Vis(v, x)" in d
    assert "Diff(v, w, x) ⇔ x appears differently from v and from w" in d
    assert "asserts none as the subject's own" in d
    assert "a position the subject does not give is not assumed" in d


def test_assume_finds_the_premises_a_conclusion_hinges_on_that_the_subject_does_not_state():
    d = _d("assume")
    assert d.startswith("The response focuses on explicit or implicit premises that must hold")
    assert "Hinge(a, c) ⇔ c ∈ C would not hold if a failed" in d
    assert "Said(a) ⇔ the subject states a" in d
    assert "Latent(a) ⇔ Hinge(a, c) for some c ∧ ¬Said(a)" in d
    assert "Ground(a) ⇔ the subject gives a reason to accept a" in d
    assert "a premise for which the subject gives no c is not named" in d


def test_thing_keeps_the_units_in_view_and_drops_exclusion():
    d = _d("thing")
    assert d.startswith("The response focuses on what entities are in view")
    assert "excluded" not in d
    assert "Disj(x, y) ⇔ x and y share no part" in d
    assert "Nest(x, y) ⇔ every part of x is a part of y" in d
    assert "a unit the subject does not name is not added" in d


def test_mean_keeps_definition_and_categorization_and_drops_purpose_and_interpretation():
    d = _d("mean")
    assert "its definitions, categorization, or theoretical role" in d
    for word in ("purpose", "interpretation"):
        assert word not in d, word
    assert "Inst(x, t) ⇔ x meets every condition in Def(t)" in d
    assert "Frin(x, t) ⇔ x meets some but not all conditions in Def(t)" in d
    assert "Under(t, K) ⇔ every Inst of t is an Inst of K" in d
    assert "a condition the subject does not give is undefined" in d


def test_the_purpose_heuristic_moved_from_mean_to_jobs():
    meta = _meta()
    assert "what is the purpose of" not in meta["mean"]["heuristics"]
    assert "what is the purpose of" in meta["jobs"]["heuristics"]


def test_no_distinction_still_says_thing_excludes_anything():
    for token, entry in _meta().items():
        for dist in entry["distinctions"]:
            assert "which entities are in view and which are excluded" not in dist["note"], (token, dist["token"])


def test_thing_and_dam_name_each_other():
    meta = _meta()
    assert "dam" in {d["token"] for d in meta["thing"]["distinctions"]}
    assert "thing" in {d["token"] for d in meta["dam"]["distinctions"]}


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {
        "motifs": ("Match", "Rec", "Near"),
        "view": ("Vis", "Hid", "Diff"),
        "assume": ("Hinge", "Said", "Latent", "Ground"),
        "thing": ("Disj", "Nest"),
        "mean": ("Inst", "Frin", "Under"),
    }
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\(", _d(token)), (token, name)
