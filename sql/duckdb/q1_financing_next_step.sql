-- In financing conversations, how often is a next step explicitly agreed?
-- One row per call: a call counts once.
WITH fin AS (
  SELECT call_id, completeness, next_step_status
  FROM extraction
  WHERE financing_conversation
    AND call_id NOT IN (SELECT call_id FROM excluded)
)
SELECT
  (SELECT count(*) FROM extraction WHERE financing_conversation)                  AS eligible,
  (SELECT count(*) FROM excluded
    WHERE call_id IN (SELECT call_id FROM extraction WHERE financing_conversation)) AS excluded_by_reviewer,
  count(*) FILTER (WHERE completeness = 'truncated')                              AS incomplete,
  count(*) FILTER (WHERE completeness = 'complete'
                     AND next_step_status = 'undetermined')                       AS undetermined,
  count(*) FILTER (WHERE completeness = 'complete'
                     AND next_step_status IN ('agreed', 'not_agreed'))            AS denominator,
  count(*) FILTER (WHERE completeness = 'complete'
                     AND next_step_status = 'agreed')                             AS numerator
FROM fin;
