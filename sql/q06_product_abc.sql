-- Q6. Product ABC analysis: rank products by revenue and bucket them by
-- cumulative share (A = first 80%, B = next 15%, C = tail).
WITH prod AS (
  SELECT stock_code,
         MAX(description)                  AS description,
         SUM(quantity)                     AS units,
         ROUND(SUM(line_revenue), 2)       AS revenue,
         COUNT(DISTINCT invoice)           AS orders
  FROM v_sales
  GROUP BY stock_code
),
ranked AS (
  SELECT *,
         ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC ROWS UNBOUNDED PRECEDING)
               / SUM(revenue) OVER (), 2) AS cumulative_share_pct
  FROM prod
)
SELECT stock_code, description, units, orders, revenue, cumulative_share_pct,
       CASE WHEN cumulative_share_pct <= 80 THEN 'A'
            WHEN cumulative_share_pct <= 95 THEN 'B'
            ELSE 'C' END AS abc_class
FROM ranked
ORDER BY revenue DESC;
