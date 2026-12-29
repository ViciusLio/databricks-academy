-- GOLD: business-ready data products, shared by domain (see docs/NAMING_STANDARD.md).
--   gold_shared: the customer dimension (the same for every domain)
--   gold_sales:  the order fact and two aggregates for dashboards
-- Table names carry the source prefix `dda_` (see 01_bronze.sql).
-- Materialized views: precomputed results the pipeline keeps up to date.
-- Column comments and tags are added after the update by src/apply_governance.py (the job task `apply_governance`).

CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_shared_schema || '.dda_customer')
COMMENT 'One row per customer with the current city (dimension). Does not include past cities'
AS SELECT customer_id, name, city
FROM IDENTIFIER(:silver_schema || '.dda_customer_history')
WHERE __END_AT IS NULL;

CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_sales_schema || '.dda_order_fact')
COMMENT 'One row per order with the amount computed (fact). Cancelled orders are kept, with status cancelled'
AS SELECT
  order_id,
  customer_id,
  order_date,
  product,
  quantity,
  quantity * unit_price AS amount,
  status
FROM IDENTIFIER(:silver_schema || '.dda_order');

CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_sales_schema || '.dda_daily_revenue')
COMMENT 'Revenue and order count per day, cancelled orders excluded'
AS SELECT
  order_date,
  count(*) AS orders,
  sum(amount) AS revenue
FROM IDENTIFIER(:gold_sales_schema || '.dda_order_fact')
WHERE status <> 'cancelled'
GROUP BY order_date;

CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_sales_schema || '.dda_revenue_by_city')
COMMENT 'Revenue per customer city today, cancelled orders excluded'
AS SELECT
  d.city,
  count(*) AS orders,
  sum(f.amount) AS revenue
FROM IDENTIFIER(:gold_sales_schema || '.dda_order_fact') f
JOIN IDENTIFIER(:gold_shared_schema || '.dda_customer') d ON f.customer_id = d.customer_id
WHERE f.status <> 'cancelled'
GROUP BY d.city;
