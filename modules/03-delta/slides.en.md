<!-- slide title | eyebrow: 03 - Delta Lake -->
# Delta Lake: the <span class="accent">table lifecycle</span>

Create, upsert, evolve, travel back in time, and keep a table healthy. One synthetic orders table, start to finish.

Note: About 55 minutes. Prerequisite: module 02 (Unity Catalog), because the tables live in a catalog and schema. The lab uses synthetic data only and the same bundle layout as module 09.

<!-- slide dark | eyebrow: Inferno - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_V -->
<p class="canto-verse">che ricordarsi del tempo felice<br>ne la miseria; e ciò sa ’l tuo dottore.</p>

<small>Dante, Inferno V, 122-123</small>

**Remake:** Non duole ricordare il tempo bello:<br>ogni versione è un ieri messo in salvo,<br>e con RESTORE si riapre il cancello.

<small>*Gloss (ours): It does not hurt to remember the good time: every version is a yesterday kept safe, and with RESTORE the gate opens again (as long as VACUUM has not removed the files).*</small>

Nigredo, the blackening: Delta tables and their lifecycle.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/delta/ -->
## Sara's mission

<p class="mission">Sara works at DataDevilAngel. One night a bad filter replaces the whole `orders` table with 12 rows. At 8:00 the dashboard is empty and the owner wants to know how many orders came in yesterday.</p>

<div class="joke" markdown="1">
Sara's first idea was to blame Gigi, the legacy script nobody dares touch. Gigi has an alibi: it only runs on Sundays.
</div>

Note: Invented story, fictional company and data. The joke is framing only. The rest of the module answers: how did the table get overwritten, and how do we get it back?

<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/delta/ -->
## What Delta Lake is

- Delta Lake is the storage layer under tables in a lakehouse on Databricks. It is open source.
- It "extends Parquet data files with a file-based transaction log for ACID transactions and scalable metadata handling" (docs).
- It is the default: unless you say otherwise, tables on Databricks are Delta Lake tables.
- Each write creates a new table version.

<div class="callout tip" markdown="1">
Mental model: Parquet files hold the rows, the log holds the truth about which files belong to which version.
</div>

Note: Do not go deep on protocol versions here. The log has an open protocol that other systems can read, per the docs.

<!-- slide light | eyebrow: 03 - Concept | src: https://docs.databricks.com/aws/en/delta/history, https://docs.databricks.com/aws/en/delta/ -->
## The transaction log

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Commits
Each table version is a JSON file in the log directory.
</div>
<div class="card" markdown="1">
#### Checkpoints
Versions are aggregated into Parquet checkpoint files. You do not control how often.
</div>
<div class="card" markdown="1">
#### History
`DESCRIBE HISTORY` shows the commits, newest first.
</div>
</div>

```sql
DESCRIBE HISTORY main.sales.orders;
DESCRIBE HISTORY main.sales.orders LIMIT 1;   -- last operation
```

Note: The log lives next to the data (the transaction log directory). The history page describes JSON versions and Parquet checkpoints. Everything time travel does is built on this log.

<!-- slide light | eyebrow: 04 - Concept | src: https://docs.databricks.com/aws/en/optimizations/isolation/isolation-levels -->
## ACID without the lecture

- Readers always see a consistent snapshot: reads use snapshot isolation.
- Default write isolation level is **WriteSerializable**: only writes are serializable, not reads.
- **Serializable** is the strongest level. You can set it per table:

```sql
ALTER TABLE my_table SET TBLPROPERTIES ('delta.isolationLevel' = 'Serializable');
```

- With Serializable, a later conflicting operation fails with a conflict error and you must retry it.

Note: Careful with wording. The docs say writes occur in a serial order and readers see a consistent snapshot. They do not use the phrase "optimistic concurrency" on the isolation pages, so we do not teach it as a doc claim.

<!-- slide light | eyebrow: 05 - Concept | src: https://docs.databricks.com/aws/en/tables/managed -->
## Managed tables in Unity Catalog

- Managed tables are "the default and recommended table type" for Delta Lake and Apache Iceberg. Unity Catalog manages storage and optimization.
- `CREATE TABLE` without `USING` makes a Delta table.
- `DROP TABLE` is not final: by default tables are recoverable for **7 days**, then the data files are purged.
- `UNDROP TABLE` recovers dropped managed and external tables (syntax: check the docs).

```sql
DROP TABLE IF EXISTS main.sales.orders;   -- recoverable for 7 days by default
```

Note: The docs mention the UNDROP TABLE command for recovery; we did not read its syntax page, so look it up before the demo. The configurable recovery period (0 hours, or 7 to 30 days) is labelled Public Preview: do not teach it as GA.

<!-- slide light | eyebrow: 06 - Build | src: https://docs.databricks.com/aws/en/tables/clustering -->
## Create a table with liquid clustering

```sql
CREATE TABLE orders (
  order_id INT, customer STRING, product STRING,
  amount DOUBLE, order_date DATE, status STRING
) CLUSTER BY (order_date);

CREATE TABLE orders_copy CLUSTER BY (order_date) AS SELECT * FROM orders;
```

