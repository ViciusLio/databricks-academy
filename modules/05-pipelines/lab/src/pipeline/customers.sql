-- Pipeline source (SQL). Unqualified names resolve to the pipeline's default catalog and schema.

-- AUTO CDC: keep the current state of each customer (SCD type 1). Deletes come from the feed.
CREATE OR REFRESH STREAMING TABLE customers_current;

CREATE FLOW customers_cdc_flow AS AUTO CDC INTO
  customers_current
FROM
  stream(customers_bronze)
KEYS
  (customer_id)
APPLY AS DELETE WHEN
  operation = "DELETE"
SEQUENCE BY
  seq
COLUMNS * EXCEPT
  (operation, seq, _rescued_data)
STORED AS
  SCD TYPE 1;

-- Materialized view: a batch result the pipeline keeps up to date.
CREATE OR REFRESH MATERIALIZED VIEW revenue_by_city
AS SELECT c.city, COUNT(*) AS orders, ROUND(SUM(o.amount), 2) AS revenue
FROM orders_silver o JOIN customers_current c USING (customer_id)
GROUP BY c.city;
