"""Build everything the page shows, from files in this repo.

1. Load transcripts and pass A extractions, check every quote (text, speaker, turn).
2. Load the DuckDB tables and run the SQL files in sql/duckdb.
3. Compare the blind extraction with the answer key, measure agreement with pass B.
4. Write results/*.json (and, with --site DIR, the page data).

Usage: python scripts/build.py [--site ../site/data]
"""
import argparse
import itertools
import json
import math
from collections import Counter
from pathlib import Path

import duckdb

from verify import check_evidence

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["call_type", "completeness", "financing_conversation", "next_step_status",
          "approval_status", "advisor_offered_specific_time"]


def jl(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]


def load_calls():
    calls = {}
    for f in sorted((ROOT / "calls").glob("*.jsonl")):
        for c in jl(f):
            calls[c["call_id"]] = c["turns"]
    return calls


def flatten(rec, turns):
    """Extraction record -> one row + its evidence, with quote checks applied."""
    evid = []

    def add(field, value, evs):
        ok_any = False
        for ev in evs or []:
            ok, why = check_evidence(turns, ev)
            evid.append(dict(call_id=rec["call_id"], field=field, value=str(value),
                             turn=ev.get("turn") if isinstance(ev, dict) else None,
                             speaker=ev.get("speaker") if isinstance(ev, dict) else None,
                             quote=ev.get("quote") if isinstance(ev, dict) else None,
                             found=ok, reason=why))
            ok_any = ok_any or ok
        return ok_any

    ns = rec.get("next_step") or {}
    ap = rec.get("approval_statement") or {}
    row = dict(call_id=rec["call_id"], extraction_version="x1",
               call_type=rec.get("call_type"), completeness=rec.get("completeness"),
               financing_conversation=bool(rec.get("financing_conversation")),
               next_step_status=ns.get("status"), next_step_kind=ns.get("kind"),
               next_step_borderline=bool(ns.get("borderline")),
               advisor_offered_specific_time=bool(rec.get("advisor_offered_specific_time")),
               approval_status=ap.get("status"), demoted=[])
    fin_ok = add("financing_conversation", row["financing_conversation"], rec.get("financing_evidence"))
    ns_ok = add("next_step", row["next_step_status"], ns.get("evidence"))
    add("advisor_offered_specific_time", row["advisor_offered_specific_time"], rec.get("time_offer_evidence"))
    ap_ok = add("approval_statement", row["approval_status"], ap.get("evidence"))
    for o in rec.get("objections") or []:
        add("objection", o.get("type"), [o.get("evidence")])
    for k, v in (rec.get("protocol") or {}).items():
        add("protocol." + k, v.get("state"), v.get("evidence"))
    # A label that claims something happened needs at least one quote found in the transcript.
    if row["financing_conversation"] and not fin_ok:
        row["financing_conversation"] = False
        row["demoted"].append("financing label had no quote found in the transcript")
    if row["next_step_status"] == "agreed" and not ns_ok:
        row["next_step_status"] = "undetermined"
        row["demoted"].append("agreed next step had no quote found in the transcript")
    if row["approval_status"] in ("advisor_assured", "advisor_explained_provider_decides") and not ap_ok:
        row["approval_status"] = "undetermined"
        row["demoted"].append("approval statement had no quote found in the transcript")
    return row, evid


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h)), round(100 * (c + h))]


