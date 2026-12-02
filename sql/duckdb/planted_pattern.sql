-- Planted before the calls were written: in financing calls, a next step is
-- agreed more often when the advisor offers a specific day and time.
SELECT advisor_offered_specific_time AS advisor_offered_time,
       count(*) AS usable_calls,
       count(*) FILTER (WHERE next_step_status = 'agreed') AS agreed
FROM extraction
WHERE financing_conversation
  AND completeness = 'complete'
  AND next_step_status IN ('agreed', 'not_agreed')
GROUP BY 1
ORDER BY 1 DESC;
