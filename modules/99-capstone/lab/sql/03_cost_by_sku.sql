-- Usage per SKU in the last 7 days (module 13). SUM nets out RETRACTION/RESTATEMENT correction rows.
-- Needs SELECT on system.billing.usage. Records are typically available within 12 hours. Not executed by the author.
SELECT sku_name, usage_unit, SUM(usage_quantity) AS quantity
FROM system.billing.usage
WHERE usage_date >= date_sub(current_date(), 7)
GROUP BY sku_name, usage_unit
HAVING SUM(usage_quantity) != 0
ORDER BY quantity DESC;
