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
| `scripts/verify.py` | The quote check: text, speaker and turn, or the quote is rejected. |
| `scripts/build.py` | Loads DuckDB, runs `sql/duckdb/*.sql`, compares with the key and pass B, writes `results/results.json`. |
| `sql/bigquery/` | GoogleSQL DDL and query variants. Written against the BigQuery docs, **not run on BigQuery**. |
| `tests/` | `test_quotes.py` replays false quotes against the checker; `test_build.py` rebuilds and checks invariants. |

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
4. `build.py` checks every quote, sets aside any label whose quotes were all rejected, loads the tables into DuckDB and runs the SQL files.

## The questions and how they are answered

- **In financing conversations, how often is a next step explicitly agreed?** `sql/duckdb/q1_financing_next_step.sql`. One call counts once. The result reports eligible calls, cut-off recordings, undetermined outcomes and calls a reviewer excluded. Calls with loose wording are flagged, and every combination of excluding them is precomputed in `results.json`.
- **Show me a conversation worth reviewing.** `sql/duckdb/q2_approval_statements.sql`. It checks what advisors say about approval against a rule: approval and terms are decided by the financing provider. A caller's question and a caller repeating what someone heard do not count as advisor statements; an unidentified voice is undetermined.
- **Did this cause lost sales?** `sql/duckdb/q3_linked_sales.sql` finds no sales table. The answer is that these calls can't tell. `sql/bigquery/sales_join_sketch.sql` shows the join that would be needed, and even that gives an association, not a cause.

## Labels used for the checks

- *Quote found in transcript*: the quoted words are in the cited turn, said by the cited speaker.
- *Annotator agreement*: pass A and pass B give the same label.
- *Human-reviewed label*: none yet. No label in this repo has been reviewed by a person.

## Limits

The calls were written to be clear, so the extraction scores here are an upper bound. Real calls have crosstalk, transcription errors and outcomes nobody states out loud. On real data, the first step is a human-reviewed reference on an authorised sample, with errors per criterion and the rate of "undetermined" answers.
