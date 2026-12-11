-- Cleaning rules, applied once at load time. Every rule is documented in
-- README.md ("Cleaning rules") and every excluded row is counted in the
-- data-quality output so nothing disappears silently.
DROP TABLE IF EXISTS lines;
CREATE TABLE lines AS
SELECT
  sheet,
  invoice,
  stock_code,
  TRIM(description)                       AS description,
  quantity,
  invoice_ts,
  price,
  customer_id,
  country,
  ROUND(quantity * price, 2)              AS line_revenue,
  -- invoice prefix C = cancellation / return in this dataset
  CASE WHEN invoice LIKE 'C%' THEN 1 ELSE 0 END AS is_cancellation,
  -- service lines (POST, DOT, M, BANK CHARGES ...) are not products
  CASE WHEN stock_code GLOB '[0-9][0-9][0-9][0-9][0-9]*' THEN 1 ELSE 0 END AS is_product
FROM raw_lines;

CREATE INDEX idx_lines_ts   ON lines(invoice_ts);
CREATE INDEX idx_lines_cust ON lines(customer_id);
CREATE INDEX idx_lines_inv  ON lines(invoice);

-- Analysis base: product sales only, cancellations and returns removed.
DROP VIEW IF EXISTS v_sales;
CREATE VIEW v_sales AS
SELECT *
FROM lines
WHERE is_cancellation = 0
  AND is_product = 1
  AND quantity > 0
  AND price > 0;

-- Return lines (cancellations) kept separately for the returns query.
DROP VIEW IF EXISTS v_returns;
CREATE VIEW v_returns AS
SELECT *
FROM lines
WHERE is_cancellation = 1
  AND is_product = 1
  AND quantity < 0;