def sql(name):
    return (ROOT / "sql" / "duckdb" / name).read_text()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site")
    args = ap.parse_args()

    calls = load_calls()
    key = {r["call_id"]: r for r in jl(ROOT / "key" / "answer_key.jsonl")}
    assert len(calls) == 300 and set(calls) == set(key), (len(calls), set(key) - set(calls))
    pass_a = {r["call_id"]: r for f in sorted((ROOT / "extraction").glob("pass_a_*.jsonl")) for r in jl(f)}
    assert set(pass_a) == set(calls), f"pass A covers {len(pass_a)} calls"

    rows, evid = [], []
    for cid in sorted(calls):
        r, e = flatten(pass_a[cid], calls[cid])
        rows.append(r)
        evid += e

    con = duckdb.connect(str(ROOT / "build_audit.duckdb") if False else ":memory:")
    con.execute("CREATE TABLE calls (call_id VARCHAR, store VARCHAR, advisor VARCHAR, call_date DATE, n_turns INT)")
    con.executemany("INSERT INTO calls VALUES (?,?,?,?,?)",
                    [(c, key[c]["store"], key[c]["advisor"], key[c]["call_date"], len(calls[c])) for c in sorted(calls)])
    con.execute("""CREATE TABLE extraction (call_id VARCHAR, extraction_version VARCHAR, call_type VARCHAR,
        completeness VARCHAR, financing_conversation BOOLEAN, next_step_status VARCHAR, next_step_kind VARCHAR,
        next_step_borderline BOOLEAN, advisor_offered_specific_time BOOLEAN, approval_status VARCHAR)""")
    cols = ["call_id", "extraction_version", "call_type", "completeness", "financing_conversation",
            "next_step_status", "next_step_kind", "next_step_borderline", "advisor_offered_specific_time", "approval_status"]
    con.executemany(f"INSERT INTO extraction VALUES ({','.join('?' * len(cols))})", [[r[c] for c in cols] for r in rows])
    con.execute("CREATE TABLE evidence (call_id VARCHAR, field VARCHAR, value VARCHAR, turn INT, speaker VARCHAR, quote VARCHAR, found BOOLEAN, reason VARCHAR)")
    con.executemany("INSERT INTO evidence VALUES (?,?,?,?,?,?,?,?)",
                    [[e["call_id"], e["field"], e["value"], e["turn"] if isinstance(e["turn"], int) else None,
                      e["speaker"], e["quote"], e["found"], e["reason"]] for e in evid])
    con.execute("CREATE TABLE excluded (call_id VARCHAR)")

    def q1():
        r = con.execute(sql("q1_financing_next_step.sql")).fetchone()
        return dict(zip(["eligible", "excluded", "incomplete", "undetermined", "denominator", "numerator"], r))

    base = q1()
    base["interval"] = wilson(base["numerator"], base["denominator"])
    pop = con.execute(sql("q1_population.sql")).fetchall()
    borderline = [c for c, cat, b in pop if b and cat in ("agreed", "not_agreed")]
    matrix = []
    for k in range(len(borderline) + 1):
        for sub in itertools.combinations(borderline, k):
            con.execute("DELETE FROM excluded")
            for c in sub:
                con.execute("INSERT INTO excluded VALUES (?)", [c])
            r = q1()
            r["interval"] = wilson(r["numerator"], r["denominator"])
            matrix.append({**r, "excluded_ids": list(sub)})
    con.execute("DELETE FROM excluded")

    q2 = [dict(status=s, calls=n, call_ids=ids) for s, n, ids in con.execute(sql("q2_approval_statements.sql")).fetchall()]
    q3 = con.execute(sql("q3_linked_sales.sql")).fetchone()[0]
    planted_x = [dict(offered=o, usable=u, agreed=a) for o, u, a in con.execute(sql("planted_pattern.sql")).fetchall()]

    # Same planted pattern, computed from the answer key.
    kp = {True: [0, 0], False: [0, 0]}
    for r in key.values():
        if r["financing_conversation"] and r["completeness"] == "complete" and r["next_step"] in ("agreed", "not_agreed"):
            kp[r["specific_time_offered"]][0] += 1
            kp[r["specific_time_offered"]][1] += r["next_step"] == "agreed"
    planted_key = [dict(offered=o, usable=kp[o][0], agreed=kp[o][1]) for o in (True, False)]

    # Blind extraction vs answer key.
    keymap = dict(next_step_status="next_step", approval_status="approval_statement",
                  advisor_offered_specific_time="specific_time_offered")
    vs_key = {}
    for f in FIELDS:
        kf = keymap.get(f, f)
        miss = [r["call_id"] for r in rows if r[f] != key[r["call_id"]][kf]]
        vs_key[f] = dict(matched=300 - len(miss), total=300, mismatched=miss)
    for f in FIELDS:
        kf = keymap.get(f, f)
        vs_key[f]["details"] = [dict(call_id=c, key=key[c][kf], extraction=next(r[f] for r in rows if r["call_id"] == c))
                                for c in vs_key[f]["mismatched"]]
    held = {}
    for r in rows:
        k = key[r["call_id"]]
        if k.get("hard_case"):
            checked = ("financing_conversation", "next_step_status", "approval_status", "completeness")
            missed = [f for f in checked if r[f] != k[keymap.get(f, f)]]
            held[k["hard_case"]] = dict(call_id=r["call_id"], held_out=k["held_out"], matched=not missed,
                                        checked_fields=list(checked), missed_fields=missed,
                                        key={f: k[keymap.get(f, f)] for f in missed},
                                        extraction={f: r[f] for f in missed}, note=k.get("note"))

    # Loose-wording lines picked for the page: every one must pass the same quote check.
    picked = json.loads((ROOT / "review" / "loose_wording_lines.json").read_text())
    hesitation = {}
    for cid in borderline:
        ev = picked.get(cid)
        assert ev, f"no loose-wording line picked for {cid}"
        ok, why = check_evidence(calls[cid], ev)
        assert ok, (cid, why)
        hesitation[cid] = [ev["turn"], ev["speaker"], ev["quote"]]

    # Quote checks.
    qc = Counter(e["reason"] for e in evid)
    rejected = [e for e in evid if not e["found"]]

    # Pass B agreement on the sample.
    agreement = None
    pb_files = sorted((ROOT / "extraction").glob("pass_b_*.jsonl"))
    if pb_files:
        pass_b = {r["call_id"]: r for f in pb_files for r in jl(f)}
        rows_b = {}
        for cid, rec in pass_b.items():
            rows_b[cid], _ = flatten(rec, calls[cid])
        ids = sorted(rows_b)
        amap = {r["call_id"]: r for r in rows}
        agreement = {"calls": len(ids), "fields": {}}
        for f in ("financing_conversation", "next_step_status", "approval_status", "completeness"):
            a = [str(amap[c][f]) for c in ids]
            b = [str(rows_b[c][f]) for c in ids]
            agreement["fields"][f] = dict(agree=sum(x == y for x, y in zip(a, b)), total=len(ids),
                                          kappa=round(kappa(a, b), 2),
                                          disagreements=[c for c, x, y in zip(ids, a, b) if x != y])

    results = dict(
        q1=dict(result=base, population=[dict(call_id=c, category=cat, borderline=b) for c, cat, b in pop],
                borderline=borderline, hesitation=hesitation, exclusion_matrix=matrix,
                sql_duckdb=sql("q1_financing_next_step.sql"),
                sql_bigquery=(ROOT / "sql" / "bigquery" / "q1_financing_next_step.sql").read_text()),
        q2=dict(groups=q2, sql_duckdb=sql("q2_approval_statements.sql")),
        q3=dict(sales_tables=q3, sql_duckdb=sql("q3_linked_sales.sql"),
                sql_join=(ROOT / "sql" / "bigquery" / "sales_join_sketch.sql").read_text()),
        checks=dict(quotes=dict(total=len(evid), found=qc["found"], rejected=len(rejected),
                                reasons={k: v for k, v in qc.items() if k != "found"},
                                rejected_items=rejected),
                    demoted=[dict(call_id=r["call_id"], why=r["demoted"]) for r in rows if r["demoted"]],
                    vs_key=vs_key, hard_cases=held, agreement=agreement,
                    quote_test=json.loads((ROOT / "results" / "quote_test.json").read_text()) if (ROOT / "results" / "quote_test.json").exists() else None,
                    planted=dict(key=planted_key, extraction=planted_x,
                                 sql_duckdb=sql("planted_pattern.sql"))),
    )
    (ROOT / "results" / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print("q1", base)
    print("q2", [(g["status"], g["calls"]) for g in q2], "q3", q3)
    print("quotes", dict(qc))
    print("vs key", {f: v["matched"] for f, v in vs_key.items()})
    print("planted key", planted_key, "extraction", planted_x)
    print("hard", {h: v["matched"] for h, v in sorted(held.items())})
    if agreement:
        print("agreement", {f: (v["agree"], v["total"], v["kappa"]) for f, v in agreement["fields"].items()})

    if args.site:
        out = Path(args.site)
        out.mkdir(parents=True, exist_ok=True)
        by_id = {r["call_id"]: r for r in rows}
        ev_by = {}
        for e in evid:
            ev_by.setdefault(e["call_id"], []).append(
                [e["field"], e["value"], e["turn"], e["speaker"], e["quote"], e["found"], e["reason"]])
        site_calls = {}
        for cid in sorted(calls):
            r = by_id[cid]
            site_calls[cid] = dict(
                store=key[cid]["store"], advisor=key[cid]["advisor"], date=key[cid]["call_date"],
                turns=[[t["speaker"][0], t["text"]] for t in calls[cid]],
                x={k: r[k] for k in ("call_type", "completeness", "financing_conversation", "next_step_status",
                                     "next_step_kind", "next_step_borderline", "advisor_offered_specific_time",
                                     "approval_status")},
                protocol={k: v.get("state") for k, v in (pass_a[cid].get("protocol") or {}).items()},
                objections=sorted({o.get("type") for o in pass_a[cid].get("objections") or []}),
                ev=ev_by.get(cid, []), demoted=r["demoted"])
        (out / "calls.json").write_text(json.dumps(site_calls, ensure_ascii=False, separators=(",", ":")))
        slim = json.loads(json.dumps(results))
        (out / "results.json").write_text(json.dumps(slim, ensure_ascii=False, separators=(",", ":")))
        print("site data written to", out)


if __name__ == "__main__":
    main()
