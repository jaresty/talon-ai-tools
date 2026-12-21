"""cause, edges, struct, relations: each stated as relations over givens the subject supplies, with a
relation whose terms the subject does not give undefined, so the response cannot supply a value for it."""

import re

from lib.axisConfig import AXIS_KEY_TO_VALUE
from tests.test_predicate_names_unique import _repo_places, duplicated


def _d(token):
    return AXIS_KEY_TO_VALUE["scope"][token]


def test_cause_separates_established_from_assumed_and_necessary_from_contributing():
    d = _d("cause")
    assert d.startswith("The response focuses on what produces what in the subject.")
    assert "Link(x, y) ⇔ the subject says that x ∈ E produces y ∈ E" in d
    assert "Est(x, y) ⇔ Link(x, y) ∧ the subject gives Mech(x, y)" in d
    assert "Asm(x, y) ⇔ Link(x, y) ∧ the subject does not give Mech(x, y)" in d
    assert "Nec(x, y) ⇔ y does not occur unless x occurs" in d
    assert "Contrib(x, y) ⇔ Link(x, y) ∧ ¬Nec(x, y)" in d
    assert "the causes of each y and the effects of each x" in d
    assert "undefined for that link" in d


def test_edges_states_start_stop_and_what_crosses():
    d = _d("edges")
    assert d.startswith("The response focuses on the edges of the subject's life.")
    assert "Req(u) the conditions the subject needs in order for Begin(u) to occur" in d
    assert "Clean(u) ⇔ Post(u) holds at End(u)" in d
    assert "Intr(u) ⇔ End(u) occurs while Post(u) does not hold" in d
    assert "Fly(u) = the work started and not finished at End(u)" in d
    assert "Carry(e) the things that cross edge e" in d
    assert "undefined for u" in d


def test_struct_states_dependencies_loops_isolates_and_components():
    d = _d("struct")
    assert d.startswith("The response focuses on how the parts of the subject are arranged and related.")
    assert "Dep(x, y) ⇔ x ∈ V needs y ∈ V in order to function" in d
    assert "Cyc(x) ⇔ x lies on a loop of Dep" in d
    assert "Isol(x) ⇔ no relation the subject gives joins x to any other part" in d
    assert "Comp(S) ⇔ S is a maximal set of parts each reachable from the others" in d
    assert "undefined for that part" in d


def test_relations_states_types_symmetry_transitivity_and_what_a_type_binds():
    d = _d("relations")
    assert d.startswith("The response treats the connections between entities as the primary object of study.")
    assert "Let T be the relationship types present in the subject" in d
    assert "Sym(t) ⇔ (x, y) ∈ t implies (y, x) ∈ t" in d
    assert "Tran(t) ⇔ (x, y) ∈ t and (y, z) ∈ t imply (x, z) ∈ t" in d
    assert "Bind(t, x) ⇔ removing t from the structure changes what x can be or do" in d
    assert "undefined" in d


def test_predicate_names_are_defined_in_one_place_each():
    assert duplicated(_repo_places()) == {}
    owners = {
        "cause": ("Link", "Est", "Asm", "Nec", "Contrib"),
        "edges": ("Clean", "Intr", "Fly"),
        "struct": ("Dep", "Cyc", "Isol", "Comp"),
        "relations": ("Sym", "Tran", "Bind"),
    }
    for token, names in owners.items():
        for name in names:
            assert re.search(rf"(?<![A-Za-z_]){name}\(", _d(token)), (token, name)


def test_no_formal_scope_prescribes_a_line_form():
    for token in ("cause", "edges", "struct", "relations"):
        for form in ("a line '", "'Cause:", "'Edges:", "'Struct:", "'Relations:"):
            assert form not in _d(token), (token, form)
