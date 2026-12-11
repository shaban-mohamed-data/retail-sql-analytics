-- Q1. Monthly revenue, orders and average order value, with month-over-month
-- and year-over-year growth. LAG() reads the previous row of the same result.
WITH m AS (
  SELECT strftime('%Y-%m', invoice_ts)          AS ym,
         ROUND(SUM(line_revenue), 2)            AS revenue,
         COUNT(DISTINCT invoice)                AS orders,
         COUNT(DISTINCT customer_id)            AS customers
  FROM v_sales
  GROUP BY 1
)
SELECT ym, revenue, orders, customers,
       ROUND(revenue / orders, 2) AS avg_order_value,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY ym))
             / LAG(revenue) OVER (ORDER BY ym), 1)          AS mom_pct,
       ROUND(100.0 * (revenue - LAG(revenue, 12) OVER (ORDER BY ym))
             / LAG(revenue, 12) OVER (ORDER BY ym), 1)      AS yoy_pct
FROM m
ORDER BY ym;
