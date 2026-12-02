-- Is there anything in this dataset that links a call to a sale?
SELECT count(*) AS sales_tables
FROM information_schema.tables
WHERE lower(table_name) LIKE '%sale%' OR lower(table_name) LIKE '%order%';
