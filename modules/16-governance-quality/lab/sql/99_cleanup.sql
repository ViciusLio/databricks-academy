-- Cleanup, in this order. NOT executed by the author.
-- The policy and the tag are not bundle resources, so `bundle destroy` will not remove them.
DROP POLICY mask_lab_email ON SCHEMA <catalog>.gov_lab_dev;
-- Removing the policy first: deleting a governed tag that a policy references makes queries in its scope fail (docs warning).
DROP GOVERNED TAG gov_lab_pii;
DROP FUNCTION <catalog>.gov_lab_dev.mask_text;
DROP TABLE <catalog>.gov_lab_dev.customers_by_country;
DROP TABLE <catalog>.gov_lab_dev.customers;
-- then: databricks bundle destroy -t dev --profile <your-profile>
