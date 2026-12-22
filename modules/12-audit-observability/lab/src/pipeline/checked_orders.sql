-- Pipeline source (SQL). Synthetic orders built with range(): no input files needed.
-- Some rows are wrong on purpose: store_id is NULL every 10th row, amount is <= 0 every 7th row.
-- Expectations: warn keeps the row, DROP ROW removes it, FAIL UPDATE stops the update (not used here).
CREATE OR REFRESH MATERIALIZED VIEW orders_checked (
  CONSTRAINT has_store EXPECT (store_id IS NOT NULL),
  CONSTRAINT amount_positive EXPECT (amount > 0) ON VIOLATION DROP ROW
)
AS SELECT
  id AS order_id,
  CASE WHEN id % 10 = 0 THEN NULL ELSE CONCAT('store_', CAST(id % 5 AS STRING)) END AS store_id,
  CASE WHEN id % 7 = 0 THEN -1.0 ELSE ROUND(8 + (id % 13) * 1.5, 2) END AS amount
FROM range(1, 201);
