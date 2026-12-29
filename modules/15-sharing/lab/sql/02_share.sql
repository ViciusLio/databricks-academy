-- Step: share the table. Replace <catalog>, <schema> (`dev_gold_sales` in dev, `gold_sales` in prod). Needs CREATE SHARE on the metastore.
-- Syntax from the create-share, create-recipient and grant-access pages. Run on a personal Free Edition workspace on 2026-12-29 (log row 35):
-- CREATE SHARE, ADD TABLE, CREATE RECIPIENT (with the id of the SAME metastore) and GRANT worked. ADD TABLE first failed with
-- PERMISSION_DENIED until the user was granted USE CATALOG on the catalog and USE SCHEMA on the schema:
--   GRANT USE_CATALOG ON CATALOG <catalog> TO `<you>`;   GRANT USE_SCHEMA ON SCHEMA <catalog>.<schema> TO `<you>`;
-- The underscore form (USE_CATALOG, USE_SCHEMA) is the one that was accepted; the privileges reference spells it with a space (USE CATALOG).
-- A real partner (another metastore) was NOT tried.

CREATE SHARE IF NOT EXISTS orders_gold_share COMMENT "Gold orders, synthetic";

-- AS gives the table a fixed share name, so the recipient sees gold_sales.store_order whatever the dev prefix is
-- (ALTER SHARE page: the name can be qualified with a schema name).
ALTER SHARE orders_gold_share ADD TABLE <catalog>.<schema>.store_order AS gold_sales.store_order;

-- Recipient of type Databricks-to-Databricks. <sharing-identifier> comes from the recipient (cloud:region:uuid),
-- who finds it with: SELECT CURRENT_METASTORE();
CREATE RECIPIENT IF NOT EXISTS partner_team USING ID '<sharing-identifier>';

GRANT SELECT ON SHARE orders_gold_share TO RECIPIENT partner_team;

-- Take it away again:
-- REVOKE SELECT ON SHARE orders_gold_share FROM RECIPIENT partner_team;
-- DROP SHARE IF EXISTS orders_gold_share;
-- DROP RECIPIENT IF EXISTS partner_team;
