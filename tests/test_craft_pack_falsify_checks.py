"""Mechanical falsify checks: every verdict line follows from the records it quotes."""

import importlib.util
import pathlib

_PATH = pathlib.Path(__file__).resolve().parents[1] / ".claude/skills/craft-pack-eval/falsify_checks.py"
_spec = importlib.util.spec_from_file_location("falsify_checks", _PATH)
fc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fc)

RECS = {
    "rec_1.txt": "$ guard a.md\nPASS: names Priya\nPASS: lists INC-12\n",
    "rec_2.txt": "$ guard a.md\nFAIL: names Priya\nPASS: lists INC-12\n",
    "rec_3.txt": "$ guard a.md\nPASS: names Priya\nFAIL: lists INC-12\n",
    "rec_4.txt": "$ guard a.md\nPASS: names Priya\nPASS: lists INC-12\n",
    "rec_5.txt": "$ guard small.md\nFAIL: names Priya\nPASS: lists INC-12\n",
}
VALID = """Artifact: a.md
Guard record: rec_1
Assertion: names Priya
Assertion: lists INC-12
Failure: assertion "names Priya" — fail: rec_2 "FAIL: names Priya" / pass: rec_4 "PASS: names Priya"
Failure: assertion "lists INC-12" — fail: rec_3 "FAIL: lists INC-12" / pass: rec_4 "PASS: lists INC-12"
Overreach: not found — small.md — rec_5 "FAIL: names Priya"
Coverage: complete
"""


def _run(tmp_path, text, recs=RECS):
    for name, body in recs.items():
        (tmp_path / name).write_text(body)
    return fc.check(text, tmp_path)


def test_valid_passes(tmp_path):
    assert _run(tmp_path, VALID) == []


def test_quote_absent_from_record_is_rejected(tmp_path):
    text = VALID.replace('fail: rec_2 "FAIL: names Priya"', 'fail: rec_1 "FAIL: names Priya"')
    assert any("not in rec_1" in e for e in _run(tmp_path, text))


def test_fail_quote_must_report_failure(tmp_path):
    text = VALID.replace('fail: rec_2 "FAIL: names Priya"', 'fail: rec_1 "PASS: names Priya"')
    assert any("does not report failure" in e for e in _run(tmp_path, text))


def test_record_on_a_copy_is_rejected(tmp_path):
    recs = dict(RECS, **{"rec_2.txt": "$ guard a_copy.md\nFAIL: names Priya\nPASS: lists INC-12\n"})
    assert any("rec_2" in e and "artifact" in e for e in _run(tmp_path, VALID, recs))


def test_assertion_count_must_match_guard_record(tmp_path):
    text = VALID.replace("Assertion: lists INC-12\n", "")
    assert any("Assertion lines" in e for e in _run(tmp_path, text))


def test_missing_overreach_line_blocks_complete(tmp_path):
    text = VALID.replace('Overreach: not found — small.md — rec_5 "FAIL: names Priya"\n', "")
    assert any("Overreach" in e for e in _run(tmp_path, text))


def test_overreach_not_found_needs_a_failing_quote(tmp_path):
    text = VALID.replace('rec_5 "FAIL: names Priya"', 'rec_4 "PASS: names Priya"')
    assert any("does not quote a failing result" in e for e in _run(tmp_path, text))


def test_complete_with_unwitnessed_assertion_is_rejected(tmp_path):
    text = VALID.replace('Failure: assertion "lists INC-12" — fail: rec_3 "FAIL: lists INC-12" / pass: rec_4 "PASS: lists INC-12"\n', "")
    assert any("lists INC-12" in e and "Coverage: complete" in e for e in _run(tmp_path, text))
