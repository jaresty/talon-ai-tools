"""Formal bar definitions: a predicate name is defined in exactly one token description or composition
entry, so two tokens that are active together never give one name two meanings (orthogonality).
Both definition forms are matched: 'Name(args) ⇔ ...' / 'Name(args) = ...' and 'Name(args) is ...'."""

import re
from collections import defaultdict

from lib.axisConfig import AXIS_KEY_TO_VALUE
from lib.compositionConfig import COMPOSITIONS

_DEF = re.compile(r"(?<![A-Za-z_])([A-Z][A-Za-z]*)\([^()]*(?:\([^()]*\))?[^()]*\)\s*(?:⇔|=(?!=)|is\b)")


def definers(places):
    """Map each predicate name to the set of places that define it."""
    by_name = defaultdict(set)
    for place, text in places.items():
        for m in _DEF.finditer(text):
            by_name[m.group(1)].add(place)
    return by_name


def duplicated(places):
    return {n: sorted(p) for n, p in definers(places).items() if len(p) > 1}


def _repo_places():
    places = {}
    for axis, tokens in AXIS_KEY_TO_VALUE.items():
        for token, text in tokens.items():
            places[f"{axis}.{token}"] = text
    for c in COMPOSITIONS:
        places[f"composition:{c['name']}"] = c["prose"]
    return places


# Duplicates that predate this guard. Each needs a reason; the test below compares for equality, so a
# new duplicate fails it and an exception that is no longer a duplicate must be removed from here.
KNOWN_DUPLICATES = {
    # ground: P(x) = P1(x) ∧ … ∧ Pn(x) (the conjunction of properties); falsify: P(A) = records on which A passes.
    # Renaming means editing two core tokens that are used together; tracked as a follow-up, not done here.
    "P": ["method.falsify", "method.ground"],
}


# [P1.1] every predicate name has exactly one definer in the shipped definitions, apart from the known list
def test_no_predicate_name_is_defined_in_two_places():
    assert duplicated(_repo_places()) == KNOWN_DUPLICATES


# [P2.1] depends states no ordering predicate of its own; the axis preamble already carries it
def test_depends_defines_no_ordered_predicate():
    assert "Ordered" not in AXIS_KEY_TO_VALUE["method"]["depends"]


# [P3.1] depends and lever each name their reachability relation distinctly, and neither uses Reach
def test_reachability_relations_have_distinct_names():
    depends = AXIS_KEY_TO_VALUE["method"]["depends"]
    lever = AXIS_KEY_TO_VALUE["scope"]["lever"]
    assert "Prop(c)" in depends and "Infl(x, y)" in lever
    assert "Reach" not in depends and "Reach" not in lever


# [P4.1] the detector flags a name defined twice with the arrow or equals form
def test_detector_flags_a_duplicate_in_the_equivalence_form():
    assert duplicated({"a": "Foo(x) ⇔ p", "b": "Foo(y) = q"}) == {"Foo": ["a", "b"]}


# [P4.2] the detector flags a name defined twice with the 'is' form
def test_detector_flags_a_duplicate_in_the_is_form():
    assert duplicated({"a": "Foo(x) is p", "b": "Foo(y) is q"}) == {"Foo": ["a", "b"]}


# [P4.3] the detector flags a name defined once in each form
def test_detector_flags_a_duplicate_across_forms():
    assert duplicated({"a": "Foo(x) ⇔ p", "b": "Foo(y) is q"}) == {"Foo": ["a", "b"]}


# [P4.4] the detector passes unique names, and a name defined twice inside one place
def test_detector_passes_unique_names_and_repeats_within_one_place():
    assert duplicated({"a": "Foo(x) ⇔ p; Bar(y) is q", "b": "Baz(x) = r"}) == {}
    assert duplicated({"a": "Foo(x) = p. Foo(x) is q"}) == {}
