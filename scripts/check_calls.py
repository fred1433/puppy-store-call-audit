"""Check a transcript file: format, speakers, turn numbering, banned content.

Usage: python scripts/check_calls.py calls/batch_1.jsonl [specs/batch_1.md]
"""
import json
import re
import sys
from pathlib import Path

BANNED = ["\u2014", r"puppy mill", r"\$\s?\d", r"\bsick\b", r"\billness\b", r"\bparvo\b",
          r"\bdiarrh", r"\bvomit", r"\bkennel cough\b"]


# Optional extra words (brand names and the like), one per line, kept out of the repo.
_extra = Path(__file__).resolve().parent.parent / ".banned_words"
if _extra.exists():
    BANNED += [r"\b" + re.escape(w.strip()) + r"\b" for w in _extra.read_text().splitlines() if w.strip()]


def check(path, spec=None):
    errors = []
    ids = []
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            c = json.loads(line)
        except Exception as e:
            errors.append(f"line {n}: bad JSON ({e})"); continue
        cid = c.get("call_id")
        ids.append(cid)
        if set(c) != {"call_id", "turns"}:
            errors.append(f"{cid}: keys must be call_id and turns only")
        turns = c.get("turns") or []
        if not 6 <= len(turns) <= 24:
            errors.append(f"{cid}: {len(turns)} turns (want 6 to 24)")
        for i, t in enumerate(turns, 1):
            if t.get("turn") != i:
                errors.append(f"{cid}: turn numbering broken at {i}")
            if t.get("speaker") not in ("Advisor", "Caller", "Unknown"):
                errors.append(f"{cid}: bad speaker {t.get('speaker')}")
            for b in BANNED:
                if re.search(b, t.get("text", ""), re.I):
                    errors.append(f"{cid} turn {i}: banned pattern {b}")
            if re.search(r"\bStore [ABCD]\b", t.get("text", "")):
                errors.append(f"{cid} turn {i}: store code in text")
    if spec:
        want = re.findall(r"^## (C-\d{3})", Path(spec).read_text(), re.M)
        if sorted(want) != sorted(ids):
            errors.append(f"ids differ from spec: missing {sorted(set(want) - set(ids))}, extra {sorted(set(ids) - set(want))}")
    return ids, errors


if __name__ == "__main__":
    ids, errors = check(*sys.argv[1:3])
    print(f"{len(ids)} calls, {len(errors)} problems")
    for e in errors[:40]:
        print(" ", e)
    sys.exit(1 if errors else 0)
