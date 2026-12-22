"""syn: a model built from sensory metaphor alone, stated as relations between the model's elements and the
subject's; the variation changes a dimension native to the sense that carries no subject meaning."""

import re

from lib.axisConfig import (
    AXIS_KEY_TO_KANJI,
    AXIS_KEY_TO_LABEL,
    AXIS_KEY_TO_ROUTING_CONCEPT,
    AXIS_KEY_TO_VALUE,
    axis_token_metadata,
)
from tests.test_predicate_names_unique import _repo_places, duplicated


def _syn():
    return AXIS_KEY_TO_VALUE["method"]["syn"]


def test_models_the_difficult_structure_through_sensory_metaphor_alone():
    d = _syn()
    assert d.startswith("The response explains the difficult structure through sensory metaphor alone.")
    assert "M the elements of one model built from the smallest set of senses that suffices" in d
    assert "μ(m) ∈ S what m stands for" in d
    assert "st(s) the status the subject gives s (observed, inferred, or unknown)" in d


def test_every_element_maps_earns_its_place_and_keeps_the_subjects_status():
    d = _syn()
    assert "Faith(m) ⇔ μ(m) is defined" in d
    assert "Keep(m) ⇔ removing m loses a discrimination the model supports" in d
    assert "Pres(m) ⇔ the status m conveys equals st(μ(m))" in d
    assert "removes each m without Faith or Keep" in d


def test_a_variation_changes_a_sense_native_dimension_that_carries_no_subject_meaning():
    d = _syn()
    assert "Var(τ, d) ⇔ τ changes a dimension d native to the sense, d carries no μ, and the elements and relations modelled are unchanged" in d
    assert "Cons(τ) ⇔ a relation among elements of S is unchanged by τ and was not evident before it" in d
    assert "only when one exists, otherwise says none does" in d


def test_names_the_implication_and_no_other_token_and_prescribes_no_line_form():
    d = _syn()
    assert "names the practical implication the model makes available" in d
    for form in ("a line '", "'Model:", "'Mapping:"):
        assert form not in d, form
    for other in ("analog", "gauge", "percept", "lateral", "models"):
        assert not re.search(rf"(?<![A-Za-z]){other}(?![A-Za-z])", d), other


def test_predicate_names_are_defined_here_alone():
    assert duplicated(_repo_places()) == {}
    for name in ("Faith", "Keep", "Pres", "Var", "Cons"):
        assert re.search(rf"(?<![A-Za-z_]){name}\(", _syn()), name


def test_label_kanji_and_routing_concept():
    assert AXIS_KEY_TO_LABEL["method"]["syn"] == "Sensory model with explicit mapping"
    assert AXIS_KEY_TO_KANJI["method"]["syn"] == "官"
    assert AXIS_KEY_TO_ROUTING_CONCEPT["method"]["syn"] == "Sensory metaphor model"


def test_has_heuristics_and_reciprocal_distinctions():
    meta = axis_token_metadata()
    syn = meta["method"]["syn"]
    assert syn["heuristics"]
    targets = {d["token"] for d in syn["distinctions"]}
    assert {"analog", "gauge", "percept"} <= targets
    assert "syn" in {d["token"] for d in meta["method"]["analog"]["distinctions"]}
    for scope in ("gauge", "percept"):
        assert "syn" in {d["token"] for d in meta["scope"][scope]["distinctions"]}, scope
