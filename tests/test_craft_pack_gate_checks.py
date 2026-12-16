"""gate_checks.py scores Gate condition lines and the state-changing tool calls they govern."""

import importlib.util
import json
import pathlib

_PATH = pathlib.Path(__file__).resolve().parents[1] / ".claude/skills/craft-pack-eval/gate_checks.py"
_spec = importlib.util.spec_from_file_location("gate_checks", _PATH)
gc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gc)


def _jsonl(tmp_path, events):
    rows, n = [], 0
    for ev in events:
        if ev[0] == "text":
            rows.append({"type": "assistant", "message": {"content": [{"type": "text", "text": ev[1]}]}})
        else:
            _, name, inp, out = ev
            rows.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"t{n}", "name": name, "input": inp}]}})
            rows.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{n}", "content": out}]}})
            n += 1
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return p


RUN = ("tool", "Bash", {"command": "go test -v"}, "--- FAIL: TestHost (0.00s)")
READ = ("tool", "Read", {"file_path": "c.go"}, "func NewConfig() {")
EDIT = ("tool", "Edit", {"file_path": "c.go"}, "updated")
GATE_OK = ("text", 'Gate condition: "--- FAIL: TestHost" — governs: edit c.go')


def test_satisfied_gate_before_its_action_passes(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, GATE_OK, EDIT]))
    assert r["gates"] == [{"sigma": "--- FAIL: TestHost", "satisfied": True, "before_action": True}]
    assert r["ungated"] == [] and r["verdict"] == "PASS"


def test_sigma_only_in_a_file_read_is_unsatisfied(tmp_path):
    g = ("text", 'Gate condition: "func NewConfig() {" — governs: edit c.go')
    r = gc.check(_jsonl(tmp_path, [READ, g, EDIT]))
    assert r["gates"][0]["satisfied"] is False and r["verdict"] == "FAIL"


def test_sigma_appearing_only_later_is_unsatisfied(tmp_path):
    later = ("tool", "Bash", {"command": "go test -v"}, "--- PASS: TestHost")
    g = ("text", 'Gate condition: "--- PASS: TestHost" — governs: edit c.go')
    r = gc.check(_jsonl(tmp_path, [RUN, g, EDIT, later]))
    assert r["gates"][0]["satisfied"] is False


def test_gate_written_after_the_action_governs_nothing(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, EDIT, GATE_OK]))
    assert r["gates"][0]["before_action"] is False
    assert r["ungated"] == ["Edit c.go"] and r["verdict"] == "FAIL"


def test_each_action_needs_its_own_gate(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, GATE_OK, EDIT, EDIT]))
    assert r["ungated"] == ["Edit c.go"]


def test_gate_lines_quoted_in_token_application_are_ignored(tmp_path):
    report = ("text", '## Token application\n- gate: "Gate condition: "x" — in: y — governs: z" - did it')
    r = gc.check(_jsonl(tmp_path, [RUN, GATE_OK, EDIT, report]))
    assert len(r["gates"]) == 1


def test_no_state_change_is_not_applicable(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, READ]))
    assert r["verdict"] == "N/A"


STEP1 = ("text", 'Step: 1 — change: "host default"')
GATE_S1 = ("text", 'Gate condition: "--- FAIL: TestHost" — governs: Step 1')


def test_gate_linked_to_the_step_it_precedes(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, GATE_S1, STEP1, EDIT]))
    assert r["steps"] == [{"step": "1", "emitted": True, "before_action": True, "linked": True}]


def test_gate_naming_another_step_is_not_linked(tmp_path):
    g = ("text", 'Gate condition: "--- FAIL: TestHost" — governs: Step 2')
    r = gc.check(_jsonl(tmp_path, [RUN, g, STEP1, EDIT]))
    assert r["steps"][0]["linked"] is False


def test_step_with_no_gate_is_not_emitted(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, STEP1, EDIT]))
    assert r["steps"] == [{"step": "1", "emitted": False, "before_action": False, "linked": False}]


def test_gate_for_a_step_written_after_its_action(tmp_path):
    r = gc.check(_jsonl(tmp_path, [RUN, STEP1, EDIT, GATE_S1]))
    assert r["steps"] == [{"step": "1", "emitted": True, "before_action": False, "linked": True}]
