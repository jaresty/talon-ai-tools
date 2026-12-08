"""Regression guard: atomic token 'step' is bound to the unit-of-change, not an
assistant turn, and the response may end only at an enumerated 'Exit:' form.
The allow-list replaces the earlier deny-list ("do not return control ... unless
a step requires user input"), which let agents stop by reporting unfinished work
(see design note 20260522000153-6621: atomic is granularity control only;
evidence sufficiency stays delegated to verification tokens).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from lib.axisConfig import AXIS_KEY_TO_VALUE


def _atomic():
    return AXIS_KEY_TO_VALUE["method"]["atomic"]


def test_atomic_binds_step_to_unit_of_change():
    assert "a step is a single unit of change — not an assistant turn" in _atomic()


def test_atomic_enumerates_permitted_exits():
    d = _atomic()
    for form in ("'Exit: complete'", "'Exit: blocked'", "'Exit: terminal", "'Exit: requester decision"):
        assert form in d, form
    assert set(re.findall(r"'Exit: ([a-z]+(?: [a-z]+)?)", d)) == {"complete", "blocked", "terminal", "requester decision"}


def test_atomic_requires_one_line_per_obligation():
    d = _atomic()
    assert "one line per obligation" in d
    assert "met by:" in d
    assert "— needs: <input> — attempted: <action> — result:" in d
    assert "'Exit: blocked' carries at least one" in d
    assert "together cover every part of the request text" in d


def test_atomic_treats_unaccounted_obligation_as_outstanding():
    assert "is outstanding work: perform it before exiting" in _atomic()


def test_atomic_disclaims_evidence_sufficiency():
    assert "Whether that evidence is sufficient is for verification tokens to judge" in _atomic()


def test_atomic_drops_deny_list_exception():
    d = _atomic()
    assert "do not return control" not in d
    assert "unless a step requires user input" not in d


# Method tokens whose names are ordinary words the definition uses in their plain sense.
PLAIN_WORDS = {"own"}


def test_atomic_names_no_other_method_token():
    d = _atomic()
    others = [t for t in AXIS_KEY_TO_VALUE["method"] if t not in {"atomic"} | PLAIN_WORDS]
    named = [t for t in others if re.search(rf"\b{re.escape(t)}\b", d)]
    assert named == []


def test_shipped_grammar_carries_atomic_definition():
    with open(os.path.join(ROOT, "internal/barcli/embed/prompt-grammar.json")) as f:
        grammar = json.load(f)
    assert _atomic() in set(_strings(grammar))


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)
