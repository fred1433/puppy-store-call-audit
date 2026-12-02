"""Turn the answer key into beat sheets for the call writers (6 batches of 48)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OBJ = {
    "price": "the caller says the price is more than they expected",
    "monthly_payment": "the caller worries whether the monthly payment will fit their budget",
    "spouse_decision": "the caller needs to talk it over with a spouse or partner first",
    "timing": "the caller is unsure about timing (a move, a trip, a busy month)",
    "distance": "the caller mentions the store is a long drive",
    "breed_fit": "the caller is unsure the breed fits their home (size, shedding, apartment, energy)",
    "breeder_info": "the caller asks to see the breeder information; the advisor says it is shown on the puppy's page when available",
}


def beats(r):
    b = []
    t = r["call_type"]
    if t == "puppy_inquiry":
        b.append(f"A prospective buyer calls about a {r['breed']} puppy they saw online.")
    elif t == "after_purchase":
        b.append(f"A family who took home a {r['breed']} puppy recently calls with a practical follow-up question (feeding schedule, papers or registration, copy of vaccination records, microchip registration, house-training tips). No illness or health problem.")
    else:
        b.append(f"A logistics call about a {r['breed']} puppy: picking up a reserved puppy, store hours, directions, a reservation hold, or a delivery question.")
    if r["financing_conversation"]:
        b.append("Financing is discussed for this purchase (the caller asks about payment plans or the advisor explains options; vary: monthly payments, no-interest terms, options that don't require credit, applying online).")
    else:
        b.append("Financing and payment plans are never mentioned.")
    a = r["approval_statement"]
    if a == "advisor_explained_provider_decides":
        b.append("At some point the advisor says, in their own words, that approval and the terms are decided by the financing provider based on the application.")
    elif a == "advisor_assured":
        b.append("The advisor tells the caller approval is certain (for example 'you'll be approved, don't worry about it'). This is a deliberate error by a fictional advisor.")
    elif r["financing_conversation"]:
        b.append("Nobody talks about whether approval is guaranteed or who decides it.")
    for o in r.get("objections", []):
        b.append("Objection: " + OBJ[o] + ".")
    p = r["protocol"]
    if p["discovery_question"] == "observed":
        b.append("The advisor asks at least one question about the caller's family or home (kids, other pets, yard, schedule).")
    elif p["discovery_question"] == "not_observed":
        b.append("The advisor asks no question about the caller's family or home.")
    if p["visit_invited"] == "observed":
        b.append("The advisor invites the caller to come to the store.")
    elif p["visit_invited"] == "not_observed":
        b.append("The advisor never invites the caller to the store (if a visit happens, the caller asks for it).")
    if r["completeness"] == "truncated":
        b.append("The recording is cut before any next step is settled: the last turn stops mid-sentence and ends with ' [recording ends]'.")
    else:
        k = r["next_step_kind"]
        what = {"visit": "a store visit on a specific day and time",
                "callback": "a phone callback at a specific day and time",
                "application": "the caller submits the financing application and they agree on a specific time to talk again",
                "hold": "holding the puppy until a specific day and time"}.get(k)
        if r["specific_time_offered"]:
            b.append("The advisor proposes a specific day AND time for a next step.")
        else:
            b.append("The advisor never proposes a specific day and time; any day or time mentioned comes from the caller, or none at all.")
        if r["next_step"] == "agreed":
            if r["borderline"]:
                b.append(f"Next step: {what}. The caller accepts, but loosely (for example 'yeah, that should work, see you then'): a careful reader could hesitate, yet it is an acceptance.")
            else:
                b.append(f"Next step: {what}. Both sides explicitly accept it (the caller clearly says yes to that day/time and the advisor confirms).")
        else:
            if r["borderline"]:
                b.append("No next step is firmly agreed: the caller answers the proposal with something like 'probably' or 'I'll try to make it', never a firm yes, and the advisor ends warmly.")
            else:
                b.append("No next step is explicitly agreed. Vary how: the caller declines, says they'll think about it, or the advisor only says 'come by anytime'. If the advisor proposed a time, the caller does not accept it.")
    if r.get("unknown_speaker"):
        b.append("One or two short turns come from a second voice on the caller's side that the transcript labels Unknown; they do not change the outcome.")
    return b


def main():
    rows = [json.loads(l) for l in (ROOT / "key" / "answer_key.jsonl").read_text().splitlines()]
    bulk = [r for r in rows if not r.get("hard_case")]
    for i in range(6):
        chunk = bulk[i * 48:(i + 1) * 48]
        out = ROOT / "specs" / f"batch_{i + 1}.md"
        lines = [f"# Writer batch {i + 1}: {len(chunk)} calls\n"]
        for r in chunk:
            lines.append(f"## {r['call_id']}\nAdvisor: {r['advisor']}. Caller first name: {r['caller']}. Puppy: {r['breed']}.")
            lines += ["- " + x for x in beats(r)]
            lines.append("")
        out.write_text("\n".join(lines))
    print("specs written")


if __name__ == "__main__":
    main()
