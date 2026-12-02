-- GoogleSQL, written against the BigQuery docs, not run on BigQuery.
CREATE TABLE IF NOT EXISTS call_audit.call_extractions (
  call_id STRING NOT NULL,
  call_date DATE NOT NULL,
  store_id STRING,
  advisor_id STRING,
  caller_phone_hash STRING,        -- hashed, to join sales later; never the raw number
  transcript_version STRING,
  completeness STRING,              -- complete | truncated
  extraction_version STRING,        -- which guide and model produced this row
  rubric_version STRING,            -- which audit rule set applied on call_date
  call_type STRING,
  financing_conversation BOOL,
  next_step STRUCT<status STRING, kind STRING, borderline BOOL>,
  advisor_offered_specific_time BOOL,
  approval_status STRING,
  observations ARRAY<STRUCT<
    field STRING, value STRING, turn INT64, speaker STRING, quote STRING, quote_found BOOL>>,
  extracted_at TIMESTAMP
)
PARTITION BY call_date
CLUSTER BY store_id, advisor_id, call_type;
-- The sales outcome lives in another system and is joined later; it is never
-- written into this table as if it had been heard in the call.
