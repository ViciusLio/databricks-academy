-- Lab step 6 to 11: run in the SQL editor (or a notebook) on a SQL warehouse.
-- Replace main.uc_lab_dev with <your-catalog>.<your-schema> everywhere. Synthetic data only.
-- Not executed by the author: syntax follows the official docs linked in the module sources.

-- 1) A small managed table with a fake "email" column.
CREATE OR REPLACE TABLE main.uc_lab_dev.customers AS
SELECT * FROM VALUES
  (1, 'Ada Example',   'ada@example.test'),
  (2, 'Grace Sample',  'grace@example.test'),
  (3, 'Linus Mockup',  'linus@example.test')
AS t(customer_id, name, email);

-- 2) A mask function: members of the group see the real value, everyone else a placeholder.
--    Create the account group 'pii_readers' first (or change the name below).
CREATE OR REPLACE FUNCTION main.uc_lab_dev.email_mask(email STRING)
RETURN CASE WHEN is_account_group_member('pii_readers') THEN email ELSE '***@***' END;

-- 3) Attach it to the column.
ALTER TABLE main.uc_lab_dev.customers
  ALTER COLUMN email SET MASK main.uc_lab_dev.email_mask;

-- 4) Check what you see.
SELECT * FROM main.uc_lab_dev.customers;

-- 5) Tag the column (a free-form tag; governed tags need a tag policy).
ALTER TABLE main.uc_lab_dev.customers ALTER COLUMN email SET TAGS ('pii' = 'email');

-- 6) Inspect ownership and grants.
DESCRIBE TABLE EXTENDED main.uc_lab_dev.customers;
SHOW GRANTS ON SCHEMA main.uc_lab_dev;

-- 7) Cleanup order matters: remove the mask BEFORE dropping the function.
ALTER TABLE main.uc_lab_dev.customers ALTER COLUMN email DROP MASK;
DROP FUNCTION main.uc_lab_dev.email_mask;
