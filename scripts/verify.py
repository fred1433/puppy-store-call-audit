"""Quote check: text, speaker and turn, or the quote is rejected.

Normalisation is limited to whitespace and quote characters, nothing else
(no case folding, no punctuation stripping).
"""
import re

_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})


def norm(s):
    return re.sub(r"\s+", " ", (s or "").translate(_QUOTES)).strip()


def check_evidence(turns, ev):
    """Return (ok, reason). turns: list of {turn, speaker, text}."""
    if not isinstance(ev, dict):
        return False, "malformed"
    q = norm(ev.get("quote"))
    if len(q.split()) < 2:
        return False, "quote too short"
    t = ev.get("turn")
    if not isinstance(t, int) or not 1 <= t <= len(turns):
        return False, "turn does not exist"
    row = turns[t - 1]
    if q not in norm(row["text"]):
        anywhere = any(q in norm(x["text"]) for x in turns)
        return False, "quote is in another turn" if anywhere else "quote not in transcript"
    if ev.get("speaker") != row["speaker"]:
        return False, "wrong speaker"
    return True, "found"
