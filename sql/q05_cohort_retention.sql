-- Q5. Monthly acquisition cohorts and how many of each cohort bought again in
-- later months. The first-purchase month is a MIN() window; month_number is
-- months since acquisition.
WITH first_buy AS (
  SELECT customer_id,
         MIN(strftime('%Y-%m', invoice_ts)) AS cohort_month
  FROM v_sales WHERE customer_id <> ''
  GROUP BY customer_id
),
activity AS (
  SELECT DISTINCT s.customer_id,
         f.cohort_month,
         strftime('%Y-%m', s.invoice_ts) AS activity_month
  FROM v_sales s
  JOIN first_buy f ON f.customer_id = s.customer_id
  WHERE s.customer_id <> ''
),
numbered AS (
  SELECT a.*,
         (CAST(substr(activity_month,1,4) AS INT) * 12 + CAST(substr(activity_month,6,2) AS INT))
       - (CAST(substr(cohort_month,1,4)   AS INT) * 12 + CAST(substr(cohort_month,6,2)   AS INT)) AS month_number
  FROM activity a
),
sized AS (
  SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size
  FROM first_buy GROUP BY cohort_month
)
SELECT n.cohort_month, n.month_number,
       COUNT(DISTINCT n.customer_id)                                AS active_customers,
       s.cohort_size,
       ROUND(100.0 * COUNT(DISTINCT n.customer_id) / s.cohort_size, 1) AS retention_pct
FROM numbered n
JOIN sized s ON s.cohort_month = n.cohort_month
WHERE n.month_number BETWEEN 0 AND 12
GROUP BY n.cohort_month, n.month_number, s.cohort_size
ORDER BY n.cohort_month, n.month_number;
