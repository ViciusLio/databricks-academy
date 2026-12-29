-- Lab step 6 to 11: run in the SQL editor (or a notebook) on a SQL warehouse.
-- Replace workspace.dev_sandbox_m02 with <your-catalog>.<your-schema> everywhere. Synthetic data only.
-- Not executed by the author: syntax follows the official docs linked in the module sources.

-- 1) A small managed table with a fake "email" column.
CREATE OR REPLACE TABLE workspace.dev_sandbox_m02.customers AS
SELECT * FROM VALUES
  (1, 'Ada Example',   'ada@example.test'),
  (2, 'Grace Sample',  'grace@example.test'),
  (3, 'Linus Mockup',  'linus@example.test')
AS t(customer_id, name, email);

-- 2) A mask function: members of the group see the real value, everyone else a placeholder.
--    Create the account group 'pii_readers' first (or change the name below).
CREATE OR REPLACE FUNCTION workspace.dev_sandbox_m02.email_mask(email STRING)
RETURN CASE WHEN is_account_group_member('pii_readers') THEN email ELSE '***@***' END;

-- 3) Attach it to the column.
ALTER TABLE workspace.dev_sandbox_m02.customers
  ALTER COLUMN email SET MASK workspace.dev_sandbox_m02.email_mask;

-- 4) Check what you see.
SELECT * FROM workspace.dev_sandbox_m02.customers;

-- 5) Tag the column (a free-form tag; governed tags need a tag policy).
ALTER TABLE workspace.dev_sandbox_m02.customers ALTER COLUMN email SET TAGS ('pii' = 'email');

-- 6) Inspect ownership and grants.
DESCRIBE TABLE EXTENDED workspace.dev_sandbox_m02.customers;
SHOW GRANTS ON SCHEMA workspace.dev_sandbox_m02;

-- 7) Cleanup order matters: remove the mask BEFORE dropping the function.
ALTER TABLE workspace.dev_sandbox_m02.customers ALTER COLUMN email DROP MASK;
DROP FUNCTION workspace.dev_sandbox_m02.email_mask;
