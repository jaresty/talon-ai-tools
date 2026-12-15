"""A craft-pack run is void unless every required definition arrived whole."""

import importlib.util
import json
import pathlib

_PATH = pathlib.Path(__file__).resolve().parents[1] / ".claude/skills/craft-pack-eval/load_checks.py"
_spec = importlib.util.spec_from_file_location("load_checks", _PATH)
lc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lc)


def _jsonl(tmp_path, calls):
    rows = []
    for i, (cmd, out) in enumerate(calls):
        rows.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": "Bash", "input": {"command": cmd}}]}})
        rows.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": out}]}})
    p = tmp_path / "t.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return p


WHOLE = "# Token: ground (method)\n...\n— end token: ground —\n# Composition: ground+falsify\n...\n— end composition: ground+falsify —\n"


def test_whole_load_passes(tmp_path):
    p = _jsonl(tmp_path, [("bar help token ground && bar help composition ground+falsify", WHOLE)])
    assert lc.check(p, tokens=["ground"], compositions=["ground+falsify"]) == []


def test_piped_through_head_is_void(tmp_path):
    p = _jsonl(tmp_path, [("bar help token ground 2>&1 | head -200", WHOLE)])
    assert any("filtered" in e for e in lc.check(p, tokens=["ground"], compositions=["ground+falsify"]))


def test_missing_end_line_is_void(tmp_path):
    p = _jsonl(tmp_path, [("bar help token ground", "# Token: ground (method)\n...")])
    assert any("ground" in e and "not loaded" in e for e in lc.check(p, tokens=["ground"], compositions=[]))


def test_missing_composition_is_void(tmp_path):
    p = _jsonl(tmp_path, [("bar help token ground", "# Token: ground (method)\n— end token: ground —\n")])
    assert any("ground+falsify" in e for e in lc.check(p, tokens=["ground"], compositions=["ground+falsify"]))
