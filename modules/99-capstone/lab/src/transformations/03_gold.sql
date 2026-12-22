-- GOLD: business-ready tables, a small star (one dimension, one fact) and two aggregates for dashboards.
-- Materialized views: precomputed results the pipeline keeps up to date.

CREATE OR REFRESH MATERIALIZED VIEW gold_dim_customer
COMMENT 'One row per customer, current city (dimension)'
AS SELECT customer_id, name, city
FROM silver_customers_history
WHERE __END_AT IS NULL;

CREATE OR REFRESH MATERIALIZED VIEW gold_fact_orders
COMMENT 'One row per order with the amount computed (fact)'
AS SELECT
  order_id,
  customer_id,
  order_date,
  product,
  quantity,
  quantity * unit_price AS amount,
  status
FROM silver_orders;

CREATE OR REFRESH MATERIALIZED VIEW gold_daily_revenue
COMMENT 'Revenue and order count per day, cancelled orders excluded'
AS SELECT
  order_date,
  count(*) AS orders,
  sum(amount) AS revenue
FROM gold_fact_orders
WHERE status <> 'cancelled'
GROUP BY order_date;

CREATE OR REFRESH MATERIALIZED VIEW gold_revenue_by_city
COMMENT 'Revenue per customer city today, cancelled orders excluded'
AS SELECT
  d.city,
  count(*) AS orders,
  sum(f.amount) AS revenue
FROM gold_fact_orders f
JOIN gold_dim_customer d ON f.customer_id = d.customer_id
WHERE f.status <> 'cancelled'
GROUP BY d.city;
