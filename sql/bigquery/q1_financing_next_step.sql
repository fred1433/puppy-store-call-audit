-- GoogleSQL variant of q1. Written against the BigQuery docs, not run on BigQuery.
SELECT
  COUNT(*) AS eligible,
  COUNTIF(call_id IN UNNEST(@excluded_call_ids)) AS excluded_by_reviewer,
  COUNTIF(call_id NOT IN UNNEST(@excluded_call_ids) AND completeness = 'truncated') AS incomplete,
  COUNTIF(call_id NOT IN UNNEST(@excluded_call_ids) AND completeness = 'complete'
          AND next_step.status = 'undetermined') AS undetermined,
  COUNTIF(call_id NOT IN UNNEST(@excluded_call_ids) AND completeness = 'complete'
          AND next_step.status IN ('agreed', 'not_agreed')) AS denominator,
  COUNTIF(call_id NOT IN UNNEST(@excluded_call_ids) AND completeness = 'complete'
          AND next_step.status = 'agreed') AS numerator
FROM call_audit.call_extractions
WHERE financing_conversation
  AND extraction_version = @extraction_version
  AND call_date BETWEEN @start_date AND @end_date;
