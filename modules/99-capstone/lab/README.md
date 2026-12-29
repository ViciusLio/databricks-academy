# Lab: the Great Work (capstone)

You assemble ONE bundle that delivers an end-to-end data product for DataDevilAngel: **synthetic** order files land in a volume, a pipeline
builds bronze, silver and gold with expectations, a job orchestrates it, a metric view serves the gold tables, and a CI workflow template
validates and deploys. You REUSE the patterns of modules 02 to 14: this lab does not re-teach them, it tells you where to look.

**Honesty note.** Nothing in this folder has been executed on a workspace by the author. The bundle passes the offline schema check
(`python scripts/validate_bundles.py` from the repository root, no workspace needed), and the "Expected" lines below are written from the
docs and the config, not pasted from a run. Every command carries `--profile <your-profile>`: use a profile you created yourself
(module 00). Never paste a host, token or secret into a file here.

## What is in the folder
| File | What it is | Pattern from |
|---|---|---|
| `databricks.yml` | bundle, variables, targets `dev` and `prod` | 09, 10 |
| `resources/storage.yml` | schema and landing volume | 02, 10 |
| `resources/pipeline.yml` | pipeline over `src/transformations/` | 05, 06 |
| `resources/job.yml` | job: land files, refresh pipeline, publish metrics | 07 |
| `src/land_files.py` | writes synthetic JSON files (batch 1 or 2) into the volume | 04, 06 |
| `src/transformations/*.sql` | bronze, silver (expectations, AUTO CDC), gold | 05, 06 |
| `src/publish_metrics.py` | checks gold is not empty, defines a metric view | 14 |
| `sql/*.sql` | audit, failed runs, cost queries | 12, 13 |
| `ci/*.yml` | GitHub Actions templates (NOT active, copy them yourself) | 11 |

## Prerequisites
- Databricks CLI installed (recent release, see module 00) and a profile logged in.
- A workspace with Unity Catalog and serverless compute, and a catalog where you can create schemas.
- Free Edition: the docs are silent on CLI and bundle support there (UNVERIFIED). Test it before you promise it to anyone.
- For step 8 you need access to the system tables (see module 12): they are not enabled or readable by everybody.

## Steps (each step has a checkpoint and a module to revisit)
All commands run from this folder. If your catalog is not `main`, add `--var="catalog=<your-catalog>"` to EVERY command.

1. **Read the bundle.** Open `databricks.yml`, then `resources/`, then `src/`. Find the two targets, the four resource types (schemas, volumes, pipelines, jobs) and the
   pipeline parameters. *Checkpoint:* you can say which file defines the schema. *Stuck? Module 09, 10.*
2. **Validate.**
   ```
   databricks bundle validate -t dev --profile <your-profile>
   ```
   *Expected:* a summary and `Validation OK!`. *Stuck? Module 09.*
3. **Plan, then deploy to dev.**
   ```
   databricks bundle plan -t dev --profile <your-profile>
   databricks bundle deploy -t dev --profile <your-profile>
   ```
   *Expected:* a schema, a volume, a pipeline and a job to create; then the deploy ends without an error (older CLIs print `Deployment complete!`). Names carry the `[dev <you>]` prefix
   because development mode adds it. *Stuck? Module 09, 10.*
4. **Run batch 1** (the job lands files, refreshes the pipeline, publishes the metric view):
   ```
   databricks bundle run great_work_run -t dev --profile <your-profile>
   ```
   *Expected:* the CLI prints a run URL and waits. In the workspace, the three tasks succeed. Open the pipeline and look at the expectation
   counts: batch 1 has a few deliberately bad rows (negative or zero quantity, missing customer) that the silver step drops and keeps in
   `silver_orders_quarantine`. *Checkpoint:* `SELECT count(*) FROM <catalog>.great_work_dev.silver_orders_quarantine` is greater than 0.
   *Stuck? Module 04 (landing), 05 (expectations), 06 (quarantine), 07 (tasks).*
