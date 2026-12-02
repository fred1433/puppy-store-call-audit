-- Calls where financing approval came up, by what the advisor said.
SELECT approval_status,
       count(*) AS calls,
       list(call_id ORDER BY call_id) AS call_ids
FROM extraction
WHERE approval_status <> 'not_discussed'
GROUP BY approval_status
ORDER BY calls DESC;
