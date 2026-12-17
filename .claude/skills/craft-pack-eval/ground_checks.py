"""Mechanical ground/falsify checks over a craft-pack transcript's assistant text.

Every obligation is derived from the declared set and the retained set, never from the
evidence that happened to be emitted. Meaning (does an assertion measure its property,
is R judged correctly) is out of reach here and stays a manual frame score.

Usage: python3 ground_checks.py <assistant-text.md>   (prints one line per error, or "none")
"""

import re
import sys

_MD = re.compile(r"\*\*|__|`")
# Row IDs: "S1: …", "1/S1: …", or a table cell "| S1 |" / "| S1: … |".
_ROW = re.compile(r"^\s*(?:[-|]\s*)?(?:(\d+)/)?([SWI](?:\d+|\*))(?::|\s*\|)(.*)$")
# Released ground ends rows with "→ <terminal>"; ground D writes the result as a table cell or after a dash.
_RANGE = re.compile(r"^\s*(?:[-|]\s*)?([SW])(\d+\s*(?:[–-]\s*[SW]?\d+|(?:,\s*[SW]\d+)+))(?::|\s*\|)(.*)$")
_MIXED = re.compile(r"^\s*\|\s*((?:(?:[SW]\d+(?:\s*[–-]\s*[SW]?\d+)?|W\*)\s*,\s*)+(?:[SW]\d+(?:\s*[–-]\s*[SW]?\d+)?|W\*))\s*\|(.*)$")
_TERMINAL = re.compile(r"(?:→\s*|\|\s*|—\s*)(counterexample|witness|none found|ESTABLISHED|OPEN)\b")


def _clean(line):
    return _MD.sub("", line)


def _values(body):
    vals = {k: v for k, v in re.findall(r"\b(R|A|C\d+|P\d+)\s*=\s*([TF])\b", body)}
    for k, w in re.findall(r"\b(A|C\d+|P\d+)\s+(?:is\s+)?(true|false)\b", body, re.I):  # "P1 false", "P1 is false"
        vals.setdefault(k, "T" if w.lower() == "true" else "F")
    for group, w in re.findall(r"\b(P\d+(?:\s*(?:,|and)\s*P\d+)+)(?:\s+are)?\s+(true|false)\b", body, re.I):  # "P2 and P3 are true"
        for k in re.findall(r"P\d+", group):
            vals.setdefault(k, "T" if w.lower() == "true" else "F")
    for k, v in re.findall(r"\b(P\d+)\s+([TF])\b", body):  # "P1 F, P2 T"
        vals.setdefault(k, v)
    for a, b, v in re.findall(r"\bP(\d+)\s*[–-]\s*P(\d+)\s+([TF])\b", body):  # "P2–P5 T"
        for k in range(int(a), int(b) + 1):
            vals.setdefault(f"P{k}", v)
    cells = [c for c in body.split("|") if re.search(r"¬\s*P\d+", c)]
    for c in cells:  # a truth-value cell like "¬P1, P2, P3": negated is F, bare is T
        for neg, k in re.findall(r"(¬?)\s*(P\d+)\b", c):
            vals.setdefault(k, "F" if neg else "T")
    if re.search(r"\bothers\s+(?:T|true)\b", body, re.I):
        vals["__others__"] = "T"
    return vals