- Up to **four** clustering keys.
- Change keys later: `ALTER TABLE orders CLUSTER BY (customer, order_date);`
- Remove clustering: `ALTER TABLE orders CLUSTER BY NONE;`
- Docs recommend liquid clustering for all new tables.

Note: In CTAS, CLUSTER BY goes after the table name, not in the SELECT. GA for Delta tables on Databricks Runtime 15.4 LTS and above. Pick keys from the columns you filter on most. The "automatic" variant needs predictive optimization; we do not teach a CLUSTER BY AUTO literal because the page does not show one.

<!-- slide light | eyebrow: 07 - Choose | src: https://docs.databricks.com/aws/en/tables/clustering, https://docs.databricks.com/aws/en/tables/partitions -->
## Clustering vs partitioning vs Z-order

| Situation (docs) | What to do |
|---|---|
| New table | Liquid clustering is recommended |
| Under 1 TB | Do not partition |
| 1 TB to 100 TB | Liquid clustering instead of partitioning |
| 100 TB or more | Partitioning might help; try clustering first |
| Per partition, if you do partition | At least 1 GB of data |

- Liquid clustering "replaces table partitioning and ZORDER". It is not compatible with them.
- Old tables: `ALTER TABLE ... REPLACE PARTITIONED BY WITH CLUSTER BY` (needs a recent runtime, check the page).

Note: Old tutorials say "partition by date, then ZORDER". For new tables the docs say otherwise today. ZORDER BY still exists for tables without liquid clustering. A clustered table uses writer version 7 and reader version 3 and you cannot downgrade the protocol, so mention that before converting shared tables.

<!-- slide light | eyebrow: 08 - Build | src: https://docs.databricks.com/aws/en/delta/merge -->
## MERGE: update and insert in one go

```sql
MERGE INTO orders AS t
USING orders_updates AS s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
WHEN NOT MATCHED BY SOURCE THEN DELETE;   -- optional: remove what the source no longer has
```

- One atomic commit: all changes or none.
- `WHEN NOT MATCHED BY SOURCE` supports UPDATE or DELETE.

Note: The BY SOURCE clause is documented for Databricks SQL and Runtime 12.2 LTS and above. Be careful with the DELETE variant on partial extracts: it deletes every target row the source does not contain.

<!-- slide light | eyebrow: 09 - Pitfall | src: https://docs.databricks.com/aws/en/delta/merge, https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-qualify -->
## MERGE pitfall: one source row per target row

- "Only a single row from the source table can match a given row in the target table."
- If two source rows match the same target row, the merge can fail.
- Fix before merging: deduplicate the source, for example keep the latest row per key.

```sql
CREATE OR REPLACE TEMP VIEW orders_updates_clean AS
SELECT * FROM orders_updates
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
```

Note: The QUALIFY snippet is ours, standard Databricks SQL, not copied from the merge page; run it before teaching it. Newer runtimes evaluate the matched condition too when deciding what counts as a duplicate; the page gives the version split.

<!-- slide light | eyebrow: 10 - Build | src: https://docs.databricks.com/aws/en/delta/update-schema, https://docs.databricks.com/aws/en/delta/merge -->
## Schema changes without drama

```sql
ALTER TABLE orders ADD COLUMNS (coupon STRING AFTER status);

MERGE WITH SCHEMA EVOLUTION INTO orders AS t
USING orders_v2 AS s ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

- Python write: `.option("mergeSchema", "true")` on an append.
- Automatic schema evolution for MERGE must be enabled manually (`WITH SCHEMA EVOLUTION`).
- Warning from the docs: schema updates conflict with all concurrent writes and stop streams reading the table.

Note: WITH SCHEMA EVOLUTION in SQL needs Databricks Runtime 15.4 LTS and above. The old global Spark setting autoMerge exists but the docs do not recommend it for production. overwriteSchema replaces schema and partitioning on overwrite: use with care.

<!-- slide light | eyebrow: 11 - Build | src: https://docs.databricks.com/aws/en/delta/history -->
## Time travel and RESTORE

```sql
SELECT * FROM orders VERSION AS OF 12;
SELECT * FROM orders TIMESTAMP AS OF '2026-12-01T08:00:00Z';
SELECT * FROM orders@v12;                      -- shorthand

