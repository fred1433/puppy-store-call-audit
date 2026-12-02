# Puppy-store call audit: counts you can trace back to the calls

A small, reproducible version of a call-audit pipeline: 300 synthetic phone calls to a puppy store, one structured record per call, questions answered with SQL, and every count traceable to the calls and the exact words behind it.

Everything here is synthetic. No real customer, employee, store or company appears in the calls.

## What is in the repo

| Path | What it is |
| --- | --- |
| `key/answer_key.jsonl` | Labels for every call, written **before** the calls (`scripts/make_key.py`). |
| `key/hard_case_labels.json`, `scripts/hard_cases_src.py` | Twelve hard cases written by hand first. Eight were used while writing the guide; four (H04, H05, H10, H11) were held out. |
| `specs/` | Beat sheets the call writers worked from, and their rules. |
| `calls/` | The 300 transcripts, one JSON per line, speakers `Advisor`, `Caller`, `Unknown`, numbered turns. |
| `EXTRACTION_GUIDE.md` | The guide the extraction model follows: schema and definitions. |
| `extraction/pass_a_*.jsonl` | Pass A: one record per call, by a small Claude model (Haiku), blind to the key. |
| `extraction/pass_b_*.jsonl` | Pass B: a second annotator (Claude Sonnet) on a 60-call sample (`extraction/sample_b.txt`). |
| `scripts/verify.py` | The quote check: at least three whole words, in the cited turn, said by the cited speaker, or the quote is rejected. It does not judge whether the label drawn from the quote is right. |
| `review/loose_wording_lines.json` | For the ten calls the extraction flagged as loose wording, the words that make them loose. Picked by hand for the page, then checked by `verify.py` like every other quote. |
| `scripts/build.py` | Loads DuckDB, runs `sql/duckdb/*.sql`, compares with the key and pass B, writes `results/results.json`. |
| `sql/bigquery/` | GoogleSQL DDL and query variants. Written against the BigQuery docs, **not run on BigQuery**. |
| `tests/` | `test_quotes.py` replays false quotes against the checker (wrong speaker, wrong turn, two turns glued, cut inside a word, two words only, a day or number swapped); `test_build.py` rebuilds and checks invariants. |

## Reproduce

```bash
python3 -m venv .venv && .venv/bin/pip install duckdb
.venv/bin/python scripts/build.py          # writes results/results.json
.venv/bin/python tests/test_build.py
python3 tests/test_quotes.py
```

No model is called by any of these: the transcripts and extractions are files in the repo.

## How it was made

1. The answer key came first. It fixes, for every call, the call type, whether financing is discussed, whether a next step is agreed, what the advisor says about financing approval, and one planted pattern: in financing calls, a next step is agreed more often when the advisor offers a specific day and time.
2. Claude models wrote the calls from beat sheets derived from the key, in six batches.
3. While the extraction ran, the `key/` and `specs/` folders and the hard-case source were made unreadable (`chmod 000`), and each extraction agent was told to read only the guide and its batch of transcripts.
4. `build.py` checks every quote, sets aside a positive financing, next-step or approval label whose quotes were all rejected, loads the tables into DuckDB and runs the SQL files. Code checks quoted words, speaker and turn. It does not validate the interpretation.

## The questions and how they are answered

- **In financing conversations, how often is a next step explicitly agreed?** `sql/duckdb/q1_financing_next_step.sql`. One call counts once. The result reports eligible calls, cut-off recordings, undetermined outcomes and calls a reviewer excluded. Calls with loose wording are flagged, and every combination of excluding them is precomputed in `results.json`.
- **Show me a conversation worth reviewing.** `sql/duckdb/q2_approval_statements.sql`. It checks what advisors say about approval against a rule: approval and terms are decided by the financing provider. The calls it groups are those where approval or lender terms came up, or the call cut off before it could be told; on two of them (C-112, C-124) the extraction disagrees with the answer key, which has no approval statement. A caller's question and a caller repeating what someone heard do not count as advisor statements; an unidentified voice is undetermined.
- **Did these calls cost sales?** No sales outcomes are linked in this demo, by design, so these calls can't tell. `sql/bigquery/sales_join_sketch.sql` shows the join that would be needed; even that gives an association. To attribute a sales lift to a script change, your team would need a controlled comparison.

## Labels used for the checks

- *Quote found in transcript*: at least three whole words, in the cited turn, said by the cited speaker. It says nothing about whether the label is the right reading.
- *Annotator agreement*: pass A and pass B give the same label.
- *Human-reviewed label*: none yet. No label in this repo has been reviewed by a person.

## Limits

These results measure agreement with planned labels on scripted calls. They do not estimate accuracy on real recordings. The calls, the extraction and the second reading were all done by Claude models. Real calls have crosstalk, transcription errors and outcomes nobody states out loud. On real data, the first step is a human-reviewed reference on an authorised sample, with errors per criterion and the rate of "undetermined" answers.
