-- Q12. Returns: cancelled value against gross sales, by month. A month with a
-- high return rate is a different problem from a month with low sales.
WITH gross AS (
  SELECT strftime('%Y-%m', invoice_ts) AS ym, SUM(line_revenue) AS gross_revenue
  FROM v_sales GROUP BY 1
),
ret AS (
  SELECT strftime('%Y-%m', invoice_ts) AS ym,
         SUM(ABS(quantity) * price)    AS returned_value,
         COUNT(DISTINCT invoice)       AS return_orders
  FROM v_returns GROUP BY 1
)
SELECT g.ym, ROUND(g.gross_revenue, 2) AS gross_revenue,
       ROUND(COALESCE(r.returned_value, 0), 2) AS returned_value,
       COALESCE(r.return_orders, 0)            AS return_orders,
       ROUND(100.0 * COALESCE(r.returned_value, 0) / g.gross_revenue, 2) AS return_rate_pct
FROM gross g LEFT JOIN ret r ON r.ym = g.ym
ORDER BY g.ym;
