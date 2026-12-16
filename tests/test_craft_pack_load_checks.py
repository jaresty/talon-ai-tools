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


SYS = "=== TASK ===\n...\n--- Page 1 of 3. Remaining (not loaded): a+b\nNext: bar build --page 2 --id x --after y\n"
P2 = "--- Page 2 of 3 begins ---\n...\n--- Page 2 of 3.\nNext: bar build --page 3 --id x --after z\n"
P3 = "--- Page 3 of 3 begins ---\n...\n--- Page 3 of 3.\nAll token definitions and composition rules are loaded.\n"


def test_embed_pages_loaded_whatever_the_command(tmp_path):
    p = _jsonl(tmp_path, [("bar build --page 2 --id x --after y 2>&1 | head -200", P2), ("bar build --page 3 --id x --after z", P3)])
    assert lc.check_embed(p, SYS) == []


def test_embed_cut_page_is_void(tmp_path):
    p = _jsonl(tmp_path, [("bar build --page 2 --id x --after y | head -2", P2[:40]), ("bar build --page 3 --id x --after z", P3)])
    assert lc.check_embed(p, SYS) == ["page 2 of 3 not loaded"]


def test_embed_missing_page_is_void(tmp_path):
    p = _jsonl(tmp_path, [("bar build --page 2 --id x --after y", P2)])
    assert lc.check_embed(p, SYS) == ["page 3 of 3 not loaded"]


def test_embed_single_page_needs_nothing(tmp_path):
    p = _jsonl(tmp_path, [("ls", "x")])
    assert lc.check_embed(p, "--- Page 1 of 1.\nAll token definitions and composition rules are loaded.\n") == []


def test_embed_prompt_without_paging_is_void(tmp_path):
    p = _jsonl(tmp_path, [("ls", "x")])
    assert lc.check_embed(p, "=== TASK ===\n") == ["system prompt is not an embedded build"]
