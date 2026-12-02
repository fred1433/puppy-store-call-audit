-- Every call behind the number, with the category it falls in.
SELECT call_id,
       CASE WHEN call_id IN (SELECT call_id FROM excluded) THEN 'excluded'
            WHEN completeness = 'truncated' THEN 'incomplete'
            WHEN next_step_status = 'undetermined' THEN 'undetermined'
            ELSE next_step_status END AS category,
       next_step_borderline AS borderline
FROM extraction
WHERE financing_conversation
ORDER BY call_id;
