-- Calls where approval or lender terms came up, or the call cut off before it could be told,
-- grouped by what the advisor said. 'undetermined' = voice not identified, or recording cut off.
SELECT approval_status,
       count(*) AS calls,
       list(call_id ORDER BY call_id) AS call_ids
FROM extraction
WHERE approval_status <> 'not_discussed'
GROUP BY approval_status
ORDER BY calls DESC;
