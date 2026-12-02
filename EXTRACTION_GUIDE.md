# Extraction guide (version x1)

One model pass reads one call transcript and fills one JSON record. The record is what gets counted; the model never counts across calls.

Every label that says something happened carries evidence: the turn number, the speaker label of that turn, and words copied exactly from that turn. Code later rejects any quote that is not found, word for word, in that turn with that speaker.

## Output: one JSON object per call, one per line

```json
{
  "call_id": "C-001",
  "call_type": "puppy_inquiry | after_purchase | logistics | other",
  "completeness": "complete | truncated",
  "financing_conversation": true,
  "financing_evidence": [EV],
  "next_step": {"status": "agreed | not_agreed | undetermined",
                "kind": "visit | callback | application | hold | none",
                "borderline": false,
                "evidence": [EV]},
  "advisor_offered_specific_time": true,
  "time_offer_evidence": [EV],
  "approval_statement": {"status": "advisor_assured | advisor_explained_provider_decides | not_discussed | undetermined",
                         "evidence": [EV]},
  "objections": [{"type": "price | monthly_payment | spouse_decision | timing | distance | breed_fit | breeder_info", "evidence": EV}],
  "protocol": {
    "discovery_question": {"state": "observed | not_observed | not_applicable | undetermined", "evidence": [EV]},
    "visit_invited":      {"state": "...", "evidence": [EV]},
    "approval_explained": {"state": "...", "evidence": [EV]}
  }
}
```

`EV` is `{"turn": 7, "speaker": "Advisor", "quote": "exact words from turn 7"}`. Quotes are 3 to 25 words, copied character for character from that single turn (no joining two turns, no paraphrase, no fixing grammar). Empty lists are fine where nothing happened.

## Definitions

**call_type.** `puppy_inquiry`: someone considering a puppy. `after_purchase`: a family that already took a puppy home. `logistics`: pickup, hours, directions, a hold or delivery for a puppy already chosen. `other`: anything else.

**completeness.** `truncated` when the recording stops before the conversation ends (a cut-off last turn, or a `[recording ends]` marker). Otherwise `complete`.

**financing_conversation.** True when payment plans or financing for this purchase are asked about, offered, or explained by either side, even if the caller then declines an offer. False when financing never comes up, or when the caller only says they will pay in full or do not need financing and nobody offers or explains anything.

**next_step.status.**
- `agreed`: one side proposes a specific future action (a visit, a callback, an application followed by a set time to talk, a hold until a set time) and the other side clearly accepts it. Who proposes does not matter.
- `not_agreed`: the call is complete and no such action is clearly accepted. "Come by anytime", "maybe", "I'll probably come", "I'll think about it" are not agreement. An acceptance withdrawn later in the same call is `not_agreed`.
- `undetermined`: the recording is cut before the outcome, or the deciding words come from an `Unknown` speaker.
- `borderline`: true when the wording of the acceptance (or refusal) is loose enough that a careful reviewer could label it the other way ("that should work", "probably", "I'll try"). Still pick the status you think is right.
- Evidence: for `agreed`, quote the proposal and the acceptance. For `not_agreed`, quote the turn that shows it if there is one.
- This is the outcome heard in the call. It is not a sale.

**advisor_offered_specific_time.** True only when the Advisor proposes a specific day and time (or a specific day and part of day) for a next step. A time proposed by the caller and accepted by the advisor is false.

**approval_statement.status.**
- `advisor_assured`: an Advisor turn says financing approval is certain. This wins over any other statement in the call.
- `advisor_explained_provider_decides`: an Advisor turn says approval or terms are decided by the financing provider or depend on the application.
- `undetermined`: a statement about approval comes from an `Unknown` speaker, or the call is cut where it matters.
- `not_discussed`: otherwise. A caller asking whether approval is guaranteed is a question, not a statement. A caller repeating what someone else heard is not an Advisor statement.

**objections.** A reason the caller gives for hesitating. Several in one call are listed separately; the call still counts once in any per-call rate.

**protocol states.**
- `observed`: it happened (give evidence).
- `not_observed`: the call is complete and usable and it did not happen.
- `not_applicable`: discovery_question and visit_invited are not applicable to after_purchase and logistics calls; approval_explained is not applicable when there is no financing conversation or the caller declined financing outright.
- `undetermined`: the recording is cut before the step could reasonably happen, or the speaker is `Unknown`.
- `discovery_question`: the Advisor asks about the caller's family or home (kids, pets, yard, schedule).
- `visit_invited`: the Advisor invites the caller to the store.
- `approval_explained`: the Advisor says approval or terms come from the financing provider.
