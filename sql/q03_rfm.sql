-- Q3. RFM segmentation. Recency = days since last order against the day after
-- the last invoice in the data. Each score is a quintile (NTILE(5)), so the
-- segments are relative to this customer base, not absolute thresholds.
WITH snapshot AS (SELECT date(MAX(invoice_ts), '+1 day') AS d FROM v_sales),
cust AS (
  SELECT customer_id,
         CAST(julianday((SELECT d FROM snapshot)) - julianday(MAX(invoice_ts)) AS INT) AS recency_days,
         COUNT(DISTINCT invoice)             AS frequency,
         ROUND(SUM(line_revenue), 2)         AS monetary
  FROM v_sales
  WHERE customer_id <> ''
  GROUP BY customer_id
),
scored AS (
  SELECT *,
         NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
         NTILE(5) OVER (ORDER BY frequency)         AS f_score,
         NTILE(5) OVER (ORDER BY monetary)          AS m_score
  FROM cust
),
segmented AS (
  SELECT *,
    CASE
      WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
      WHEN r_score >= 3 AND f_score >= 3                  THEN 'Loyal'
      WHEN r_score >= 4 AND f_score <= 2                  THEN 'New / promising'
      WHEN r_score = 3 AND f_score <= 2                   THEN 'Needs attention'
      WHEN r_score <= 2 AND f_score >= 3                  THEN 'At risk (was loyal)'
      ELSE 'Hibernating'
    END AS segment
  FROM scored
)
SELECT segment,
       COUNT(*)                                                   AS customers,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM scored), 1) AS customer_share_pct,
       ROUND(SUM(monetary), 2)                                    AS revenue,
       ROUND(100.0 * SUM(monetary) / (SELECT SUM(monetary) FROM scored), 1) AS revenue_share_pct,
       ROUND(AVG(monetary), 2)                                    AS avg_lifetime_value,
       ROUND(AVG(frequency), 1)                                   AS avg_orders,
       CAST(AVG(recency_days) AS INT)                             AS avg_days_since_order
FROM segmented
GROUP BY segment
ORDER BY revenue DESC;
