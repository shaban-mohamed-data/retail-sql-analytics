-- Q13. Product affinity: which two products land on the same invoice most
-- often (a self-join on the invoice, unordered pairs only).
WITH pairs AS (
  SELECT a.stock_code AS product_a, b.stock_code AS product_b, COUNT(*) AS invoices_together
  FROM (SELECT DISTINCT invoice, stock_code FROM v_sales) a
  JOIN (SELECT DISTINCT invoice, stock_code FROM v_sales) b
    ON a.invoice = b.invoice AND a.stock_code < b.stock_code
  GROUP BY 1, 2
)
SELECT p.product_a, pa.description AS product_a_name,
       p.product_b, pb.description AS product_b_name,
       p.invoices_together
FROM pairs p
LEFT JOIN (SELECT stock_code, MAX(description) AS description FROM v_sales GROUP BY 1) pa ON pa.stock_code = p.product_a
LEFT JOIN (SELECT stock_code, MAX(description) AS description FROM v_sales GROUP BY 1) pb ON pb.stock_code = p.product_b
ORDER BY p.invoices_together DESC
LIMIT 25;
