"""Format check for an extraction file (structure and allowed values only; quotes are checked later by build.py).

Usage: python scripts/check_extraction_format.py extraction/pass_a_01.jsonl extraction/input/a_01.jsonl
"""
import json
import sys
from pathlib import Path

ENUMS = {
    "call_type": {"puppy_inquiry", "after_purchase", "logistics", "other"},
    "completeness": {"complete", "truncated"},
    "ns_status": {"agreed", "not_agreed", "undetermined"},
    "ns_kind": {"visit", "callback", "application", "hold", "none"},
    "approval": {"advisor_assured", "advisor_explained_provider_decides", "not_discussed", "undetermined"},
    "objection": {"price", "monthly_payment", "spouse_decision", "timing", "distance", "breed_fit", "breeder_info"},
    "state": {"observed", "not_observed", "not_applicable", "undetermined"},
}


def ev_ok(ev):
    return isinstance(ev, dict) and isinstance(ev.get("turn"), int) and ev.get("speaker") in ("Advisor", "Caller", "Unknown") and isinstance(ev.get("quote"), str)


def check(out_path, in_path):
    errs = []
    want = [json.loads(l)["call_id"] for l in Path(in_path).read_text().splitlines() if l.strip()]
    got = []
    for n, line in enumerate(Path(out_path).read_text().splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception as e:
            errs.append(f"line {n}: bad JSON {e}"); continue
        cid = r.get("call_id"); got.append(cid)
        e = lambda m: errs.append(f"{cid}: {m}")
        if r.get("call_type") not in ENUMS["call_type"]: e("call_type")
        if r.get("completeness") not in ENUMS["completeness"]: e("completeness")
        if not isinstance(r.get("financing_conversation"), bool): e("financing_conversation must be true/false")
        ns = r.get("next_step") or {}
        if ns.get("status") not in ENUMS["ns_status"]: e("next_step.status")
        if ns.get("kind") not in ENUMS["ns_kind"]: e("next_step.kind")
        if not isinstance(ns.get("borderline"), bool): e("next_step.borderline must be true/false")
        if not isinstance(r.get("advisor_offered_specific_time"), bool): e("advisor_offered_specific_time must be true/false")
        ap = r.get("approval_statement") or {}
        if ap.get("status") not in ENUMS["approval"]: e("approval_statement.status")
        for k in ("financing_evidence", "time_offer_evidence"):
            if not all(ev_ok(x) for x in r.get(k) or []): e(f"{k} items need turn (int), speaker, quote")
        for k in (ns, ap):
            if not all(ev_ok(x) for x in k.get("evidence") or []): e("evidence items need turn (int), speaker, quote")
        for o in r.get("objections") or []:
            if o.get("type") not in ENUMS["objection"] or not ev_ok(o.get("evidence")): e("objection item")
        pr = r.get("protocol") or {}
        for k in ("discovery_question", "visit_invited", "approval_explained"):
            if (pr.get(k) or {}).get("state") not in ENUMS["state"]: e(f"protocol.{k}.state")
    if sorted(got) != sorted(want):
        errs.append(f"call ids differ: missing {sorted(set(want) - set(got))}, extra {sorted(set(got) - set(want))}")
    return errs


if __name__ == "__main__":
    errs = check(sys.argv[1], sys.argv[2])
    print(f"{len(errs)} problems")
    for x in errs[:30]:
        print(" ", x)
    sys.exit(1 if errs else 0)
