-- Step: document the data product. Replace <catalog> and <schema> (`dev_gold_sales` in dev, `gold_sales` in prod). Run in the SQL editor.
-- Syntax: comments and tags pages (see sources.yml). Run on a personal Free Edition workspace on 2026-12-29: every statement succeeded,
-- including the certified tag (docs/LAB_TEST_LOG.md, row 35).

-- Add or change a column comment (ALTER TABLE ... ALTER COLUMN ... COMMENT).
ALTER TABLE <catalog>.<schema>.store_order ALTER COLUMN city COMMENT 'City of the store that sold the order (synthetic).';

-- Plain tags (need APPLY TAG, USE SCHEMA, USE CATALOG, or ownership). Keys must avoid . , - = / :
-- The four names are the PROPOSED ones of docs/NAMING_STANDARD.md (open decision). SET TAG raises an error if the key already exists on the table:
-- on a rerun, remove it first with UNSET TAG ON TABLE <catalog>.<schema>.store_order `domain`;  (and so on).
SET TAG ON TABLE <catalog>.<schema>.store_order `domain` = `sales`;
SET TAG ON TABLE <catalog>.<schema>.store_order `owner` = `academy_team`;
SET TAG ON TABLE <catalog>.<schema>.store_order `classification` = `internal`;
SET TAG ON TABLE <catalog>.<schema>.store_order `pii` = `false`;

-- Certified status: needs ASSIGN on the governed tag system.certification_status. If you lack it, the statement fails: that is a result too.
SET TAG ON TABLE <catalog>.<schema>.store_order `system.certification_status` = `certified`;
