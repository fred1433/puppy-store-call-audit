"""Replay plausible false quotes against the checker; every one must be rejected.

Run: python tests/test_quotes.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from verify import check_evidence  # noqa: E402


def calls():
    out = {}
    for f in sorted((ROOT / "calls").glob("*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                out[c["call_id"]] = c["turns"]
    return out


def main():
    C = calls()
    ids = sorted(C)
    good = bad_total = bad_caught = 0
    escaped = []
    for i, cid in enumerate(ids):
        T = C[cid]
        other = C[ids[(i + 1) % len(ids)]]
        for t in T:
            words = t["text"].split()
            if len(words) < 6:
                continue
            q = " ".join(words[:6])
            # Genuine quote, and the same with extra spaces and curly quotes: accepted.
            for variant in (q, "  " + q.replace(" ", "   ") + " ", q.replace("'", "’")):
                ok, why = check_evidence(T, {"turn": t["turn"], "speaker": t["speaker"], "quote": variant})
                assert ok, (cid, t["turn"], variant, why)
                good += 1
            fakes = []
            sp = {"Advisor": "Caller", "Caller": "Advisor", "Unknown": "Advisor"}[t["speaker"]]
            fakes.append(("wrong speaker", {"turn": t["turn"], "speaker": sp, "quote": q}))
            if t["turn"] < len(T):
                fakes.append(("wrong turn", {"turn": t["turn"] + 1, "speaker": T[t["turn"]]["speaker"], "quote": q}))
                nxt = T[t["turn"]]["text"].split()
                if nxt:
                    fakes.append(("two turns glued", {"turn": t["turn"], "speaker": t["speaker"], "quote": " ".join(words[-3:] + nxt[:3])}))
            fakes.append(("turn that does not exist", {"turn": len(T) + 3, "speaker": t["speaker"], "quote": q}))
            fakes.append(("case changed", {"turn": t["turn"], "speaker": t["speaker"], "quote": q.upper() if q.upper() != q else q.lower()}))
            fakes.append(("one word changed", {"turn": t["turn"], "speaker": t["speaker"], "quote": " ".join(words[:5] + ["definitely"])}))
            m = re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|noon|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", t["text"])
            if m:
                swap = {"Saturday": "Sunday", "Sunday": "Saturday"}.get(m.group(1), "twelve" if m.group(1) != "twelve" else "ten")
                bad = t["text"][: m.start()] + swap + t["text"][m.end():]
                fakes.append(("number or day swapped", {"turn": t["turn"], "speaker": t["speaker"], "quote": bad}))
            ow = other[min(len(other), t["turn"]) - 1]["text"].split()
            if len(ow) >= 6:
                fakes.append(("passage from another call", {"turn": t["turn"], "speaker": t["speaker"], "quote": " ".join(ow[:6])}))
            for kind, ev in fakes:
                bad_total += 1
                ok, why = check_evidence(T, ev)
                if ok:
                    if kind == "passage from another call" and ev["quote"] in t["text"]:
                        bad_total -= 1  # the two calls genuinely share these words
                        continue
                    escaped.append((cid, kind, ev))
                else:
                    bad_caught += 1
    print(f"genuine quotes accepted: {good}")
    print(f"false quotes rejected: {bad_caught} of {bad_total}")
    for e in escaped[:10]:
        print("ESCAPED", e)
    assert not escaped
    return dict(genuine_accepted=good, false_rejected=bad_caught, false_total=bad_total)


if __name__ == "__main__":
    res = main()
    (ROOT / "results" / "quote_test.json").write_text(json.dumps(res))
