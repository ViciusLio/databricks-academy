-- Run in the SQL editor. Needs SELECT on system.billing.usage (account admins have it by default; others must be granted).
-- Records are typically available within 12 hours, so a run from this morning may not show yet.
-- Page: https://docs.databricks.com/aws/en/admin/system-tables/billing

-- Q1: usage per SKU in the last 7 days. SUM handles RETRACTION/RESTATEMENT correction rows.
SELECT sku_name, usage_unit, SUM(usage_quantity) AS quantity
FROM system.billing.usage
WHERE usage_date >= date_sub(current_date(), 7)
GROUP BY sku_name, usage_unit
HAVING SUM(usage_quantity) != 0
ORDER BY quantity DESC;

-- Q2: usage by day for a cost_center tag. Rows appear only where that tag reaches billing: custom tags on classic compute,
-- or tags of a serverless usage policy. Whether the job-level `tags` key reaches custom_tags is NOT confirmed in the docs: check the result.
SELECT usage_date, custom_tags['cost_center'] AS cost_center, SUM(usage_quantity) AS quantity
FROM system.billing.usage
WHERE custom_tags['cost_center'] LIKE 'datadevilangel-%'
GROUP BY usage_date, custom_tags['cost_center']
ORDER BY usage_date;

-- Q3: usage per job id (job_id is a field inside usage_metadata; set only for serverless jobs and jobs compute).
SELECT usage_metadata.job_id, usage_date, SUM(usage_quantity) AS quantity
FROM system.billing.usage
WHERE usage_metadata.job_id IS NOT NULL
GROUP BY usage_metadata.job_id, usage_date
HAVING SUM(usage_quantity) != 0
ORDER BY usage_date DESC;
