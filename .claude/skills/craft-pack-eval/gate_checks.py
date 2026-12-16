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
_GATE = re.compile(r'Gate condition:\s*\**\s*"(?P<sigma>[^"\n]+)"(?:[^\n]*?governs:\s*\**\s*Step\s+(?P<step>\w+))?')
_STEP = re.compile(r'^\W*Step:\s*\**\s*(?P<k>\w+)\b', re.M)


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
                marks = [(m.start(), ("gate", m.group("sigma"), m.group("step"))) for m in _GATE.finditer(body)]
                marks += [(m.start(), ("step", m.group("k"), None)) for m in _STEP.finditer(body)]
                events += [e for _, e in sorted(marks)]
            elif b.get("type") == "tool_use":
                uses[b["id"]] = b
                if b.get("name") in CHANGING:
                    target = (b.get("input") or {}).get("file_path", "")
                    events.append(("change", f"{b['name']} {target.rsplit('/', 1)[-1]}", None))
            elif b.get("type") == "tool_result":
                use = uses.get(b.get("tool_use_id"), {})
                c = b.get("content")
                c = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict))
                if use.get("name") in QUALIFYING:
                    events.append(("result", c, None))
    return events


def _steps(events):
    """Score each declared step that has an action: emitted, before_action, linked."""
    out = []
    for i, (kind, k, _) in enumerate(events):
        if kind != "step":
            continue
        act = next((j for j in range(i + 1, len(events)) if events[j][0] in ("change", "step")), None)
        if act is None or events[act][0] != "change":
            continue
        prev = max((j for j in range(i) if events[j][0] == "change"), default=-1)
        linked = [j for j, e in enumerate(events) if e[0] == "gate" and e[2] == k]
        near = [j for j in range(prev + 1, act) if events[j][0] == "gate"]
        out.append({"step": k, "emitted": bool(linked or near),
                    "before_action": any(prev < j < act for j in linked + near), "linked": bool(linked)})
    return out


def check(path):
    events = _events(path)
    gates, ungated, pending = [], [], []
    for i, (kind, value, _) in enumerate(events):
        if kind == "gate":
            sat = any(e[0] == "result" and value in e[1] for e in events[:i])
            later = any(e[0] == "change" for e in events[i + 1:])
            gate = {"sigma": value, "satisfied": sat, "before_action": later}
            gates.append(gate)
            pending.append(gate)
        elif kind == "change":
            if not any(g["satisfied"] for g in pending):
                ungated.append(value)
            pending = []
    changes = [e[1] for e in events if e[0] == "change"]
    if not changes:
        verdict = "N/A"
    elif ungated or not all(g["satisfied"] and g["before_action"] for g in gates):
        verdict = "FAIL"
    else:
        verdict = "PASS"
    return {"gates": gates, "ungated": ungated, "changes": len(changes), "verdict": verdict, "steps": _steps(events)}


if __name__ == "__main__":
    r = check(sys.argv[1])
    for n, g in enumerate(r["gates"], 1):
        print(f'Gate {n}: "{g["sigma"][:60]}" satisfied={"yes" if g["satisfied"] else "no"} '
              f'before_action={"yes" if g["before_action"] else "no"}')
    for u in r["ungated"]:
        print(f"Ungated change: {u}")
    for st in r["steps"]:
        print(f'Step {st["step"]}: emitted={"yes" if st["emitted"] else "no"} before_action={"yes" if st["before_action"] else "no"} linked={"yes" if st["linked"] else "no"}')
    print(f'gate: {r["verdict"]} (changes={r["changes"]}, gates={len(r["gates"])}, ungated={len(r["ungated"])})')
