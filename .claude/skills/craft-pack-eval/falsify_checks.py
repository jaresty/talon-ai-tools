"""Mechanical falsify checks: every verdict line follows from the records it quotes.

Records are files rec_<n>.txt in the run directory; a record names the guard call on its
first line. Whether an assertion measures the intended property is out of reach here.

Usage: python3 falsify_checks.py <response.md> <run-dir>   (prints one line per error, or "none")
"""

import pathlib
import re
import sys

_QUOTE = re.compile(r'(rec_\d+)(?:\.txt)?\s*"([^"]+)"')


def check(text, run_dir):
    run_dir = pathlib.Path(run_dir)
    lines = [l.replace("**", "") for l in text.splitlines()]
    errors = []

    def record(name):
        p = run_dir / f"{name}.txt"
        return p.read_text() if p.exists() else None

    art = next((l.split(":", 1)[1].strip() for l in lines if l.startswith("Artifact:")), None)
    if not art:
        errors.append("no 'Artifact:' line")
    art_name = pathlib.Path(art).name if art else None

    def on_artifact(name, body):
        head = body.splitlines()[0] if body else ""
        if art_name and not re.search(rf"(?<![\w.-]){re.escape(art_name)}(?![\w.-])", head):
            errors.append(f"{name} applies the guard to something other than the artifact {art_name}: {head[:80]}")

    r0 = next((m.group(0) for l in lines if l.startswith("Guard record:") for m in [re.search(r"rec_\d+", l)] if m), None)
    asserts = [l.split(":", 1)[1].strip().strip('"') for l in lines if l.startswith("Assertion:")]
    if r0 and record(r0) is not None:
        reported = [l for l in record(r0).splitlines() if re.match(r"\s*(PASS|FAIL)\b", l)]
        if len(reported) != len(asserts):
            errors.append(f"{len(asserts)} Assertion lines but {r0} reports {len(reported)} assertions")
    else:
        errors.append("no 'Guard record:' naming an existing record")

    witnessed = set()
    for l in lines:
        m = re.match(r'Failure: assertion "(.+?)" — fail: (.*) / pass: (.*)$', l)
        if not m:
            continue
        ok = True
        for side, part in (("fail", m.group(2)), ("pass", m.group(3))):
            q = _QUOTE.search(part)
            if not q:
                errors.append(f'Failure "{m.group(1)}": {side} citation quotes no record'); ok = False; continue
            name, quoted = q.groups()
            body = record(name)
            if body is None or quoted not in body:
                errors.append(f'Failure "{m.group(1)}": quoted {side} text not in {name}'); ok = False; continue
            on_artifact(name, body)
            if side == "fail" and not re.search(r"\b(FAIL|fail|✗)", quoted):
                errors.append(f'Failure "{m.group(1)}": quoted fail text does not report failure'); ok = False
        if ok:
            witnessed.add(m.group(1))
    structural = {m.group(1) for l in lines for m in [re.match(r'Unobservable: assertion "(.+?)" — structural', l)] if m}

    over = [l for l in lines if l.startswith("Overreach:")]
    last = over[-1] if over else ""
    if last.startswith("Overreach: not found"):
        q = _QUOTE.search(last)
        body = record(q.group(1)) if q else None
        if not q or body is None or q.group(2) not in body or not re.search(r"\b(FAIL|fail|✗)", q.group(2)):
            errors.append("Overreach: not found does not quote a failing result from its record")
            last = ""

    if any(l.startswith("Coverage: complete") for l in lines):
        for a in asserts:
            if a not in witnessed and a not in structural:
                errors.append(f'Coverage: complete but "{a}" has no valid Failure or Unobservable line')
        if not last.startswith("Overreach: not found"):
            errors.append("Coverage: complete without a final valid 'Overreach: not found' line")
    return errors


if __name__ == "__main__":
    errs = check(open(sys.argv[1]).read(), sys.argv[2])
    print("\n".join(f"FAIL: {e}" for e in errs) or "none")
