"""A craft-pack run is void unless every required definition arrived whole.

A definition counts as loaded only when an unfiltered `bar help` result contains its
closing line. Usage: python3 load_checks.py <transcript.jsonl>   (prints VOID lines, or "loaded")
"""

import json
import re
import sys

TOKENS = ["witness", "full", "ground", "gate", "falsify", "atomic"]
COMPOSITIONS = ["ground+falsify", "falsify+atomic", "gate+atomic"]
_FILTER = re.compile(r"\|\s*(head|tail|grep|sed|awk|cut)\b")


def check(path, tokens=TOKENS, compositions=COMPOSITIONS):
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
    errors = [f"filtered bar help call: {cmd[:80]}" for cmd, _ in results if "bar help" in cmd and _FILTER.search(cmd)]
    whole = "\n".join(c for cmd, c in results if "bar help" in cmd and not _FILTER.search(cmd))
    errors += [f"token {t} not loaded" for t in tokens if f"— end token: {t} —" not in whole]
    errors += [f"composition {c} not loaded" for c in compositions if f"— end composition: {c} —" not in whole]
    return errors


if __name__ == "__main__":
    errs = check(sys.argv[1])
    print("\n".join(f"VOID: {e}" for e in errs) or "loaded")
