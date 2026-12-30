-- 1. Add up the items and payments separately. One order can have several of each.
CREATE VIEW basket AS
SELECT order_id, SUM(price) AS goods, SUM(freight_value) AS shipping, COUNT(*) AS units
FROM order_items
GROUP BY order_id;

CREATE VIEW payments AS
SELECT order_id, SUM(payment_value) AS paid
FROM order_payments
GROUP BY order_id;

-- 2. Number each order's reviews, starting with the latest answer.
CREATE VIEW ranked_reviews AS
SELECT order_id, review_score,
       ROW_NUMBER() OVER (
           PARTITION BY order_id
           ORDER BY review_answer_timestamp DESC, review_id DESC, rowid DESC
       ) AS seq
FROM order_reviews;

-- 3. Keep one row per order. A missing review should not remove a sale.
CREATE TABLE fact AS
SELECT o.order_id,
       SUBSTR(order_purchase_timestamp, 1, 7) AS month,
       customer_state AS state,
       order_status AS status,
       goods, shipping, units, paid,
       paid - goods - shipping AS delta,
       CAST(
           JULIANDAY(DATE(order_delivered_customer_date))
           - JULIANDAY(DATE(order_estimated_delivery_date)) AS INTEGER
       ) AS days_late,
       review_score AS score
FROM orders o
LEFT JOIN customers USING (customer_id)
LEFT JOIN basket USING (order_id)
LEFT JOIN payments USING (order_id)
LEFT JOIN ranked_reviews r ON o.order_id = r.order_id AND r.seq = 1;

CREATE UNIQUE INDEX unique_order ON fact(order_id);

-- 4. A delivery on the promised date counts as on time.
CREATE VIEW eligible AS
SELECT *, days_late > 0 AS late
FROM fact
WHERE month BETWEEN '2017-01' AND '2018-08'
  AND status = 'delivered'
  AND goods IS NOT NULL
  AND days_late IS NOT NULL
  AND state IS NOT NULL;

-- 5. Store counts so the dashboard can recompute rates after filtering.
CREATE TABLE monthly AS
SELECT month || '-01' AS period, state,
       COUNT(*) AS orders,
       SUM(units) AS units,
       ROUND(SUM(goods) / 100.0, 2) AS gmv,
       ROUND(SUM(shipping) / 100.0, 2) AS freight,
       SUM(late) AS late_orders,
       ROUND(SUM(late * goods) / 100.0, 2) AS late_gmv,
       SUM(late AND score IS NOT NULL) AS late_reviews,
       SUM(CASE WHEN late AND score <= 2 THEN 1 ELSE 0 END) AS late_low,
       SUM(NOT late AND score IS NOT NULL) AS ontime_reviews,
       SUM(CASE WHEN NOT late AND score <= 2 THEN 1 ELSE 0 END) AS ontime_low,
       SUM(paid IS NULL) AS missing_payments,
       SUM(CASE WHEN ABS(delta) > 1 THEN 1 ELSE 0 END) AS exceptions,
       ROUND(SUM(CASE WHEN ABS(delta) > 1 THEN ABS(delta) ELSE 0 END) / 100.0, 2) AS abs_gap
FROM eligible
GROUP BY month, state
ORDER BY month, state;

-- 6. Compare reviews from the same state and month.
CREATE VIEW matched AS
SELECT *, 1.0 * late_low / late_reviews - 1.0 * ontime_low / ontime_reviews AS gap
FROM monthly
WHERE late_reviews >= 5 AND ontime_reviews >= 5;

-- 7. Use all states for the average, then rank states with at least 500 orders.
CREATE VIEW priority AS
WITH summary AS (
    SELECT state, SUM(orders) AS orders, SUM(late_orders) AS delayed,
           SUM(late_gmv) AS exposure
    FROM monthly
    GROUP BY state
), benchmark AS (
    SELECT 1.0 * SUM(delayed) / SUM(orders) AS rate FROM summary
)
SELECT state, orders, delayed,
       ROUND(100.0 * delayed / orders, 2) AS late_pct,
       ROUND(exposure, 2) AS late_gmv,
       ROUND(100 * rate, 2) AS benchmark_pct,
       ROUND(MAX(0, delayed - orders * rate), 1) AS excess_orders
FROM summary CROSS JOIN benchmark
WHERE orders >= 500
ORDER BY excess_orders DESC, delayed DESC;
