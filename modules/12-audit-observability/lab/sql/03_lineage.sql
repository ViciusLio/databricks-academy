-- Where does a column come from? Replace the target table. Lineage is a subset of read/write events.
SELECT DISTINCT source_table_full_name, source_column_name, target_column_name, entity_type, event_time
FROM system.access.column_lineage
WHERE target_table_full_name = '<catalog>.<schema>.orders_checked'
ORDER BY event_time DESC
LIMIT 50;
