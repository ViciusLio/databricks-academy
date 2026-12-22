# Review: module 12 (Audit & observability)

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Lab executed: NO. No workspace or profile is available to the reviewer. The SQL files and the pipeline were not run. `python scripts/validate_bundles.py` passes for `databricks.yml` only.
- Result: left at `status: draft`, `lab_tested: false` (reason below).

## Counts
Claims checked: 58 (24 `sources.yml` entries plus 34 statements and column/table names in slides, theory and lab SQL). Confirmed: 50. Corrected: 6. Removed: 1. Unverified (not taught as fact): 5.

## Corrections (before -> after)
1. Slides 03, theory, lab README (EN/IT): `databricks system-schemas enable <metastore-id> system.audit` -> `<schema-name>` plus a note. The CLI page example writes `system.audit`, but the audit table is `system.access.audit` (schema `access`); learners are told to run `list` and copy the exact name. Not tested.
2. Slide 08, 16 (answer), theory, EN/IT: "compute tables hold all-purpose and jobs compute only" -> classic all-purpose, jobs and Lakeflow pipelines compute; no serverless, no SQL warehouses (page: "monitor ... classic all-purpose compute, jobs compute, and Lakeflow pipelines compute").
3. Slide 08 notes EN/IT: "(summary read, re-check before quoting)" on storage charges -> now confirmed on the page: retention beyond the free 395 days incurs storage charges.
4. Slide 13 and lab README step 7 (EN/IT): "NULL stores are kept" -> kept unless the amount is also bad (ids 70 and 140 are divisible by 7 and 10 and are dropped). Counts 200 / 28 / 172 recomputed and correct.
5. Lab README step 11: "The docs list jobs, pipelines and artifacts" -> statement taken from the bundle-commands page (`bundle destroy` permanently deletes jobs, pipelines and artifacts, asks for confirmation).
6. `sources.yml`: resources-page entry was `unchecked`; now confirmed with the limits noted. Compute entry corrected; `_by_principal` note rewritten.

## Removed
- "Costs of jobs on shared all-purpose compute are approximate, per the docs" (slide 05 notes EN/IT and `sources.yml`). The billing page has no such sentence.

## Confirmed (highlights)
Free to use and compute-charged; account admins read by default, grants `USE CATALOG`/`USE SCHEMA`/`SELECT`; retention 395 days default, indefinite for some tables, `st_retention` 30 to 3,650 days; labels (audit Public Preview, Cost/Attributed cost Beta); all 17 `system.access.audit` columns used, `workspace_id` 0, filter on `event_date`; `system.billing.usage` columns and `usage_metadata.job_id`, `billing_origin_product` values `JOBS` and `DATA_QUALITY_MONITORING`, record types, 12-hour latency; `list_prices` columns and `pricing.default`/`effective_list`; `column_lineage` columns, subset-of-events wording, `entity_type`, `statement_id`; `system.lakeflow.job_run_timeline` columns, `result_state` values and end-row rule, hourly slicing, one-hour arrival, SCD2 tables; query history coverage and redaction; `system-schemas` enable/disable/list and caller rule; expectations warn/drop/fail SQL and Python (`dp.expect*`), metrics for warn and drop only, AUTO CDC FROM SNAPSHOT unsupported, standalone SQL pipelines show no metrics in the UI; `event_log(<id>)` and the `flow_progress.data_quality.expectations` query shape; `pipeline_events`; anomaly detection and data profiling names, serverless and `DATA_QUALITY_MONITORING` billing; job notification events, retries, max three system destinations per job or task per event type; 60-day run history; SQL alert states and "run as job task".

## UNVERIFIED (not taught as fact)
- Bundle keys `libraries.file.path`, job `email_notifications.on_failure` and `pipeline_task.pipeline_id` were confirmed only through model summaries of very long pages (the schema check covers `databricks.yml` only; `resources/*.yml` needs a real `bundle validate`). This is why the module stays `draft`.
- Which system schemas are enabled by default: not stated on the pages read; not taught.
- Free Edition and system tables: pages are silent.
- The SQL files and the expected counts are not executed. The `from_json` event log query mirrors the docs query but was not run.
- Subpages of data quality monitoring (setup, output location) were not read; not taught.
