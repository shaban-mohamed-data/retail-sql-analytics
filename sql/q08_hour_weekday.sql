-- Q8. When do people buy? Revenue and order counts by weekday and hour,
-- which is what staffing and campaign timing decisions hang on.
SELECT CASE CAST(strftime('%w', invoice_ts) AS INT)
         WHEN 0 THEN 'Sun' WHEN 1 THEN 'Mon' WHEN 2 THEN 'Tue' WHEN 3 THEN 'Wed'
         WHEN 4 THEN 'Thu' WHEN 5 THEN 'Fri' ELSE 'Sat' END AS weekday,
       CAST(strftime('%w', invoice_ts) AS INT) AS weekday_num,
       CAST(strftime('%H', invoice_ts) AS INT) AS hour,
       COUNT(DISTINCT invoice)                 AS orders,
       ROUND(SUM(line_revenue), 2)             AS revenue
FROM v_sales
GROUP BY weekday, weekday_num, hour
ORDER BY weekday_num, hour;
