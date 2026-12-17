"""ground is specification-first (ground D). build_ground_prompt() is the source of truth;
the generated config and shipped grammar must carry it, and its text must state the
targets, case rows and result meanings in domain-agnostic terms."""
import json, pathlib, re
from lib.axisConfig import AXIS_KEY_TO_VALUE
from lib.groundPrompt import build_ground_prompt

ROOT = pathlib.Path(__file__).resolve().parents[1]
AGNOSTIC = re.compile(r"\b(tests?|code|files?|edits?)\b", re.I)


def _norm(s):
    return " ".join(s.split())


def test_generated_config_carries_source():
    assert _norm(AXIS_KEY_TO_VALUE["method"]["ground"]) == _norm(build_ground_prompt())


def test_shipped_grammar_carries_source():
    g = json.loads((ROOT / "internal/barcli/embed/prompt-grammar.json").read_text())
    assert _norm(g["axes"]["definitions"]["method"]["ground"]) == _norm(build_ground_prompt())


def test_source_states_targets_and_case_rows():
    g = build_ground_prompt()
    assert g.startswith("The response produces a Specification")
    assert "fit, ∀x∈X: A(x) ⇔ P(x)" in g and "independence" in g
    for row in ("S<i>: A(x) ∧ ¬Pi(x)", "W<j>: P(x) ∧ ¬Cj(x)", "W*: P(x) ∧ ¬A(x)", "I<i>: ¬Pi(x) ∧ every other P true"):
        assert row in g, row
    assert "none found means no candidate was found; it proves nothing" in g
    assert "prior results do not transfer" in g
    assert "The Specification is complete before any action changes the outcome." in g


def test_source_is_short_and_domain_agnostic():
    g = build_ground_prompt()
    assert len(g) < 1700
    assert not AGNOSTIC.search(g)


def test_source_allows_ranges_for_shared_arguments_only():
    g = build_ground_prompt()
    assert "S, W and W* rows that share one ESTABLISHED argument may share one row (S1–S3, W1–W3, W*); each I row stands alone." in g
