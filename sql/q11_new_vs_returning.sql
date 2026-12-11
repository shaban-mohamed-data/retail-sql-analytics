-- Q11. Revenue split between customers buying for the first time and customers
-- who had already bought before. Shows whether growth is acquisition or repeat.
WITH first_buy AS (
  SELECT customer_id, MIN(strftime('%Y-%m', invoice_ts)) AS cohort_month
  FROM v_sales WHERE customer_id <> '' GROUP BY customer_id
),
m AS (
  SELECT strftime('%Y-%m', s.invoice_ts) AS ym,
         CASE WHEN strftime('%Y-%m', s.invoice_ts) = f.cohort_month THEN 'new' ELSE 'returning' END AS kind,
         SUM(s.line_revenue) AS revenue,
         COUNT(DISTINCT s.customer_id) AS customers
  FROM v_sales s JOIN first_buy f ON f.customer_id = s.customer_id
  WHERE s.customer_id <> ''
  GROUP BY ym, kind
)
SELECT ym,
       ROUND(SUM(CASE WHEN kind = 'new' THEN revenue ELSE 0 END), 2)       AS new_revenue,
       ROUND(SUM(CASE WHEN kind = 'returning' THEN revenue ELSE 0 END), 2) AS returning_revenue,
       SUM(CASE WHEN kind = 'new' THEN customers ELSE 0 END)               AS new_customers,
       SUM(CASE WHEN kind = 'returning' THEN customers ELSE 0 END)         AS returning_customers
FROM m GROUP BY ym ORDER BY ym;
