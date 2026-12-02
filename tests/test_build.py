"""Rebuild from the files in the repo and check the invariants the page relies on.

Run: python tests/test_build.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
R = json.loads((ROOT / "results" / "results.json").read_text())

q1 = R["q1"]
cats = [p["category"] for p in q1["population"]]
r = q1["result"]
assert r["eligible"] == len(cats)
assert r["denominator"] == cats.count("agreed") + cats.count("not_agreed")
assert r["numerator"] == cats.count("agreed")
assert r["incomplete"] == cats.count("incomplete") and r["undetermined"] == cats.count("undetermined")
assert len(q1["exclusion_matrix"]) == 2 ** len(q1["borderline"])
for row in q1["exclusion_matrix"]:
    ex = set(row["excluded_ids"])
    kept = [p for p in q1["population"] if p["call_id"] not in ex]
    assert row["numerator"] == sum(p["category"] == "agreed" for p in kept)
    assert row["denominator"] == sum(p["category"] in ("agreed", "not_agreed") for p in kept)
    assert row["excluded"] == len(ex)
q = R["checks"]["quotes"]
assert q["found"] + q["rejected"] == q["total"]
assert R["q3"]["sales_tables"] == 0
# Every loose-wording call has its hesitating line, and each passed the quote check in build.py.
assert sorted(q1["hesitation"]) == sorted(q1["borderline"])
# Disagreements with the key are reported with both values.
for f, v in R["checks"]["vs_key"].items():
    assert [d["call_id"] for d in v["details"]] == v["mismatched"], f
for h in R["checks"]["hard_cases"].values():
    assert h["matched"] == (not h["missed_fields"])

# Repo hygiene: no em dash anywhere in the text files.
bad = [str(p) for p in ROOT.rglob("*") if p.is_file() and ".venv" not in p.parts and p.suffix in (".py", ".md", ".sql", ".jsonl", ".json", ".txt")
       and chr(0x2014) in p.read_text(errors="ignore")]
assert not bad, bad
print(f"build ok: {r['numerator']} of {r['denominator']}, {len(q1['exclusion_matrix'])} exclusion combinations consistent, {q['found']} of {q['total']} quotes found")
