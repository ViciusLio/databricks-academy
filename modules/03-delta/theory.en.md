# Theory recap: Delta Lake, the table lifecycle

Every claim is followed by its official page. Docs read on 2026-12-22; pages carry "last updated" dates in December 2026, so re-check before quoting numbers.

## Key concepts
- **Delta Lake** is the storage layer for lakehouse tables on Databricks: Parquet data files plus a file-based transaction log (ACID, scalable metadata). It is the default table format. [docs](https://docs.databricks.com/aws/en/delta/)
- **Versions and log.** Each write creates a new table version. Versions are JSON files in the log directory, aggregated into Parquet checkpoints; you do not control checkpoint frequency. [docs](https://docs.databricks.com/aws/en/delta/history)
- **Isolation.** Reads use snapshot isolation. The default write level is WriteSerializable; Serializable is the strongest and is set with `delta.isolationLevel`. [docs](https://docs.databricks.com/aws/en/optimizations/isolation/isolation-levels)
- **Managed tables** (Unity Catalog) are the default and recommended table type; `CREATE TABLE` without `USING` makes Delta. After `DROP TABLE` they are recoverable for 7 days by default, then an asynchronous purge deletes the files. `UNDROP TABLE` can recover dropped managed and external tables. [docs](https://docs.databricks.com/aws/en/tables/managed)
- **Liquid clustering** replaces partitioning and `ZORDER`, is GA for Delta tables on Databricks Runtime 15.4 LTS and above, allows up to four keys, and is recommended for all new tables. [docs](https://docs.databricks.com/aws/en/tables/clustering)
- **MERGE** upserts in one atomic commit with `WHEN MATCHED`, `WHEN NOT MATCHED` and `WHEN NOT MATCHED BY SOURCE`. [docs](https://docs.databricks.com/aws/en/delta/merge)
- **Time travel**: `VERSION AS OF`, `TIMESTAMP AS OF`, `@v<n>`; `RESTORE TABLE ... TO VERSION AS OF` (needs MODIFY). History is kept 30 days by default (`delta.logRetentionDuration`), data files 7 days (`delta.deletedFileRetentionDuration`). [docs](https://docs.databricks.com/aws/en/delta/history)
- **OPTIMIZE** rewrites files (on a clustered table, by clustering keys); **VACUUM** removes unused files, default threshold 7 days. [OPTIMIZE](https://docs.databricks.com/aws/en/tables/operations/optimize), [VACUUM](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- **Predictive optimization** automatically runs OPTIMIZE, VACUUM and ANALYZE on Unity Catalog managed tables and is enabled by default. [docs](https://docs.databricks.com/aws/en/optimizations/predictive-optimization)

## Best practices
- Create new tables as managed tables with `CLUSTER BY`; choose keys from the columns you filter on most. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Do not partition below 1 TB; between 1 TB and 100 TB use liquid clustering; if you partition anyway, at least 1 GB per partition. [partitions](https://docs.databricks.com/aws/en/tables/partitions)
- Let predictive optimization run maintenance; remove your own scheduled OPTIMIZE jobs. Without it, the docs recommend running OPTIMIZE frequently, and note that OPTIMIZE does not remove old files, VACUUM does. [best practices](https://docs.databricks.com/aws/en/delta/best-practices), [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Keep VACUUM retention at 7 days or more; preview with `VACUUM table DRY RUN`. [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- For time travel beyond 7 days, raise both retention properties; the docs advise using only the past 7 days otherwise. [history](https://docs.databricks.com/aws/en/delta/history)
- Deduplicate the MERGE source: "only a single row from the source table can match a given row in the target table". [merge](https://docs.databricks.com/aws/en/delta/merge)
- Enable schema evolution per statement (`MERGE WITH SCHEMA EVOLUTION`, `mergeSchema`), not with the global Spark setting, which the docs do not recommend for production. [update-schema](https://docs.databricks.com/aws/en/delta/update-schema)
- Want to know what predictive optimization did? Query `system.storage.predictive_optimization_operations_history`. [docs](https://docs.databricks.com/aws/en/optimizations/predictive-optimization)

## Common pitfalls
- Shortening the VACUUM retention: time travel and RESTORE to older versions stop working; the safety check can be disabled, so do not. [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- `CLUSTER BY` together with partitioning or `ZORDER`: not compatible. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- A clustered table uses Delta writer version 7 and reader version 3, and you cannot downgrade the protocol: check your readers before converting. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Schema updates conflict with all concurrent writes and terminate streams reading the table. [update-schema](https://docs.databricks.com/aws/en/delta/update-schema)
- Deletion vectors: whether new tables get them depends on a workspace setting whose default varies by region. Deleted-row data needs `REORG TABLE ... APPLY (PURGE)` before VACUUM removes it. [deletion vectors](https://docs.databricks.com/aws/en/delta/deletion-vectors), [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- The configurable drop-recovery period (0 hours, or 7 to 30 days) is Public Preview; do not rely on it as GA. [managed tables](https://docs.databricks.com/aws/en/tables/managed)
- Free Edition: the limits page lists serverless-only compute and does not mention Delta, managed tables, OPTIMIZE, VACUUM or predictive optimization. We could not confirm them there (UNVERIFIED). [limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- Not taught as fact because we could not verify them: the syntax of `UNDROP TABLE` (the command exists per the managed-tables page; its reference page was not read), a literal `CLUSTER BY AUTO`, `ZORDER BY` syntax.

## Quiz (5 questions, answers at the bottom)
1. What two parts make up a Delta table, and which one tells readers which files belong to a version?
2. A colleague ran `VACUUM orders` with defaults an hour ago. Can you still `RESTORE` to the version from 3 days ago?
3. You create a table with `CLUSTER BY (order_date)`. Can you also add `PARTITIONED BY (country)`?
4. A MERGE fails and the source has two rows with the same key. What is the fix?
5. Your catalog has predictive optimization enabled. Which tables does it cover, and what should you do with your nightly OPTIMIZE job?

**Answers.**
1. Parquet data files and the transaction log; the log. [delta](https://docs.databricks.com/aws/en/delta/)
2. Usually yes: the default threshold is 7 days, so files needed for a 3-day-old version are still there (unless someone changed the retention). [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum), [history](https://docs.databricks.com/aws/en/delta/history)
3. No: clustering is not compatible with partitioning or ZORDER. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
4. Deduplicate the source so one source row matches each target row. [merge](https://docs.databricks.com/aws/en/delta/merge)
5. Unity Catalog managed tables only; the docs advise disabling scheduled OPTIMIZE jobs when you use it. [predictive optimization](https://docs.databricks.com/aws/en/optimizations/predictive-optimization), [clustering](https://docs.databricks.com/aws/en/tables/clustering)

## Official sources
- https://docs.databricks.com/aws/en/delta/
- https://docs.databricks.com/aws/en/delta/history
- https://docs.databricks.com/aws/en/delta/merge
- https://docs.databricks.com/aws/en/delta/update-schema
- https://docs.databricks.com/aws/en/delta/best-practices
- https://docs.databricks.com/aws/en/delta/deletion-vectors
- https://docs.databricks.com/aws/en/tables/managed
- https://docs.databricks.com/aws/en/tables/clustering
- https://docs.databricks.com/aws/en/tables/partitions
- https://docs.databricks.com/aws/en/tables/operations/optimize
- https://docs.databricks.com/aws/en/tables/operations/vacuum
- https://docs.databricks.com/aws/en/optimizations/predictive-optimization
- https://docs.databricks.com/aws/en/optimizations/isolation/isolation-levels
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
