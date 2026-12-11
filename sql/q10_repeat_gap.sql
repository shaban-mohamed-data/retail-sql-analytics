-- Q10. How long between repeat orders? Days between consecutive invoices per
-- customer, summarised with row-number percentiles (SQLite has no median()).
WITH inv AS (
  SELECT customer_id, invoice, MIN(invoice_ts) AS ts
  FROM v_sales WHERE customer_id <> ''
  GROUP BY customer_id, invoice
),
gaps AS (
  SELECT customer_id,
         julianday(ts) - julianday(LAG(ts) OVER (PARTITION BY customer_id ORDER BY ts)) AS gap_days
  FROM inv
),
ranked AS (
  SELECT gap_days, ROW_NUMBER() OVER (ORDER BY gap_days) AS rn, COUNT(*) OVER () AS n
  FROM gaps WHERE gap_days IS NOT NULL
)
SELECT 'p25' AS metric, ROUND(gap_days, 0) AS gap_days FROM ranked WHERE rn = CAST(n * 0.25 AS INT)
UNION ALL SELECT 'median', ROUND(gap_days, 0) FROM ranked WHERE rn = CAST(n * 0.50 AS INT)
UNION ALL SELECT 'p75',    ROUND(gap_days, 0) FROM ranked WHERE rn = CAST(n * 0.75 AS INT)
UNION ALL SELECT 'p90',    ROUND(gap_days, 0) FROM ranked WHERE rn = CAST(n * 0.90 AS INT)
UNION ALL SELECT 'repeat orders measured', n FROM ranked WHERE rn = 1;
