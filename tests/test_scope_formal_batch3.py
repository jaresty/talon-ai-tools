"""must, dam, afford, authority, storage, cross, percept, jobs, product: each stated as relations over givens
the subject supplies, with a relation whose terms the subject does not give undefined or unnamed."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["scope"][token]


def test_must_names_imposed_and_guaranteed_constraints_what_they_protect_and_what_follows():
    d = _d("must")
    assert d.startswith("The response focuses on what the subject must always satisfy")
    assert "Imp(n) ⇔ n ∈ N is imposed on the subject from outside" in d
    assert "Gua(n) ⇔ n ∈ N is guaranteed by the subject from inside" in d
    assert "Lapse(n) ⇔ n stops holding" in d
    assert "a constraint the subject does not give is not named" in d


def test_dam_places_each_thing_inside_outside_or_leaves_it_unplaced():
    d = _d("dam")
    assert d.startswith("The response focuses on containment boundaries")
    assert "Within(x, B) ⇔ the subject places x inside B" in d
    assert "Kept(x, B) ⇔ the subject says x is kept out of B" in d
    assert "Gray(x, B) ⇔ ¬Within(x, B) ∧ ¬Kept(x, B)" in d
    assert "it does not place a Gray x on either side" in d


def test_afford_separates_practically_open_from_merely_possible_and_structure_from_preference():
    d = _d("afford")
    assert d.startswith("The response focuses on the actions the subject makes available")
    assert "Prac(a) ⇔ a ∈ A is practically open given the subject's structure" in d
    assert "Mere(a) ⇔ a ∈ A ∧ ¬Prac(a)" in d
    assert "Up(a) ⇔ the structure foregrounds a" in d
    assert "Down(a) ⇔ the structure suppresses a" in d
    assert "Shaped(y) ⇔ outcome y would differ if the structure changed with preferences and incentives held fixed" in d


def test_authority_ties_an_outcome_to_the_actor_whose_selection_changes_it():
    d = _d("authority")
    assert "and how their choices influence results" in d
    assert "Can(p, o) ⇔ p can select o ∈ Opt(p)" in d
    assert "Decides(p, y) ⇔ with every other actor's selection held fixed, a different selection by p gives a different outcome y" in d
    assert "is not explained by choice" in d


def test_storage_states_medium_lifetime_recovery_and_loss_conditions():
    d = _d("storage")
    assert d.startswith("The response focuses on the storage dimension")
    assert "med(d) the medium holding d ∈ D" in d
    assert "Recov(d) ⇔ the subject guarantees d can be restored after loss" in d
    assert "Risk(d, c) ⇔ condition c loses or corrupts d in med(d)" in d
    assert "a guarantee the subject does not give is undefined" in d


def test_cross_states_where_a_concern_appears_how_it_passes_and_where_it_splits():
    d = _d("cross")
    assert "become distributed across partitions" in d
    assert "At(k) ⊆ U the units where k appears" in d
    assert "Spans(k) ⇔ k appears in more than one unit" in d
    assert "Seam(k, u, v) ⇔ k passes from u ∈ U to v ∈ U" in d
    assert "Split(k) ⇔ the subject treats k differently in at least two units of At(k)" in d


def test_percept_states_first_receding_grouped_and_hard_to_take_in():
    d = _d("percept")
    assert d.startswith("The response focuses on how the subject presents to a perceiver.")
    assert "First = the element with the greatest sal" in d
    assert "Recede(e) ⇔ sal(e) is lower than sal(f) for an f the subject places beside e" in d
    assert "Grp(e, f) ⇔ q takes e and f as one unit" in d
    assert "Hard(c) ⇔ taking in content c requires directing attention away from First" in d


def test_jobs_separates_pressures_that_persist_without_any_solution():
    d = _d("jobs")
    assert d.startswith("The response focuses on the outcomes the subject is trying to achieve")
    assert "Pers(p, o) ⇔ Bears(p, o) holds after every member of S is removed" in d
    assert "Firm(o) ⇔ some p has Pers(p, o)" in d
    assert "Conv(o) ⇔ ¬Firm(o)" in d


def test_product_states_need_give_stake_and_whether_the_exchange_is_met():
    d = _d("product")
    assert d.startswith("The response focuses on the people or parties the subject serves.")
    assert "Meet(y) ⇔ give(y) satisfies need(y)" in d
    assert "Touch(c, y) ⇔ concern c bears on the exchange between the subject and y" in d
    assert "states a concern c only when some y has Touch(c, y)" in d


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {
        "must": ("Imp", "Gua", "Lapse"),
        "dam": ("Within", "Kept", "Gray"),
        "afford": ("Prac", "Mere", "Up", "Down", "Shaped"),
        "authority": ("Can", "Decides"),
        "storage": ("Recov", "Risk"),
        "cross": ("Spans", "Seam", "Split"),
        "percept": ("First", "Recede", "Grp", "Hard"),
        "jobs": ("Pers", "Firm", "Conv"),
        "product": ("Meet", "Touch"),
    }
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\(|(?<![A-Za-z_]){name} =", _d(token)), (token, name)
