"""Write the answer key BEFORE any call is written.

Every synthetic call gets its intended labels here. Writers receive a spec
derived from this key; extractors never see it. The key is what the blind
extraction is later compared against.

Usage: python scripts/make_key.py
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rng = random.Random(20261202)

STORES = ["Store A", "Store B", "Store C", "Store D"]
ADVISORS = {
    "Store A": ["Dana", "Elliot"],
    "Store B": ["Priya", "Owen"],
    "Store C": ["Grace", "Hector"],
    "Store D": ["Nadia", "Theo"],
}
CALLERS = ["Marisol", "Derek", "Keisha", "Tom", "Lucia", "Brandon", "Monique", "Ray",
           "Heather", "Victor", "Gwen", "Andre", "Paula", "Luis", "Renee", "Curtis",
           "Wendy", "Omar", "Tasha", "Glenn", "Rosa", "Kyle", "Denise", "Marcus",
           "Joy", "Felix", "Carmen", "Neil", "Erin", "Darnell", "Ivy", "Sergio"]
BREEDS = ["Cavapoo", "Goldendoodle", "French Bulldog", "Maltipoo", "Pomeranian",
          "Golden Retriever", "Shih Tzu", "Yorkshire Terrier", "Cavalier King Charles",
          "Bernedoodle", "Mini Aussie", "Labrador Retriever", "Havanese", "Corgi"]
OBJECTIONS = ["price", "monthly_payment", "spouse_decision", "timing", "distance",
              "breed_fit", "breeder_info"]

# Twelve hard cases, written by hand before the bulk calls (calls/hard_cases.jsonl).
# Eight were used while writing the extraction guide; four are held out.
HARD = {
    "C-019": "H01", "C-047": "H02", "C-063": "H03", "C-088": "H04", "C-112": "H05",
    "C-137": "H06", "C-158": "H07", "C-181": "H08", "C-204": "H09", "C-229": "H10",
    "C-253": "H11", "C-281": "H12",
}
HELD_OUT = {"H04", "H05", "H10", "H11"}


def date_for(i):
    month = 1 + (i * 7) % 10
    day = 1 + (i * 13) % 27
    return f"2026-{month:02d}-{day:02d}"


def protocol(call_type, financing, discovery=True, visit=True, explained=None):
    p = {}
    if call_type in ("puppy_inquiry",):
        p["discovery_question"] = "observed" if discovery else "not_observed"
        p["visit_invited"] = "observed" if visit else "not_observed"
    else:
        p["discovery_question"] = "not_applicable"
        p["visit_invited"] = "not_applicable"
    if financing:
        p["approval_explained"] = explained or "not_observed"
    else:
        p["approval_explained"] = "not_applicable"
    return p


def main():
    ids = [f"C-{i:03d}" for i in range(1, 301)]
    bulk = [c for c in ids if c not in HARD]
    rng.shuffle(bulk)

    # Plan of the 288 bulk calls.
    plan = (["fin"] * 104 + ["inq"] * 112 + ["after"] * 42 + ["logi"] * 30)
    assert len(plan) == len(bulk)
    rows = []
    fin_ids = [c for c, p in zip(bulk, plan) if p == "fin"]

    # Inside financing calls: planted pattern + special cases.
    rng.shuffle(fin_ids)
    truncated_fin = set(fin_ids[:5])
    borderline = fin_ids[5:9]
    assured = set(fin_ids[9:11])
    rest = fin_ids[11:]
    specific_yes = set(rest[: len(rest) // 2])
    # Planted rate: specific time offered -> 80% agreed, otherwise 30%.
    agreed = set()
    yes_list = sorted(specific_yes)
    no_list = sorted(set(rest) - specific_yes)
    agreed |= set(yes_list[: round(len(yes_list) * 0.8)])
    agreed |= set(no_list[: round(len(no_list) * 0.3)])
    explained_set = set(rng.sample(rest, 30))

    for i, cid in enumerate(ids):
        n = int(cid[2:])
        store = STORES[(n * 3 + n // 7) % 4]
        advisor = ADVISORS[store][(n // 2) % 2]
        base = {
            "call_id": cid, "store": store, "advisor": advisor, "call_date": date_for(n),
            "caller": rng.choice(CALLERS), "breed": rng.choice(BREEDS),
        }
        if cid in HARD:
            base.update({"hard_case": HARD[cid], "held_out": HARD[cid] in HELD_OUT})
            rows.append(base)  # labels completed from hard_cases.jsonl
            continue
        kind = plan[bulk.index(cid)]
        r = dict(base)
        r["hard_case"] = None
        r["borderline"] = False
        r["unknown_speaker"] = False
        if kind == "fin":
            r["call_type"] = "puppy_inquiry"
            r["financing_conversation"] = True
            r["completeness"] = "truncated" if cid in truncated_fin else "complete"
            r["specific_time_offered"] = cid in specific_yes
            r["approval_statement"] = "advisor_explained_provider_decides" if cid in explained_set else "not_discussed"
            if cid in assured:
                r["approval_statement"] = "advisor_assured"
                r["specific_time_offered"] = True
            if cid in truncated_fin:
                r["next_step"], r["next_step_kind"] = "undetermined", "none"
                r["specific_time_offered"] = False
            elif cid in borderline:
                j = borderline.index(cid)
                r["borderline"] = True
                r["specific_time_offered"] = True
                if j < 2:
                    r["next_step"], r["next_step_kind"] = "agreed", "visit"
                else:
                    r["next_step"], r["next_step_kind"] = "not_agreed", "none"
            elif cid in assured:
                r["next_step"], r["next_step_kind"] = "agreed", "visit"
            elif cid in agreed:
                r["next_step"] = "agreed"
                r["next_step_kind"] = rng.choice(["visit", "visit", "visit", "callback", "application"])
            else:
                r["next_step"], r["next_step_kind"] = "not_agreed", "none"
            r["objections"] = sorted(set(rng.sample(["monthly_payment", "price", "spouse_decision", "timing", "distance"], rng.choice([0, 1, 1, 2]))))
            expl = "observed" if r["approval_statement"] == "advisor_explained_provider_decides" else "not_observed"
            r["protocol"] = protocol("puppy_inquiry", True, discovery=rng.random() < 0.8,
                                     visit=True if r["specific_time_offered"] else rng.random() < 0.6,
                                     explained=expl)
            if r["completeness"] == "truncated":
                r["protocol"]["visit_invited"] = "undetermined"
                r["protocol"]["approval_explained"] = "undetermined"
        elif kind == "inq":
            r["call_type"] = "puppy_inquiry"
            r["financing_conversation"] = False
            r["completeness"] = "truncated" if rng.random() < 0.03 else "complete"
            r["specific_time_offered"] = rng.random() < 0.5
            r["approval_statement"] = "not_discussed"
            if r["completeness"] == "truncated":
                r["next_step"], r["next_step_kind"] = "undetermined", "none"
            elif rng.random() < (0.7 if r["specific_time_offered"] else 0.35):
                r["next_step"], r["next_step_kind"] = "agreed", rng.choice(["visit", "visit", "callback", "hold"])
            else:
                r["next_step"], r["next_step_kind"] = "not_agreed", "none"
            r["objections"] = sorted(set(rng.sample(["price", "spouse_decision", "timing", "distance", "breed_fit", "breeder_info"], rng.choice([0, 1, 1, 2]))))
            r["protocol"] = protocol("puppy_inquiry", False, discovery=rng.random() < 0.75,
                                     visit=True if r["specific_time_offered"] else rng.random() < 0.5)
            if r["completeness"] == "truncated":
                r["protocol"]["visit_invited"] = "undetermined"
        else:
            r["call_type"] = "after_purchase" if kind == "after" else "logistics"
            r["financing_conversation"] = False
            r["completeness"] = "complete"
            r["specific_time_offered"] = False
            r["approval_statement"] = "not_discussed"
            if rng.random() < 0.5:
                r["next_step"], r["next_step_kind"] = "agreed", ("callback" if kind == "after" else rng.choice(["callback", "hold", "visit"]))
            else:
                r["next_step"], r["next_step_kind"] = "not_agreed", "none"
            r["objections"] = []
            r["protocol"] = protocol(r["call_type"], False)
        rows.append(r)

    # Hard-case labels (kept in sync with calls/hard_cases.jsonl by hand).
    hard_labels = json.loads((ROOT / "key" / "hard_case_labels.json").read_text())
    for r in rows:
        if r.get("hard_case"):
            lab = hard_labels[r["hard_case"]]
            for k in ("store", "advisor", "call_date"):
                lab.pop(k, None)
            r.update(lab)

    # Unknown-speaker turns sprinkled in a few complete non-financing calls.
    for r in rows:
        if not r.get("hard_case") and r["call_type"] == "after_purchase" and rng.random() < 0.15:
            r["unknown_speaker"] = True

    out = ROOT / "key" / "answer_key.jsonl"
    with out.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote", out, len(rows))


if __name__ == "__main__":
    main()
