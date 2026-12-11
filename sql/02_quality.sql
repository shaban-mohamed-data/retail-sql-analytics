DROP VIEW IF EXISTS v_quality;
CREATE VIEW v_quality AS
SELECT 'raw rows'                       AS check_name, COUNT(*) AS value FROM raw_lines
UNION ALL SELECT 'duplicate raw rows', COUNT(*) FROM (
  SELECT invoice, stock_code, quantity, invoice_ts, price, customer_id, COUNT(*) c
  FROM raw_lines GROUP BY 1,2,3,4,5,6 HAVING c > 1)
UNION ALL SELECT 'missing customer_id', COUNT(*) FROM raw_lines WHERE customer_id IS NULL OR customer_id = ''
UNION ALL SELECT 'missing description', COUNT(*) FROM raw_lines WHERE description IS NULL OR description = ''
UNION ALL SELECT 'cancellation lines', COUNT(*) FROM lines WHERE is_cancellation = 1
UNION ALL SELECT 'non-product lines', COUNT(*) FROM lines WHERE is_product = 0
UNION ALL SELECT 'zero or negative price', COUNT(*) FROM lines WHERE price <= 0
UNION ALL SELECT 'zero or negative quantity', COUNT(*) FROM lines WHERE quantity <= 0
UNION ALL SELECT 'distinct invoices', COUNT(DISTINCT invoice) FROM lines
UNION ALL SELECT 'distinct customers', COUNT(DISTINCT customer_id) FROM lines WHERE customer_id <> ''
UNION ALL SELECT 'distinct products', COUNT(DISTINCT stock_code) FROM lines WHERE is_product = 1
UNION ALL SELECT 'countries', COUNT(DISTINCT country) FROM lines;
