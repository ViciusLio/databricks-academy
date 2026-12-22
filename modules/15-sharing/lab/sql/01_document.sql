-- Step: document the data product. Replace <catalog> and <schema>. Run in the SQL editor.
-- Syntax: comments and tags pages (see sources.yml). Not executed by the author.

-- Add or change a column comment (ALTER TABLE ... ALTER COLUMN ... COMMENT).
ALTER TABLE <catalog>.<schema>.gold_orders ALTER COLUMN city COMMENT 'City of the store that sold the order (synthetic).';

-- A plain tag (needs APPLY TAG, USE SCHEMA, USE CATALOG, or ownership). Keys must avoid . , - = / :
SET TAG ON TABLE <catalog>.<schema>.gold_orders `data_owner` = `sales_team`;

-- Certified status: needs ASSIGN on the governed tag system.certification_status. If you lack it, the statement fails: that is a result too.
SET TAG ON TABLE <catalog>.<schema>.gold_orders `system.certification_status` = `certified`;
