-- Step (on the RECIPIENT's workspace): mount the share as a catalog. Needs CREATE CATALOG and USE PROVIDER, or metastore admin.
-- Syntax from the read-data-databricks page. NOT executed: it needs a second metastore. With one metastore SHOW PROVIDERS was empty
-- (2026-12-29, log row 35), so there is no provider to mount.
CREATE CATALOG IF NOT EXISTS partner_orders USING SHARE <provider-name>.orders_gold_share;
SELECT city, COUNT(*) AS orders FROM partner_orders.gold_sales.store_order GROUP BY city;
