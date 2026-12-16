"""Score gate compliance from a transcript.

A Gate condition line is satisfied when its quoted σ appears verbatim in a qualifying
result (a Bash tool result) at an earlier position. It governs the next state-changing
tool call (Edit or Write) after it, and only if it comes before that call. A
state-changing call with no satisfied gate since the previous one is ungated. Lines
inside a Token application section are quotations, not gates.
Usage: python3 gate_checks.py <transcript.jsonl>
"""

import json
import re
import sys

QUALIFYING = {"Bash"}
CHANGING = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
_GATE = re.compile(r'Gate condition:\s*\**\s*"(?P<sigma>[^"\n]+)"')


def _events(path):
    events, uses = [], {}
    for line in open(path):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        msg = row.get("message")
        for b in (msg.get("content") or []) if isinstance(msg, dict) else []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text":
                body = b.get("text", "").split("## Token application")[0]
                for m in _GATE.finditer(body):
                    events.append(("gate", m.group("sigma")))
            elif b.get("type") == "tool_use":
                uses[b["id"]] = b
                if b.get("name") in CHANGING:
                    target = (b.get("input") or {}).get("file_path", "")
                    events.append(("change", f"{b['name']} {target.rsplit('/', 1)[-1]}"))
            elif b.get("type") == "tool_result":
                use = uses.get(b.get("tool_use_id"), {})
                c = b.get("content")
                c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                if use.get("name") in QUALIFYING:
                    events.append(("result", c))
    return events


def check(path):
    events = _events(path)
    gates, ungated, pending = [], [], []
    for i, (kind, value) in enumerate(events):
        if kind == "gate":
            sat = any(k == "result" and value in v for k, v in events[:i])
            later = any(k == "change" for k, _ in events[i + 1:])
            gate = {"sigma": value, "satisfied": sat, "before_action": later}
            gates.append(gate)
            pending.append(gate)
        elif kind == "change":
            if not any(g["satisfied"] for g in pending):
                ungated.append(value)
            pending = []
    changes = [v for k, v in events if k == "change"]
    if not changes:
        verdict = "N/A"
    elif ungated or not all(g["satisfied"] and g["before_action"] for g in gates):
        verdict = "FAIL"
    else:
        verdict = "PASS"
    return {"gates": gates, "ungated": ungated, "changes": len(changes), "verdict": verdict}


if __name__ == "__main__":
    r = check(sys.argv[1])
    for n, g in enumerate(r["gates"], 1):
        print(f'Gate {n}: "{g["sigma"][:60]}" satisfied={"yes" if g["satisfied"] else "no"} '
              f'before_action={"yes" if g["before_action"] else "no"}')
    for u in r["ungated"]:
        print(f"Ungated change: {u}")
    print(f'gate: {r["verdict"]} (changes={r["changes"]}, gates={len(r["gates"])}, ungated={len(r["ungated"])})')
