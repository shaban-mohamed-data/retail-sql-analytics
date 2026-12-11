-- Q4. Customer concentration: the biggest customers and how much of total
-- revenue the top N carry (classic Pareto check).
WITH cust AS (
  SELECT customer_id, country,
         COUNT(DISTINCT invoice)     AS orders,
         ROUND(SUM(line_revenue), 2) AS revenue
  FROM v_sales WHERE customer_id <> ''
  GROUP BY customer_id, country
),
ranked AS (
  SELECT *,
         RANK() OVER (ORDER BY revenue DESC) AS revenue_rank,
         ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC ROWS UNBOUNDED PRECEDING)
               / SUM(revenue) OVER (), 2)    AS cumulative_share_pct
  FROM cust
)
SELECT revenue_rank, customer_id, country, orders, revenue, cumulative_share_pct
FROM ranked
WHERE revenue_rank <= 20
ORDER BY revenue_rank;
