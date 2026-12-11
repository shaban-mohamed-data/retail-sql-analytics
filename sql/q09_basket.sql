-- Q9. Basket size: how many distinct products and units per order, and the
-- value distribution. Buckets make the long tail readable.
WITH basket AS (
  SELECT invoice,
         COUNT(DISTINCT stock_code) AS products,
         SUM(quantity)              AS units,
         ROUND(SUM(line_revenue), 2) AS value
  FROM v_sales
  GROUP BY invoice
)
SELECT CASE WHEN products = 1 THEN '1'
            WHEN products <= 3 THEN '2-3'
            WHEN products <= 10 THEN '4-10'
            WHEN products <= 25 THEN '11-25'
            WHEN products <= 50 THEN '26-50'
            ELSE '50+' END AS basket_bucket,
       COUNT(*)                                    AS orders,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM basket), 1) AS order_share_pct,
       ROUND(AVG(products), 1)                     AS avg_products,
       ROUND(AVG(units), 1)                        AS avg_units,
       ROUND(AVG(value), 2)                        AS avg_value,
       ROUND(SUM(value), 2)                        AS revenue
FROM basket
GROUP BY basket_bucket
ORDER BY MIN(products);
