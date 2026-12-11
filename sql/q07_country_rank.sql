-- Q7. Country league table with DENSE_RANK and each country's share of revenue.
WITH c AS (
  SELECT country,
         ROUND(SUM(line_revenue), 2) AS revenue,
         COUNT(DISTINCT invoice)     AS orders,
         COUNT(DISTINCT customer_id) AS customers
  FROM v_sales
  GROUP BY country
)
SELECT DENSE_RANK() OVER (ORDER BY revenue DESC) AS country_rank,
       country, revenue, orders, customers,
       ROUND(revenue / orders, 2)                     AS avg_order_value,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS revenue_share_pct
FROM c
ORDER BY country_rank;
