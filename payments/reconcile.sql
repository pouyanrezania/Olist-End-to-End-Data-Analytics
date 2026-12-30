-- Summing each side before joining prevents duplicate payment totals.
CREATE TEMP TABLE balances ON COMMIT DROP AS
WITH bills AS (
    SELECT order_id, SUM(price) AS merchandise, SUM(freight) AS shipping
    FROM items GROUP BY order_id
), receipts AS (
    SELECT order_id, SUM(amount) AS paid
    FROM payments GROUP BY order_id
)
SELECT order_id, purchased::date AS purchase_date, status,
       delivered IS NOT NULL AND promised IS NOT NULL AS dates_complete,
       merchandise, shipping, paid, paid - merchandise - shipping AS gap
FROM orders
LEFT JOIN bills USING (order_id)
LEFT JOIN receipts USING (order_id);

CREATE SCHEMA IF NOT EXISTS olist_demo;

CREATE TABLE IF NOT EXISTS olist_demo.ledger (
    order_id integer PRIMARY KEY,
    purchase_date date NOT NULL,
    merchandise bigint NOT NULL,
    shipping bigint NOT NULL,
    paid bigint,
    gap bigint,
    outcome text NOT NULL
);

-- Replace only this project's snapshot, inside the transaction.
DELETE FROM olist_demo.ledger;
INSERT INTO olist_demo.ledger
SELECT order_id, purchase_date, merchandise, shipping, paid, gap,
       CASE WHEN paid IS NULL THEN 'missing payment'
            WHEN abs(gap) <= 1 THEN 'matched'
            WHEN gap > 0 THEN 'above invoice'
            ELSE 'below invoice' END
FROM balances
WHERE status = 'delivered' AND dates_complete
  AND purchase_date BETWEEN DATE '2017-01-01' AND DATE '2018-08-31'
  AND merchandise IS NOT NULL;

CREATE OR REPLACE VIEW olist_demo.review_queue AS
SELECT order_id, purchase_date, outcome, gap,
       ROW_NUMBER() OVER (ORDER BY ABS(gap) DESC NULLS FIRST, order_id) AS review_rank
FROM olist_demo.ledger
WHERE outcome <> 'matched';

CREATE OR REPLACE VIEW olist_demo.monthly AS
SELECT DATE_TRUNC('month',purchase_date)::date AS month,
       COUNT(*) AS orders,
       COUNT(*) FILTER (WHERE outcome = 'above invoice') AS above,
       COUNT(*) FILTER (WHERE outcome = 'below invoice') AS below,
       COUNT(*) FILTER (WHERE paid IS NULL) AS missing,
       COALESCE(SUM(ABS(gap)) FILTER (WHERE ABS(gap)>1),0) / 100.0 AS absolute_gap_brl
FROM olist_demo.ledger GROUP BY 1;
