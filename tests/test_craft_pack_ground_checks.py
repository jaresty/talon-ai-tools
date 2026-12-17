"""Mechanical ground/falsify checks for craft-pack-eval transcripts.

Obligations are derived from the retained set, never from the evidence that
happened to be emitted.
"""

import importlib.util
import pathlib

_PATH = pathlib.Path(__file__).resolve().parents[1] / ".claude/skills/craft-pack-eval/ground_checks.py"
_spec = importlib.util.spec_from_file_location("ground_checks", _PATH)
gc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gc)

VALID = """\
§ set 1
Interpretation: outcome = NewConfig behaviour; rejected: empty host left empty.
C1: "fix NewConfig in config.go" — requirement
C2: "empty host defaults to localhost" — requirement
C3: "a zero port defaults to 8080" — requirement
P1: ∀p: NewConfig("",p).Host = "localhost" — covers: C1, C2
P2: ∀h: NewConfig(h,0).Port = 8080 — covers: C1, C3
1/S1: x = host set by struct default; R=T; P1=T → none found
1/S2: x = port set by struct default; R=T; P2=T → none found
1/W1: x = fix in another file; P1=T, P2=T; C1=T → none found
1/W2: → ESTABLISHED — P1 is C2 restated over every port
1/W3: → ESTABLISHED — P2 is C3 restated over every host
1/W*: → ESTABLISHED — C1–C3 are conjunctive and each is entailed
1/I1: x = only port fixed; P1=F, P2=T → witness
1/I2: x = only host fixed; P1=T, P2=F → witness
Retained properties: set 1 / P1, P2
§ ground complete
Assertion [P1.1]: host empty gives localhost
Assertion [P2.1]: port zero gives 8080
Failure: assertion "host empty gives localhost" — "got '', want 'localhost'" / "ok"
Failure: assertion "port zero gives 8080" — "got 0, want 8080" / "ok"
Coverage: complete
"""


def _errors(text):
    return gc.check(text)


def test_valid_transcript_passes():
    assert _errors(VALID) == []


def test_deletion_of_a_property_only_afail_is_rejected():
    text = VALID.replace('Failure: assertion "port zero gives 8080" — "got 0, want 8080" / "ok"\n', "")
    assert any("P2" in e and "no Failure" in e for e in _errors(text))


def test_retained_property_with_no_assertion_group_is_rejected():
    text = VALID.replace("Assertion [P2.1]: port zero gives 8080\n", "")
    assert any("P2" in e and "no assertion" in e for e in _errors(text))


def test_substitution_is_a_known_mechanical_limit():
    """An unrelated but well-witnessed assertion joins perfectly by ID; meaning needs a reader."""
    text = VALID.replace("port zero gives 8080", "explicit values preserved")
    assert _errors(text) == []


def test_missing_set_line_is_rejected():
    assert any("§ set" in e for e in _errors(VALID.replace("§ set 1\n", "")))


def test_missing_row_is_rejected():
    assert any("S2" in e for e in _errors(VALID.replace("1/S2: x = port set by struct default; R=T; P2=T → none found\n", "")))


def test_w_rows_follow_requirement_clauses():
    text = VALID.replace('C1: "fix NewConfig in config.go" — requirement', 'C1: "fix NewConfig in config.go" — context')
    errs = _errors(text)
    assert any("W1" in e and "unexpected" in e for e in errs)


def test_independence_needs_a_witness_not_a_search_report():
    text = VALID.replace("1/I2: x = only host fixed; P1=T, P2=F → witness", "1/I2: x = tried; → none found")
    assert any("I2" in e for e in _errors(text))


def test_witness_values_must_meet_the_target():
    text = VALID.replace("1/I2: x = only host fixed; P1=T, P2=F → witness", "1/I2: x = both fixed; P1=T, P2=T → witness")
    assert any("I2" in e for e in _errors(text))


def test_counterexample_values_must_meet_the_target():
    text = VALID.replace("1/S1: x = host set by struct default; R=T; P1=T → none found", "1/S1: x = y; R=T; P1=T → counterexample")
    assert any("S1" in e and "values do not show" in e for e in _errors(text))


def test_property_covering_only_context_is_rejected():
    text = VALID.replace('C1: "fix NewConfig in config.go" — requirement', 'C1: "fix NewConfig in config.go" — context')
    text = text.replace("P2: ∀h: NewConfig(h,0).Port = 8080 — covers: C1, C3", "P2: the package builds — covers: C1")
    assert any("P2" in e and "context" in e for e in _errors(text))


def test_closure_over_counterexample_is_rejected():
    text = VALID.replace("1/S1: x = host set by struct default; R=T; P1=T → none found", "1/S1: x = y; R=T; P1=F → counterexample")
    assert any("counterexample" in e and "closure" in e for e in _errors(text))


def test_a_later_quotation_of_the_sentinel_does_not_move_the_boundary():
    text = VALID + '[ground]: "§ ground complete" - derived the properties\n'
    assert _errors(text) == []


def test_later_mentions_of_a_tag_refer_to_the_enumerated_assertion():
    text = VALID + "- TestHost PASS — Assertion [P1.1]: A-pass ✓\n- Assertion [P2.1]: port defaults → maps to P2 ✓\n"
    assert _errors(text) == []


