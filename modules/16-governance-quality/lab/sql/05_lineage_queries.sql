-- Step 5: lineage for impact analysis. NOT executed by the author.
-- Make a downstream table so there is something to see (the lineage graph is also in Catalog Explorer, tab Lineage).
CREATE OR REPLACE TABLE <catalog>.gov_lab_dev.customers_by_country AS
SELECT country, COUNT(*) AS n FROM <catalog>.gov_lab_dev.customers GROUP BY country;

-- Who reads customers? Lineage system table (columns per the system tables page; rolling 395 days by default).
-- The docs page does not state which privileges are needed to query system tables: if it fails, ask your admin.
SELECT target_table_full_name, event_time
FROM system.access.table_lineage
WHERE source_table_full_name = '<catalog>.gov_lab_dev.customers'
ORDER BY event_time DESC;
