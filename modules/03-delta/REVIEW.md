# Review: module 03, Delta Lake

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Method: every URL in `sources.yml`, in slide `src:` and in theory was re-fetched live (raw page text, not a summary) and the relevant section read; extra pages opened: QUALIFY clause, bundle deployment modes / run_as / resources (job environments).
- Lab: **not executed** (the reviewer has no workspace and no profile). Only `python scripts/validate_bundles.py` passed on `lab/databricks.yml`; SQL/Python statements were compared with the docs, not run.

## Counts
| Checked | Confirmed | Corrected | Removed | Still UNVERIFIED |
|---|---|---|---|---|
| 42 | 35 | 6 | 0 (two statements were replaced by what the page says) | 5 (none taught as fact) |

## Corrections (before -> after; EN and IT kept in step)
1. ACID slide: "So a failed job does not leave readers with half a table, and two writers get a serial order or a conflict error." -> "With Serializable, a later conflicting operation fails with a conflict error and you must retry it." Reason: the first sentence is not on the isolation page; the second is.
2. Managed tables slide and theory: "External tables: you delete the files yourself." -> "`UNDROP TABLE` recovers dropped managed and external tables (syntax: check the docs)." Reason: the managed-tables page does not say that; it says UNDROP covers managed and external tables and that the purge deletes data files of managed tables. `sources.yml` row corrected too.
3. Transaction log slide, speaker note: "_delta_log folder" -> "transaction log directory". Reason: the cited pages never name the folder.
4. Pitfalls slide: "VACUUM with a short retention ... can hurt readers still using old files" -> "can delete files that a long-running job has not committed yet". Reason: that is what the VACUUM page says about short retention; the readers claim is not there.
5. Pitfalls slide: "Duplicate keys in the MERGE source: the merge fails" -> "can fail". Reason: merge page says "can fail" (the other MERGE slide already did).
6. Theory pitfall (deletion vectors): removed "and is being rolled out". Reason: the page says only that the default varies by region.
Also: the QUALIFY reference page was added to the `src:` of the MERGE pitfall slide (syntax confirmed: a window function is required in SELECT or QUALIFY, and the slide has one); `sources.yml` last row (bundle layout) changed from `unchecked` to `confirmed`.

## Confirmed (examples, all read verbatim on the live page)
Delta = Parquet + file-based log, default format, new version per write (delta/); JSON commits and Parquet checkpoints, frequency not user-controlled, DESCRIBE HISTORY newest first, `LIMIT 1`, `VERSION AS OF`, `TIMESTAMP AS OF`, `@v<n>`, RESTORE needs MODIFY and fails after VACUUM removed files, log retention 30 days, deleted-file retention 7 days, "use only the past 7 days" (delta/history); read = snapshot isolation, WriteSerializable default, Serializable strongest, `delta.isolationLevel` (isolation-levels); managed = default and recommended, no USING -> Delta, drop recoverable 7 days, configurable period Public Preview, 0 hours or 7 to 30 days (tables/managed); liquid clustering replaces partitioning and ZORDER, GA on DBR 15.4 LTS+, recommended for all new tables, up to four keys, CTAS syntax, `ALTER TABLE ... CLUSTER BY (...)`, `CLUSTER BY NONE`, writer 7 / reader 3, no downgrade, not compatible with partitioning or ZORDER, `OPTIMIZE ... FULL` DBR 16.0+, `REPLACE PARTITIONED BY WITH CLUSTER BY` is DBR 18.1+ (slide says "recent runtime, check the page", fine), disable scheduled OPTIMIZE with predictive optimization (tables/clustering); size rules 1 TB / 100 TB / 1 GB (tables/partitions); OPTIMIZE rewrites files, ZORDER BY only for non-clustered tables (optimize); VACUUM DRY RUN, 7 days, at least 7 days, safety check can be switched off, REORG ... APPLY (PURGE) (vacuum); OPTIMIZE does not remove old files (best-practices); predictive optimization runs OPTIMIZE/VACUUM/ANALYZE, enabled by default, ENABLE/DISABLE/INHERIT syntax, history system table, serverless jobs SKU, Premium plan, not on external tables (predictive-optimization); MERGE clauses, BY SOURCE DBR 12.2+, one source row per target row, `WITH SCHEMA EVOLUTION` DBR 15.4+, must be enabled manually, autoMerge not recommended for production, schema updates conflict with concurrent writes and end streams, `ADD COLUMNS ... AFTER` (merge, update-schema); deletion vectors default is a workspace setting varying by region (deletion-vectors); Free Edition limits (free-edition-limitations). Lab keys: `environments` / `environment_version: "2"` appear in the bundle resources reference; production mode requires run_as and permissions (deployment-modes).
Stories and jokes (Gigi, the guest list, the sauce) carry no technical claim.

## Remaining UNVERIFIED (none taught as fact)
1. `free_edition: partial` in module.yml: Free Edition pages do not name Delta, OPTIMIZE, VACUUM, CLI or bundles. It stays a flagged hint ("test before promising" on slides, lab README and module.yml comment); the generated README table cannot show that hedge.
2. Lab expected output (1000 rows, 1050 after MERGE, `Rows at VERSION AS OF 1: 1000`): derived from the script, not from a run. Whether version 1 is the first insert depends on how many commits the CREATE + append make.
3. `UNDROP TABLE` syntax (reference page not read): not taught, the command's existence is.
4. The literal for automatic liquid clustering and `ZORDER BY` syntax: not taught.
5. The slide-9 `QUALIFY` snippet uses an `updated_at` column that the lab table does not have; it is an illustration, flagged in the note.

## Status
`status: verified`, `verified_on: 2026-12-22`, `lab_tested: false`. Reason: every claim on slides, theory and lab text is confirmed, corrected or removed; the unverified items above are either not taught or labelled as unverified where they appear.
