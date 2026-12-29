-- Step (on the RECIPIENT's workspace): mount the share as a catalog. Needs CREATE CATALOG and USE PROVIDER, or metastore admin.
-- Syntax from the read-data-databricks page. Not executed by the author.
CREATE CATALOG IF NOT EXISTS partner_orders USING SHARE <provider-name>.orders_gold_share;
SELECT city, COUNT(*) AS orders FROM partner_orders.gold_sales.store_order GROUP BY city;