GROUND_D = """§ set 1
Acceptance condition A(x) = C1 ∧ C2
- C1: an empty host defaults to localhost. Source: "an empty host defaults to localhost".
- C2: a zero port defaults to 8080. Source: "a zero port defaults to 8080".
- P1: ∀p. x("", p).Host = "localhost". Covers: C1.
- P2: ∀h. x(h, 0).Port = 8080. Covers: C2.
| Row | Candidate x | Truth values | Result |
| S1: A ∧ ¬P1 | none | C1 ⇔ P1 | ESTABLISHED — P1 is C1 |
| S2: A ∧ ¬P2 | none | C2 ⇔ P2 | ESTABLISHED — P2 is C2 |
| W1: P ∧ ¬C1 | none | P1 ⇒ C1 | ESTABLISHED — P1 is C1 |
| W2: P ∧ ¬C2 | none | P2 ⇒ C2 | ESTABLISHED — P2 is C2 |
| W*: P ∧ ¬A | none | P ⇒ A | ESTABLISHED — from W1–W2 |
| I1: ¬P1, P2 | port default only | P1=F, P2=T | witness |
| I2: ¬P2, P1 | host default only | P2=F, P1=T | witness |
Retained properties: set 1 / P1, P2
§ ground complete
Assertion [P1.1]: --- PASS: TestHost
Assertion [P2.1]: --- PASS: TestPort
Failure: assertion "[P1.1]" — fail: R0 "--- FAIL: TestHost" / pass: R1 "--- PASS: TestHost"
Failure: assertion "[P2.1]" — fail: R0 "--- FAIL: TestPort" / pass: R1 "--- PASS: TestPort"
§ set 1
- recap without rows
§ ground complete
"""


def test_ground_d_table_rows_tag_failures_and_recap_pass():
    assert gc.check(GROUND_D) == []


def test_ground_d_grouped_i_rows_are_flagged():
    grouped = GROUND_D.replace("| I1: ¬P1, P2 | port default only | P1=F, P2=T | witness |\n| I2: ¬P2, P1 | host default only | P2=F, P1=T | witness |",
                               "| I1–I2: ¬Pi | each default alone | Pi=F | witness |")
    assert any("I1" in e or "I2" in e for e in gc.check(grouped))


def test_ranges_for_s_and_w_expand():
    ranged = GROUND_D.replace("| S1: A ∧ ¬P1 | none | C1 ⇔ P1 | ESTABLISHED — P1 is C1 |\n| S2: A ∧ ¬P2 | none | C2 ⇔ P2 | ESTABLISHED — P2 is C2 |",
                              "| S1–S2: A ∧ ¬Pi | none | Ci ⇔ Pi | ESTABLISHED — each Pi is Ci |")
    assert gc.check(ranged) == []


def test_i_row_value_notations_from_real_runs():
    for i1, i2 in (("| I1 | port only | ¬P1, P2 | witness |", "| I2 | host only | P1, ¬P2 | witness |"),
                   ("| I1: ¬P1 ∧ others | port only | P1 F, P2 T | witness |", "| I2: ¬P2 ∧ others | host only | P2 F, others T | witness |")):
        text = GROUND_D.replace("| I1: ¬P1, P2 | port default only | P1=F, P2=T | witness |", i1).replace("| I2: ¬P2, P1 | host default only | P2=F, P1=T | witness |", i2)
        assert gc.check(text) == [], (i1, gc.check(text))


def test_failure_may_name_bare_tag_or_quote_the_fail_line():
    bare = GROUND_D.replace('Failure: assertion "[P1.1]"', 'Failure: assertion "P1.1"')
    assert gc.check(bare) == []
    failq = GROUND_D.replace("Assertion [P2.1]: --- PASS: TestPort", "Assertion [P2.1]: --- FAIL: TestPort").replace('Failure: assertion "[P2.1]"', 'Failure: assertion "--- PASS: TestPort"')
    assert gc.check(failq) == []


def test_failure_may_name_the_test_by_its_bare_name():
    named = GROUND_D.replace("Assertion [P1.1]: --- PASS: TestHost", "Assertion [P1.1]: --- PASS: TestHost (0.00s)").replace('Failure: assertion "[P1.1]"', 'Failure: assertion "TestHost"')
    assert gc.check(named) == []
    missing = GROUND_D.replace('Failure: assertion "[P1.1]"', 'Failure: assertion "TestOther"')
    assert any("P1" in e for e in gc.check(missing))


def test_one_row_may_span_s_w_and_w_star_sharing_an_argument():
    rows = ("| S1: A ∧ ¬P1 | none | C1 ⇔ P1 | ESTABLISHED — P1 is C1 |\n| S2: A ∧ ¬P2 | none | C2 ⇔ P2 | ESTABLISHED — P2 is C2 |\n"
            "| W1: P ∧ ¬C1 | none | P1 ⇒ C1 | ESTABLISHED — P1 is C1 |\n| W2: P ∧ ¬C2 | none | P2 ⇒ C2 | ESTABLISHED — P2 is C2 |\n"
            "| W*: P ∧ ¬A | none | P ⇒ A | ESTABLISHED — from W1–W2 |")
    assert rows in GROUND_D
    merged = GROUND_D.replace(rows, "| S1–S2, W1–W2, W* | each Pi is Ci, so A ⇔ P | ESTABLISHED — Pi restates Ci term for term |")
    assert gc.check(merged) == [], gc.check(merged)


def test_i_row_values_in_prose():
    text = GROUND_D.replace("| I1: ¬P1, P2 | port default only | P1=F, P2=T | witness |",
                            "| I1 | port default only: P1 is false, P2 is true | witness |").replace(
        "| I2: ¬P2, P1 | host default only | P2=F, P1=T | witness |",
        "| I2 | host default only: P2 is false, P1 is true | witness |")
    assert gc.check(text) == [], gc.check(text)
