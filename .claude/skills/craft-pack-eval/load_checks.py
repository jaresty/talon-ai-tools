"""A craft-pack run is void unless every required definition arrived whole.

A definition counts as loaded only when an unfiltered `bar help` result contains its
closing line. For an embedded build (<run dir>.system-prompt.txt, kept outside the agent's working directory), page 1 is the
system prompt and each later page counts when one tool result carries its begin line, its
footer, and the line after the footer, whatever command produced it.
Usage: python3 load_checks.py <transcript.jsonl>   (prints VOID lines, or "loaded")
"""

import json
import pathlib
import re
import sys

TOKENS = ["witness", "full", "ground", "gate", "falsify", "atomic"]
COMPOSITIONS = ["ground+falsify", "falsify+atomic", "gate+atomic"]
_FILTER = re.compile(r"\|\s*(head|tail|grep|sed|awk|cut)\b")


_PAGES = re.compile(r"^--- Page 1 of (\d+)\.", re.M)
_TAIL = r"(Next: bar build --page \d+ .*|All token definitions and composition rules are loaded\.)$"


def _results(path):
    uses, results = {}, []
    for line in open(path):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        for b in (row.get("message") or {}).get("content", []) or []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use":
                uses[b["id"]] = (b.get("input") or {}).get("command", "")
            elif b.get("type") == "tool_result":
                c = b.get("content")
                c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [])
                results.append((uses.get(b["tool_use_id"], ""), c))
    return results


def check_embed(path, system_prompt):
    m = _PAGES.search(system_prompt)
    if not m:
        return ["system prompt is not an embedded build"]
    total, texts = int(m.group(1)), [c for _, c in _results(path)]
    errors = []
    for n in range(2, total + 1):
        whole = re.compile(rf"^--- Page {n} of {total} begins ---$.*^--- Page {n} of {total}\.\n{_TAIL}", re.M | re.S)
        if not any(whole.search(t) for t in texts):
            errors.append(f"page {n} of {total} not loaded")
    return errors


def check(path, tokens=TOKENS, compositions=COMPOSITIONS):
    results = _results(path)
    errors = [f"filtered bar help call: {cmd[:80]}" for cmd, _ in results if "bar help" in cmd and _FILTER.search(cmd)]
    whole = "\n".join(c for cmd, c in results if "bar help" in cmd and not _FILTER.search(cmd))
    errors += [f"token {t} not loaded" for t in tokens if f"— end token: {t} —" not in whole]
    errors += [f"composition {c} not loaded" for c in compositions if f"— end composition: {c} —" not in whole]
    return errors


if __name__ == "__main__":
    run_dir = pathlib.Path(sys.argv[1]).resolve().parent
    prompt = run_dir.with_name(run_dir.name + ".system-prompt.txt")
    errs = check_embed(sys.argv[1], prompt.read_text()) if prompt.exists() else check(sys.argv[1])
    print("\n".join(f"VOID: {e}" for e in errs) or "loaded")
