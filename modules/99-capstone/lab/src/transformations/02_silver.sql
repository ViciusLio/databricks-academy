-- SILVER: validated, typed, de-duplicated, current. Schema `silver`, business names (singular, snake_case) with the source prefix `dda_`.
-- Built from bronze, never straight from ingestion.
-- Column comments and tags are added after the update by src/apply_governance.py (the job task `apply_governance`).

-- Step 1. Cast the strings and check quality. try_cast returns NULL instead of failing on a bad value.
-- Expectations drop the bad rows and count them (see the pipeline UI, "Tables" tab).
-- DELETE events carry only the key, so the checks let them through.
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.dda_order_event_checked') (
  CONSTRAINT quantity_positive EXPECT (op = 'DELETE' OR quantity > 0) ON VIOLATION DROP ROW,
  CONSTRAINT customer_present EXPECT (op = 'DELETE' OR customer_id IS NOT NULL) ON VIOLATION DROP ROW
)
COMMENT 'Typed order change events that passed the quality checks (technical step before the current state)'
AS SELECT
  order_id,
  customer_id,
  product,
  try_cast(quantity AS INT) AS quantity,
  try_cast(unit_price AS DECIMAL(10, 2)) AS unit_price,
  status,
  try_cast(order_date AS DATE) AS order_date,
  op,
  try_cast(seq AS BIGINT) AS seq
FROM STREAM(IDENTIFIER(:bronze_schema || '.dda_orders'));

-- Step 2. Keep the rejected rows somewhere you can look at them (quarantine pattern):
-- the same rule, inverted. coalesce makes a NULL check result count as "rejected", so no row is lost silently.
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.dda_order_rejected')
COMMENT 'Order events rejected by the quality checks, kept for inspection'
AS SELECT *
FROM STREAM(IDENTIFIER(:bronze_schema || '.dda_orders'))
WHERE NOT coalesce(
  op = 'DELETE' OR (try_cast(quantity AS INT) > 0 AND customer_id IS NOT NULL),
  false
);

-- Step 3. Apply the change feed. One row per order, latest sequence wins, late events are ignored,
-- DELETE events remove the row. This is SCD Type 1: only the current state is kept.
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.dda_order')
COMMENT 'Current state of every valid order, one row per order (SCD Type 1). Does not include rejected or deleted orders';

CREATE FLOW dda_order_cdc AS AUTO CDC INTO IDENTIFIER(:silver_schema || '.dda_order')
FROM STREAM(IDENTIFIER(:silver_schema || '.dda_order_event_checked'))
KEYS (order_id)
APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY seq
COLUMNS * EXCEPT (op, seq)
STORED AS SCD TYPE 1;

-- Customers keep their history: SCD Type 2 adds __START_AT and __END_AT; the current row has __END_AT = NULL.
CREATE TEMPORARY VIEW customers_typed AS
SELECT customer_id, name, city, op, try_cast(seq AS BIGINT) AS seq
FROM STREAM(IDENTIFIER(:bronze_schema || '.dda_customers'))
WHERE customer_id IS NOT NULL;

CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.dda_customer_history')
COMMENT 'Customers with full history, one row per version of a customer (SCD Type 2)';

CREATE FLOW dda_customer_cdc AS AUTO CDC INTO IDENTIFIER(:silver_schema || '.dda_customer_history')
FROM STREAM(customers_typed)
KEYS (customer_id)
APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY seq
COLUMNS * EXCEPT (op, seq)
STORED AS SCD TYPE 2;
