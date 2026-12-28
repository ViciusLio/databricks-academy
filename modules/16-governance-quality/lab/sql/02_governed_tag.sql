-- Step 2: a governed tag (account level). Needs the CREATE permission on governed tags (account admins have it by default).
-- Syntax copied from the "Create and manage governed tags" page pattern (CREATE GOVERNED TAG ... VALUES (...)). NOT executed by the author.
-- A governed tag is account-wide and the bundle does not manage it: remember to drop it in the cleanup step.

CREATE GOVERNED TAG gov_lab_pii DESCRIPTION 'Lab only: kind of personal data in a column' VALUES ('email', 'none');

-- Tag the column. Docs: owner, or APPLY TAG + USE SCHEMA + USE CATALOG; a governed tag also needs ASSIGN on it
-- (the creator gets MANAGE; ask for ASSIGN if the statement fails: that is a result too).
-- ALTER form: documented for Databricks Runtime 13.3 and above.
ALTER TABLE <catalog>.gov_lab_dev.customers ALTER COLUMN email SET TAGS ('gov_lab_pii' = 'email');

-- Read the tag back. The tags page lists INFORMATION_SCHEMA.COLUMN_TAGS; the column names used below are UNVERIFIED, check the page.
SELECT * FROM <catalog>.information_schema.column_tags WHERE schema_name = 'gov_lab_dev';