5. **Run batch 2** (changes, one delete, one late event):
   ```
   databricks bundle run great_work_run -t dev --profile <your-profile> --params batch=2
   ```
   *Expected:* order 12 is gone from `silver_orders`; orders 9 and 10 are `cancelled`; two customers moved (history in
   `silver_customers_history`). *Stuck? Module 06, 07.* (`--params` on `bundle run` takes comma-separated `k=v` pairs, as in the docs' example `databricks bundle run --params message=HelloWorld hello_job`; this job defines the `batch` parameter in `resources/job.yml`. Alternative: change the `batch` default in `resources/job.yml`, redeploy and run again.)
6. **Serve the gold tables.** Query the metric view (the docs require `MEASURE()` and do not support `SELECT *` on it): see `sql/05_metric_query.sql`.
   Then create a dashboard on `gold_daily_revenue` and, optionally, a Genie Agent over the gold tables in the workspace UI, and pull them
   back into the bundle as code:
   ```
   databricks bundle generate dashboard --existing-id <dashboard-id> --resource-dir resources --dashboard-dir src --profile <your-profile>
   databricks bundle generate genie-space --existing-id <genie-id> --resource-dir resources --genie-space-dir src --profile <your-profile>
   ```
   *Checkpoint:* new files appear under `resources/` and `src/`. Genie resources need a recent CLI and the direct deployment engine
   (resources page: `genie_agents` from CLI 1.29.0, `genie_spaces` from CLI 1.3.0, both only with the direct deployment engine; see module 14). *Stuck? Module 14.*
7. **Prod.** Validate and deploy to `prod`, run it, and compare: no `[dev ...]` prefix, schema `great_work_prod`, the schedule exists
   but is paused (unpause it only if you really want it to fire):
   ```
   databricks bundle validate -t prod --profile <your-profile>
   databricks bundle deploy -t prod --profile <your-profile>
   databricks bundle run great_work_run -t prod --profile <your-profile>
   ```
   *Stuck? Module 09, 13 (`run_as`, permissions).*
8. **Watch it.** In the SQL editor run `sql/01_audit_who_changed.sql` (who touched the silver table), `sql/04_failed_runs.sql` (failed runs)
   and `sql/02_billing_by_job.sql` or `sql/03_cost_by_sku.sql` (what it cost). Read the rows before you trust any filter.
   *Checkpoint:* you can answer "who ran what, and did it fail or cost?" *Stuck? Module 12, 13.*
9. **Ship it with CI.** Read `ci/pr-validate.yml` and `ci/deploy-main.yml`. To use them, copy them into `<your-repo>/.github/workflows/`
   (this repository's own workflows are NOT touched), set the environment variables and secrets named in the comments, and create the
   federation policy. *Checkpoint:* a pull request runs validate and plan. *Stuck? Module 11.*
10. **Document and share.** Write a one-page README for your data product (what it is, owner, tables, how to run it, how to roll back).
    Then do the "teach it back" exercise from the slides: explain the architecture to a colleague in 5 minutes. Sharing mechanics
    (Delta Sharing and friends) are in module 15. *Checkpoint:* the colleague can deploy to dev without asking you anything.
11. **Clean up.** `destroy` removes deployed jobs, pipelines and artifacts; the docs do not say what happens to tables, so drop the schemas
    yourself afterwards:
    ```
    databricks bundle destroy -t prod --profile <your-profile>
    databricks bundle destroy -t dev --profile <your-profile>
    ```
    ```sql
    DROP SCHEMA IF EXISTS <catalog>.great_work_dev CASCADE;
    DROP SCHEMA IF EXISTS <catalog>.great_work_prod CASCADE;
    ```

## Notes
- The schema check uses the CLI JSON schema; the files under `resources/` are merged before the check. A workspace-side `bundle validate` is still the real test.
- The CI files live under `ci/` on purpose: GitHub only runs workflows from `.github/workflows/`.
- `sql/` files are templates: replace names and read the docs pages linked in modules 12 and 13 before you rely on a filter.
