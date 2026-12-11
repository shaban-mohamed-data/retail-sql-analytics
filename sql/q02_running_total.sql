-- Q2. Cumulative revenue and each month's share of the two-year total.
-- SUM() OVER (ORDER BY ...) is a running total; the second window is the
-- whole-partition total, so the share needs no separate aggregate.
SELECT ym, revenue,
       ROUND(SUM(revenue) OVER (ORDER BY ym), 2)                    AS running_revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 1)             AS share_of_total_pct
FROM (
  SELECT strftime('%Y-%m', invoice_ts) AS ym, ROUND(SUM(line_revenue), 2) AS revenue
  FROM v_sales GROUP BY 1
)
ORDER BY ym;
