-- GoogleSQL sketch, not run anywhere: this demo has no sales table.
SELECT
  c.call_id,
  c.next_step.status AS next_step_heard,
  s.sale_id IS NOT NULL AS sale_within_14_days
FROM call_audit.call_extractions AS c
LEFT JOIN store_sales.sales AS s
  ON s.customer_phone_hash = c.caller_phone_hash
 AND s.store_id = c.store_id
 AND s.sale_date BETWEEN c.call_date AND DATE_ADD(c.call_date, INTERVAL 14 DAY)
WHERE c.financing_conversation;
-- Read the result as an association, never as a cause.
