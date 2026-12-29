-- Step: share the table. Replace <catalog>, <schema>. Needs CREATE SHARE on the metastore.
-- Syntax from the create-share, create-recipient and grant-access pages. Not executed by the author.

CREATE SHARE IF NOT EXISTS orders_gold_share COMMENT "Gold orders, synthetic";

ALTER SHARE orders_gold_share ADD TABLE <catalog>.<schema>.gold_orders;

-- Recipient of type Databricks-to-Databricks. <sharing-identifier> comes from the recipient (cloud:region:uuid),
-- who finds it with: SELECT CURRENT_METASTORE();
CREATE RECIPIENT IF NOT EXISTS partner_team USING ID '<sharing-identifier>';

GRANT SELECT ON SHARE orders_gold_share TO RECIPIENT partner_team;

-- Take it away again:
-- REVOKE SELECT ON SHARE orders_gold_share FROM RECIPIENT partner_team;
-- DROP SHARE IF EXISTS orders_gold_share;
-- DROP RECIPIENT IF EXISTS partner_team;