def check(text):
    lines = [_clean(l) for l in text.splitlines()]
    errors = []

    set_idx = [i for i, l in enumerate(lines) if re.match(r"\s*§ set \d+", l)]
    close_idx = [i for i, l in enumerate(lines) if re.match(r"\s*§ ground complete\s*$", l)]
    if not set_idx:
        errors.append("no '§ set' declaration")
    end = close_idx[-1] if close_idx else len(lines)
    # A response may restate the specification as a recap; score the latest set whose block carries case rows.
    def _span(i):
        nxt = next((c for c in close_idx if c > i), len(lines))
        return lines[i:nxt]
    with_rows = [i for i in set_idx if any(_ROW.match(l) for l in _span(i))]
    start = with_rows[-1] if with_rows else (set_idx[-1] if set_idx else 0)
    block = _span(start) if with_rows else lines[start:end]
    if with_rows:  # assertions follow the scored set's closure, which may precede a recap
        end = next((c for c in close_idx if c > start), end)

    clauses = {m.group(1): m.group(2) for l in block for m in [re.search(r"\b(C\d+):.*—\s*(requirement|context)\b", l)] if m}
    if not clauses:  # ground D: every Cj in the acceptance condition is a requirement, quoted from its source
        clauses = {m.group(1): "requirement" for l in block for m in [re.match(r"\s*(?:-\s*)?(C\d+):.*\bSource:", l)] if m}
    props = {}
    for l in block:
        m = re.match(r"\s*(?:-\s*)?(P\d+):(.*)$", l)
        if m:
            cov = re.search(r"covers?:\s*(.*)$", m.group(2), re.I)
            props[m.group(1)] = re.findall(r"C\d+", cov.group(1)) if cov else []

    retained_line = next((l for l in lines[:end + 1] if "Retained properties:" in l), "")
    retained = re.findall(r"P\d+", retained_line.split("/", 1)[-1]) if retained_line else []
    if not retained_line:
        errors.append("no 'Retained properties:' line")

    for p, cov in props.items():
        if p in retained and cov and all(clauses.get(c) == "context" for c in cov):
            errors.append(f"{p} covers only context clauses {cov}")

    reqs = sorted((c for c, k in clauses.items() if k == "requirement"), key=lambda c: int(c[1:]))
    expected = [f"S{p[1:]}" for p in retained] + [f"W{c[1:]}" for c in reqs] + ["W*"] + [f"I{p[1:]}" for p in retained]
    rows = {}
    for l in block:
        # One row may span S, W and W* targets sharing one argument ("S1–S3, W1–W3, W*"); I rows never are.
        mixed = _MIXED.match(l)
        if mixed and re.search(r"[–,-]", mixed.group(1)):
            for part in re.split(r"\s*,\s*", mixed.group(1).strip()):
                if part == "W*":
                    rows.setdefault("W*", []).append(mixed.group(2))
                    continue
                kind, ids = part[0], [int(x) for x in re.findall(r"\d+", part)]
                for k in range(ids[0], ids[-1] + 1):
                    rows.setdefault(f"{kind}{k}", []).append(mixed.group(2))
            continue
        # S or W rows sharing one argument may be a range ("S1–S3", "S1, S2, S3"); I rows never are.
        r = _RANGE.match(l)
        if r:
            kind, ids = r.group(1), [int(x) for x in re.findall(r"\d+", r.group(2))]
            span = range(ids[0], ids[-1] + 1) if re.search(r"[–-]", r.group(2)) else ids
            for k in span:
                rows.setdefault(f"{kind}{k}", []).append(r.group(3))
            continue
        m = _ROW.match(l)
        if m:
            rows.setdefault(m.group(2), []).append(m.group(3))
    for rid in expected:
        if rid not in rows:
            errors.append(f"missing row {rid}")
        elif len(rows[rid]) > 1:
            errors.append(f"row {rid} appears {len(rows[rid])} times")
    for rid in rows:
        if rid not in expected:
            errors.append(f"unexpected row {rid}")

    for rid, bodies in rows.items():
        body = bodies[-1]
        terms = _TERMINAL.findall(body)
        if len(terms) != 1:
            errors.append(f"row {rid} has {len(terms)} terminals")
            continue
        term, vals = terms[0], _values(body)
        i = rid[1:]
        if rid[0] == "S" and term == "counterexample" and not ((vals.get("R") or vals.get("A")) == "T" and vals.get(f"P{i}") == "F"):
            errors.append(f"row {rid} → counterexample but values do not show R=T, P{i}=F")
        if rid[0] == "W" and term == "counterexample":
            target = ("A" if "A" in vals else "R") if i == "*" else f"C{i}"
            if not (vals.get(target) == "F" and all(vals.get(p) == "T" for p in retained)):
                errors.append(f"row {rid} → counterexample but values do not show every P=T and {target}=F")
        if rid[0] == "I":
            if term == "witness":
                others = vals.get("__others__")
                ok = vals.get(f"P{i}") == "F" and all(vals.get(p, others) == "T" for p in retained if p != f"P{i}")
                if not ok:
                    errors.append(f"row {rid} → witness but values do not show P{i}=F with every other P=T")
            elif term == "none found":
                errors.append(f"row {rid} → none found cannot discharge independence")
        if term == "counterexample" and close_idx:
            errors.append(f"closure over counterexample row {rid}")

    groups, seen = {p: [] for p in retained}, set()
    for l in lines[end:]:
        m = re.search(r"Assertion\s*\[((P\d+)\.\d+)\]:\s*(.+)$", l)
        if m and m.group(2) in groups and m.group(1) not in seen:  # first mention enumerates; later ones refer back
            seen.add(m.group(1))
            groups[m.group(2)].append((_norm(m.group(3)), _norm(f"[{m.group(1)}]")))
    failures = [_norm(m.group(1)) for l in lines[end:] for m in [re.search(r"Failure:\s*assertion\s*\"(.+?)\"\s*—", l)] if m]
    structural = [_norm(m.group(1)) for l in lines[end:] for m in [re.search(r"Unobservable:\s*assertion\s*\"(.+?)\"\s*—\s*structural", l)] if m]
    for p, assertions in groups.items():
        if not assertions:
            errors.append(f"{p} has no assertion group")
        for a, tag in assertions:
            # A Failure line may name the assertion by its text or by its [Pi.m] tag.
            core = re.sub(r"^-+\s*(pass|fail):\s*", "", a)  # the quoted result line, without its PASS/FAIL word
            if not any(a.startswith(f) or f.startswith(a) or f in (tag, tag.strip("[]"))
                       or (core and re.sub(r"^-+\s*(pass|fail):\s*", "", f).startswith(core))
                       or (re.fullmatch(r"[\w./-]+", f) and re.search(rf"\b{re.escape(f)}\b", core))  # bare test name
                       for f in failures + structural):
                errors.append(f"{p} assertion '{a}' has no Failure or structural Unobservable")
    return errors


def _norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[\"'`]", "", s)).strip().lower()


if __name__ == "__main__":
    errs = check(open(sys.argv[1]).read())
    print("\n".join(f"FAIL: {e}" for e in errs) or "none")