RESTORE TABLE orders TO VERSION AS OF 12;      -- needs MODIFY permission
```

- Sara's fix: find the version before the bad load in `DESCRIBE HISTORY`, then `RESTORE`.
- Restoring is a new commit, so it is itself in the history.
- You cannot restore to a version whose files were removed by `VACUUM`.

<div class="joke" markdown="1">
A table without history is like a heaven with no guest list: good luck proving who got in.
</div>

Note: The docs page suggests using only the past 7 days for time travel unless you set both retention properties higher. Table history is kept 30 days by default, data files 7 days: these are different clocks.

<!-- slide light | eyebrow: 12 - Maintain | src: https://docs.databricks.com/aws/en/tables/operations/optimize, https://docs.databricks.com/aws/en/tables/operations/vacuum -->
## OPTIMIZE and VACUUM

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### OPTIMIZE
Rewrites data files. On a clustered table it groups data by the clustering keys.
`OPTIMIZE orders;`
</div>
<div class="card" markdown="1">
#### VACUUM
Removes data files no longer used, older than the threshold. Default: **7 days**.
`VACUUM orders DRY RUN;`
</div>
</div>

- `DRY RUN` shows what would go, deletes nothing.
- After VACUUM you lose time travel to older versions.
- Docs: use a retention of at least 7 days.

Note: OPTIMIZE does not remove old files, VACUUM does (best-practices page). Force reclustering with OPTIMIZE ... FULL (runtime 16.0 and above). Property delta.deletedFileRetentionDuration sets the data file retention; delta.logRetentionDuration the history (default 30 days).

<!-- slide light | eyebrow: 13 - Maintain | src: https://docs.databricks.com/aws/en/optimizations/predictive-optimization -->
## Predictive optimization: let Databricks do it

- It "automatically runs OPTIMIZE, VACUUM, and ANALYZE" and is enabled by default.
- Only for Unity Catalog **managed** tables (not external).
- Switch per catalog, schema or table:

```sql
ALTER TABLE orders DISABLE PREDICTIVE OPTIMIZATION;   -- or ENABLE / INHERIT
```

- History of what it did: `system.storage.predictive_optimization_operations_history`.
- Runs on serverless compute, billed on a serverless jobs SKU. If you use it, drop your own scheduled OPTIMIZE jobs.

Note: Prerequisites on the page: Premium plan or above and a supported region. Free Edition: the docs do not mention it (UNVERIFIED). The page also says to remove scheduled OPTIMIZE jobs when you rely on it (that sentence is on the clustering page).

<!-- slide dark | eyebrow: 14 - Lab | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Lab: Sara's table, start to finish

<div class="flow" markdown="1">
<span class="step">create</span><span class="arrow">→</span><span class="step">merge</span><span class="arrow">→</span><span class="step">evolve</span><span class="arrow">→</span><span class="step">inspect</span><span class="arrow">→</span><span class="step gold">restore</span>
</div>

1. `create`: managed table with `CLUSTER BY (order_date)`, 1000 rows
2. `merge`: 100 updates + 50 inserts in one MERGE
3. `evolve`: new column `coupon` via MERGE WITH SCHEMA EVOLUTION
4. `inspect`: history, `VERSION AS OF`, `VACUUM DRY RUN`

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run delta_lifecycle -t dev --profile <your-profile>

*4 tasks: create, merge, evolve, inspect*
</div>
{: .fragment }

<div class="joke" markdown="1">
Kitchen rule: you taste the sauce before you serve it, and you dry-run the VACUUM before you run it.
</div>

Note: Steps are in lab/README.md. The four-task line is what the script should give, not a pasted real run. Free Edition: serverless fits, but CLI and bundles are not mentioned in the Free Edition docs, so test first.

<!-- slide light | eyebrow: 15 - Pitfalls | src: https://docs.databricks.com/aws/en/tables/operations/vacuum, https://docs.databricks.com/aws/en/delta/deletion-vectors, https://docs.databricks.com/aws/en/tables/clustering -->
## Where Sara got burned

- **VACUUM with a short retention** breaks time travel and can delete files that a long-running job has not committed yet. The safety check can be switched off; do not.
- **Partitioning a small table** "by habit": under 1 TB the docs say do not.
- **Mixing clustering with partitioning or ZORDER**: not compatible.
- **Duplicate keys in the MERGE source**: the merge can fail.
- **Deletion vectors**: the default for new tables comes from a workspace setting that varies by region. Check, do not assume.
- **Schema change during a stream**: the stream stops.

Note: Walk each pitfall with one sentence on how it shows up. For deletion vectors, REORG TABLE ... APPLY (PURGE) is needed before VACUUM removes the data of deleted rows (vacuum page).

<!-- slide light | eyebrow: 17 - Quiz | src: https://docs.databricks.com/aws/en/tables/operations/vacuum, https://docs.databricks.com/aws/en/tables/clustering -->
## Mini quiz

1. Which two things make up a Delta table?
2. You run `VACUUM orders` with defaults. How old must a data file be to be removed?
3. Can a table use `CLUSTER BY` and `PARTITIONED BY` together?
4. Your MERGE fails. The source has two rows for one `order_id`. What do you do?

Note: Answers. 1) Parquet data files plus the transaction log. 2) Older than the 7-day default threshold, and no longer referenced by the current version. 3) No: clustering is not compatible with partitioning or ZORDER. 4) Deduplicate the source first.
<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/delta/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Table Time Traveler
- Create a managed Delta table with liquid clustering
- Upsert with MERGE and evolve the schema safely
- Travel back in time and RESTORE after a bad load
- Keep a table healthy with OPTIMIZE, VACUUM and predictive optimization
- Next: the lab (`lab/README.md`) and the theory page.
</div>

Note: Recap in one breath: Delta is Parquet plus a log; managed table plus liquid clustering; MERGE with one source row per key; time travel while the files exist; OPTIMIZE and VACUUM or predictive optimization. Ask who would run RESTORE at 8:01 to save the dashboard.
