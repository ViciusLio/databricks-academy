-- Step 4: certification and discovery. NOT executed by the author.
-- Needs ASSIGN on the system governed tag system.certification_status, plus APPLY TAG, USE SCHEMA, USE CATALOG (or ownership).
-- Statement shape is the docs' own example (SET TAG ON TABLE ... `system.certification_status` = `certified`).

SET TAG ON TABLE <catalog>.gov_lab_dev.customers `system.certification_status` = `certified`;

-- Then, in the workspace search bar, try:   certificationStatus:certified   or   type:table certificationStatus:certified
-- (the docs say updates can take a few minutes to appear).

-- Deprecate it again (the only two values are certified and deprecated):
SET TAG ON TABLE <catalog>.gov_lab_dev.customers `system.certification_status` = `deprecated`;
