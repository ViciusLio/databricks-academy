-- Step 3: one ABAC column-mask policy on the governed tag, instead of a per-table mask (compare module 02).
-- Shape copied from the docs' CREATE POLICY examples (column mask body). NOT executed by the author.
-- Needs: MANAGE or ownership on the schema, EXECUTE on the function, Databricks Runtime 16.4+ or serverless.
-- Replace <catalog>. `pii_readers` is an account group you may need to create (or change the name).

CREATE OR REPLACE FUNCTION <catalog>.gov_lab_dev.mask_text(val STRING) RETURNS STRING
  RETURN '***';

CREATE OR REPLACE POLICY mask_lab_email
ON SCHEMA <catalog>.gov_lab_dev
COMMENT 'Lab: mask columns tagged gov_lab_pii=email for everybody except pii_readers'
COLUMN MASK <catalog>.gov_lab_dev.mask_text
TO `account users` EXCEPT `pii_readers`
FOR TABLES
MATCH COLUMNS has_tag_value('gov_lab_pii', 'email') AS em
ON COLUMN em;

-- Read as someone outside pii_readers: expected '***'. Then as a member: the real address.
SELECT customer_id, email FROM <catalog>.gov_lab_dev.customers;

-- Inspect (docs list SHOW POLICIES and DESCRIBE POLICY; EFFECTIVE includes policies from parent scopes).
SHOW POLICIES ON SCHEMA <catalog>.gov_lab_dev;
