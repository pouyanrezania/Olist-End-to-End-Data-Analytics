-- The eligible view has one row per delivered order. Amounts are in cents.
SELECT month || '-01' AS month_start,
       COUNT(*) AS orders,
       SUM(CASE WHEN delta > 1 THEN 1 ELSE 0 END) AS above,
       SUM(CASE WHEN delta < -1 THEN 1 ELSE 0 END) AS below,
       SUM(CASE WHEN paid IS NULL THEN 1 ELSE 0 END) AS missing,
       SUM(CASE WHEN ABS(delta) > 1 THEN ABS(delta) ELSE 0 END) / 100.0 AS absolute_gap_brl
FROM eligible
GROUP BY month
ORDER BY month;
