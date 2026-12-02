"""Quote check: text, speaker and turn, or the quote is rejected.

What it checks: the quoted words appear in the cited turn, said by the cited
speaker, as whole words (a quote may not start or end inside a word), and the
quote is at least three words long, as the extraction guide requires.

What it does not check: whether the label drawn from the quote is the right
reading of the call. Code checks quoted words, speaker and turn. It does not
validate the interpretation.

Normalisation is limited to whitespace and quote characters, nothing else
(no case folding, no punctuation stripping).
"""
import re

_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})
MIN_WORDS = 3


def norm(s):
    return re.sub(r"\s+", " ", (s or "").translate(_QUOTES)).strip()


def _is_word(ch):
    return ch.isalnum() or ch == "_"


def found_in(q, text):
    """True if q occurs in text without cutting a word at either end."""
    start = text.find(q)
    while start >= 0:
        end = start + len(q)
        left_ok = start == 0 or not (_is_word(q[0]) and _is_word(text[start - 1]))
        right_ok = end == len(text) or not (_is_word(q[-1]) and _is_word(text[end]))
        if left_ok and right_ok:
            return True
        start = text.find(q, start + 1)
    return False


def check_evidence(turns, ev):
    """Return (ok, reason). turns: list of {turn, speaker, text}."""
    if not isinstance(ev, dict):
        return False, "malformed"
    q = norm(ev.get("quote"))
    if len(q.split()) < MIN_WORDS:
        return False, "quote too short"
    t = ev.get("turn")
    if not isinstance(t, int) or not 1 <= t <= len(turns):
        return False, "turn does not exist"
    row = turns[t - 1]
    text = norm(row["text"])
    if not found_in(q, text):
        if q in text:
            return False, "quote cuts a word"
        anywhere = any(found_in(q, norm(x["text"])) for x in turns)
        return False, "quote is in another turn" if anywhere else "quote not in transcript"
    if ev.get("speaker") != row["speaker"]:
        return False, "wrong speaker"
    return True, "found"
