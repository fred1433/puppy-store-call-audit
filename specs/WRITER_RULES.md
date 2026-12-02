# Rules for writing the synthetic calls

You write fictional phone calls to a puppy store, as diarized transcripts. They are training material for a call-audit demo; nothing in them is about a real company or person.

Follow each call's beat sheet exactly: every beat must be clearly true in the transcript, and nothing in the transcript may contradict a beat. Everything not covered by a beat is free, and should feel like a real call.

Style
- 6 to 20 turns. Mix lengths: some calls are brisk (7-9 turns), some meander (15-20).
- Real phone speech: short turns, "um", repairs, a caller who talks over, small talk about the puppy's color or personality, someone checking a calendar. Vary openings and closings; do not reuse the same greeting twice in a row. The advisor sometimes says their first name in the greeting.
- Americans in north Texas, warm and plain. English only.
- Speaker labels: exactly "Advisor", "Caller", or "Unknown" (Unknown only where the beat sheet asks for it).

Never
- The em dash character. Use commas or periods.
- Any company or brand name, any store name (say "the store" or "our store"), any dollar amount or price figure.
- Any illness, symptom, vet visit for a problem, or anything about breeding conditions. Puppies are healthy; records and papers are fine to mention.
- Labels or commentary inside the text (no "[objection]", no narration). The only bracket allowed is " [recording ends]" at the end of a truncated call.
- Approval being certain, unless a beat explicitly asks for it.
- A day and time proposed by the advisor, unless a beat says the advisor proposes one.

Output format: one JSON object per line (JSONL), in the order of the beat sheet:
{"call_id": "C-001", "turns": [{"turn": 1, "speaker": "Advisor", "text": "..."}, {"turn": 2, "speaker": "Caller", "text": "..."}]}
Keys exactly call_id and turns; turn numbers start at 1 and increase by 1.
