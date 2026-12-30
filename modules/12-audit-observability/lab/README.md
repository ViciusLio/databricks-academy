# Lab: audit queries and a pipeline with expectations (module 12)

You will (1) run audit, billing, lineage and job-run queries over system tables, (2) deploy a tiny pipeline with expectations built on
**synthetic** rows, read its metrics, and (3) see job failure notifications in the bundle. Every command carries `--profile <your-profile>`:
replace the placeholder with a profile you created yourself (module 00). Never paste a host, token or secret into this folder.

## Prerequisites
- Databricks CLI (recent release, `databricks -v`) and a logged-in profile: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A Unity Catalog workspace with **serverless** pipelines and a catalog where you can create schemas.
- System tables: `system.access.audit`, `system.billing.usage` and the others need a Unity Catalog workspace, and by default only account admins can
  read them. Others need `USE CATALOG` on `system`, `USE SCHEMA` and `SELECT` granted by an admin. A schema that is not enabled
  is enabled by an account admin or metastore admin (`databricks system-schemas enable <metastore-id> <schema-name> --profile <your-profile>`; the CLI page's example writes `system.audit`, but the audit table is in the `access` schema, so run `databricks system-schemas list <metastore-id> --profile <your-profile>` first and copy the exact name; `METASTORE_ID` is required and the CLI page does not say where to read it; not tested).
  [System tables](https://docs.databricks.com/aws/en/admin/system-tables/) , [CLI reference](https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands)
- **Free Edition: observed 2026-12-29 (docs/LAB_TEST_LOG.md, row 39).** The queries of part A ran there (audit and lineage returned no rows, billing and job runs returned rows) and part B ran. The Free Edition pages (checked 2026-12-22) still do not mention system tables, the `system` catalog or audit logs, so keep the docs as the reference and expect changes. There is no account console on Free Edition, so you cannot enable a system schema yourself; the ones we queried were already readable.
  Part B fits the documented limits (serverless, one active pipeline per type). Test before promising anything else. [Limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Part A: audit queries (read-only, SQL editor or notebook)
1. Open `sql/01_audit_who_changed.sql`. Replace the table name, run it. Expected: rows with `event_time`, `user_identity`, `service_name`, `action_name`.
   If you get a permission error, ask an admin for the grants above. Account-level events have `workspace_id` 0.
2. Run `sql/02_billing_by_job.sql`. Expected: one row per job and SKU with DBUs and list cost. Billing rows typically arrive within 12 hours, so a job
   you ran five minutes ago will not be there yet.
3. Run `sql/04_failed_runs.sql`. Expected: runs of the last 7 days whose end state is not `SUCCEEDED` (maybe an empty result, which is good news).

## Part B: pipeline with expectations (bundle)
4. `cd modules/12-audit-observability/lab`
5. Validate and deploy to dev (add `--var="catalog=<your-catalog>"` to every command if your catalog is not `workspace`):
   ```
   databricks bundle validate -t dev --profile <your-profile>
   databricks bundle deploy -t dev --profile <your-profile>
   ```
   Expected: `Validation OK!`, then the deploy ends without an error (older CLIs print `Deployment complete!`).
6. Run the job that refreshes the pipeline:
   ```
   databricks bundle run refresh_checked_orders -t dev --profile <your-profile>
   ```
   Expected: the CLI prints a run URL and waits. The pipeline builds the materialized view `orders_checked`.
7. Count rows: `SELECT count(*) FROM <catalog>.audit12_dev.orders_checked;`. The source has 200 rows. Rows with `amount <= 0` (every 7th id, 28 of them)
   are dropped by `ON VIOLATION DROP ROW`. Rows with a NULL `store_id` (every 10th id) are kept (unless the amount is also bad: ids 70 and 140) but counted as failing by the warn expectation.
   Expected count: 172. (Computed from the generator rule, not from a captured run.)
8. In the workspace open the pipeline, then the Tables tab, "View data quality" in the Expectations column: you see the passing and failing records per
   expectation. For SQL, run `sql/05_event_log_expectations.sql` after replacing `<pipeline-id>` (from `databricks bundle summary -t dev --profile <your-profile>`).
   [Expectations](https://docs.databricks.com/aws/en/ldp/expectations) , [Event log](https://docs.databricks.com/aws/en/ldp/monitor-event-logs)
9. Lineage: run `sql/03_lineage.sql` with the table name above. Lineage is a subset of read/write events and may take time to appear.
10. Notifications: the job has `email_notifications: on_failure` to your own user. Break the pipeline on purpose (for example change the `FROM range(...)`
    to a table that does not exist), redeploy, run, and look for the failure mail. Then revert.
    Be patient: observed on Free Edition (log row 48), the pipeline fails at once (`Failed to resolve flow`) but is restarted five more times by itself (`RETRY_ON_FAILURE`, gaps of roughly 16, 25, 44, 85 and 165 seconds), so the job stays `RUNNING` for about 11 minutes before it ends `FAILED`. The failure mail can only come after that. After reverting, check that the deploy output says `Files: 1 uploaded`. If you restore the file by copying back a saved copy that keeps its old modification time (`Copy-Item` does), the deploy said `Files: 0 uploaded` and the workspace kept the broken source; when we rewrote the file instead (new modification time) it uploaded it and the pipeline ran fine again (log row 49). The likely reason is that the sync looks at modification times: we did not read the CLI source.
11. Clean up:
    ```
    databricks bundle destroy -t dev --profile <your-profile>
    ```
    `bundle destroy` permanently deletes the previously deployed jobs, pipelines and artifacts (it asks for confirmation); drop the schema yourself: `DROP SCHEMA <catalog>.audit12_dev CASCADE;` (`DROP SCHEMA` is `RESTRICT` by default; in Unity Catalog `CASCADE` is a soft delete, recoverable with `UNDROP SCHEMA` for 7 days by default)

## Notes
- The count 172 and the expectation numbers (180/20 and 172/28) were seen in a real run (log row 39). The failure step was run (log row 48: failed as expected, after the automatic restarts described in step 10) and so was the recovery (row 49); the e-mail was not checked, it goes to your inbox and the author did not read it. Other "Expected" outputs come from the docs and the bundle config. SQL files were not executed by the author.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI schema without a workspace; the `resources/*.yml` file is checked by `databricks bundle validate`.
- The production target uses your own user for `run_as` to stay simple; a service principal is the documented recommendation.
