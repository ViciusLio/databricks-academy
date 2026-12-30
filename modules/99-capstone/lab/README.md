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
| `databricks.yml` | bundle, variables (`catalog`, `env_prefix`), targets `dev` and `prod` | 09, 10 |
| `resources/storage.yml` | the landing volume `capstone_feed` (the layer schemas come from the base bundle) | 02, 10 |
| `resources/pipeline.yml` | pipeline over `src/transformations/` | 05, 06 |
| `resources/job.yml` | job: land files, refresh pipeline, apply comments and tags, publish metrics | 07 |
| `src/land_files.py` | writes synthetic JSON files (batch 1 or 2) into the volume | 04, 06 |
| `src/transformations/*.sql` | bronze, silver (expectations, AUTO CDC), gold; tables carry the prefix `dda_` | 05, 06 |
| `src/apply_governance.py` | column comments and tags on silver and gold (proposed tag names `domain`, `owner`, `classification`, `pii`) | 06 |
| `src/publish_metrics.py` | checks gold is not empty, defines the metric view `gold_sales.dda_revenue_metric` | 14 |
| `sql/*.sql` | audit, failed runs, cost queries | 12, 13 |
| `ci/*.yml` | GitHub Actions templates (NOT active, copy them yourself) | 11 |

## Prerequisites
- Databricks CLI installed (recent release, see module 00) and a profile logged in.
- A workspace with Unity Catalog and serverless compute, and a catalog where you can create schemas.
- The **base bundle** deployed first (`base/` in the repo root, README there): it creates the five layer schemas. This lab only uses them. For the prod step, deploy the base with `-t prod` too.
- Optional: `academy.config.yml` and `python scripts/academy_config.py --apply` (repo root) so you do not type `--var` for catalog and prefix.
- Free Edition allows one active pipeline per type: destroy the pipeline of module 05 or 06 before you deploy this one.
- Free Edition: the docs are silent on CLI and bundle support there. Observed 2026-12-29 on a personal workspace: base, volume, pipeline and job ran (docs/LAB_TEST_LOG.md, row 28). The `prod` target (base in prod, then this lab in prod, one run, cleanup) ran on 2026-12-30 (log row 44). Step 8 (system tables) was not run for this lab: the queries of module 12 ran on Free Edition (log row 39).
- For step 8 you need access to the system tables (see module 12): they are not enabled or readable by everybody.

## Steps (each step has a checkpoint and a module to revisit)
All commands run from this folder. If your catalog is not `workspace` (the catalog we could write to on Free Edition), add `--var="catalog=<your-catalog>"` to EVERY command.

1. **Read the bundle.** Open `databricks.yml`, then `resources/`, then `src/`. Find the two targets, the four resource types (schemas, volumes, pipelines, jobs) and the
   pipeline parameters. The schema names follow [the naming standard](../../../docs/NAMING_STANDARD.md): the layer, with `dev_` in front in dev, no user name. *Checkpoint:* you can say which file defines the schemas. *Stuck? Module 09, 10.*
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
   *Expected:* a volume, a pipeline and a job to create (the five schemas come from the base bundle); then the deploy ends without an error (older CLIs print `Deployment complete!`). Names of the pipeline and the job carry the `[dev <you>]` prefix
   because development mode adds it. The schemas are `dev_landing`, `dev_bronze`, `dev_silver`, `dev_gold_sales` and `dev_gold_shared`, without your name, because of `skip_name_prefix_for_schema` (check the names in Catalog Explorer; this key is `experimental`). *Stuck? Module 09, 10.*
4. **Run batch 1** (the job lands files, refreshes the pipeline, publishes the metric view):
   ```
   databricks bundle run great_work_run -t dev --profile <your-profile>
   ```
   *Expected:* the CLI prints a run URL and waits. In the workspace, the four tasks succeed.
   **Checked in a real run (log row 28):** the pipeline SQL writes names as `${silver_schema}.dda_order`, the same approach as module 06 (text substitution of the pipeline `configuration`, see the [parameters page](https://docs.databricks.com/aws/en/ldp/parameters)). The first real run of module 05 (2026-12-29) showed that `IDENTIFIER(:schema || '.table')` is rejected in `AUTO CDC INTO`. The update accepted it. `apply_governance` (comments and tags on streaming tables and materialized views from a serverless job) is untested too. Open the pipeline and look at the expectation
   counts: batch 1 has a few deliberately bad rows (negative or zero quantity, missing customer) that the silver step drops and keeps in
   `silver.dda_order_rejected`. *Checkpoint:* `SELECT count(*) FROM <catalog>.dev_silver.dda_order_rejected` is greater than 0.
   *Stuck? Module 04 (landing), 05 (expectations), 06 (quarantine), 07 (tasks).*
5. **Run batch 2** (changes, one delete, one late event):
   ```
   databricks bundle run great_work_run -t dev --profile <your-profile> --params batch=2
   ```
   *Expected:* order 12 is gone from `dev_silver.dda_order`; orders 9 and 10 are `cancelled`; two customers moved (history in
   `dev_silver.dda_customer_history`). *Stuck? Module 06, 07.* (`--params` on `bundle run` takes comma-separated `k=v` pairs, as in the docs' example `databricks bundle run --params message=HelloWorld hello_job`; this job defines the `batch` parameter in `resources/job.yml`. Alternative: change the `batch` default in `resources/job.yml`, redeploy and run again.)
6. **Serve the gold tables.** Query the metric view `dev_gold_sales.dda_revenue_metric` (the docs require `MEASURE()` and do not support `SELECT *` on it): see `sql/05_metric_query.sql`.
   Then create a dashboard on `dev_gold_sales.dda_daily_revenue` and, optionally, a Genie Agent over the gold tables in the workspace UI, and pull them
   back into the bundle as code:
   ```
   databricks bundle generate dashboard --existing-id <dashboard-id> --resource-dir resources --dashboard-dir src --profile <your-profile>
   databricks bundle generate genie-space --existing-id <genie-id> --resource-dir resources --genie-space-dir src --profile <your-profile>
   ```
   *Checkpoint:* new files appear under `resources/` and `src/`. Genie resources need a recent CLI and the direct deployment engine
   (resources page: `genie_agents` from CLI 1.29.0, `genie_spaces` from CLI 1.3.0, both only with the direct deployment engine; see module 14). *Stuck? Module 14.*
7. **Prod.** Validate and deploy to `prod`, run it, and compare: no `[dev ...]` prefix, schemas `bronze`, `silver`, `gold_sales` and so on (no `dev_`), the schedule exists
   but is paused (unpause it only if you really want it to fire):
   ```
   databricks bundle validate -t prod --profile <your-profile>
   databricks bundle deploy -t prod --profile <your-profile>
   databricks bundle run great_work_run -t prod --profile <your-profile>
   ```
   *Observed 2026-12-30 (log row 44):* base `-t prod` first, then this lab `-t prod`: the job is called `great_work_run` with no `[dev ...]` prefix, the schemas are `landing`, `bronze`, `silver`, `gold_sales` and `gold_shared`, the run ends `TERMINATED SUCCESS` in about three minutes, `dda_order_fact` has 37 rows, `dda_order_rejected` 3 and `dda_daily_revenue` 21. `validate` prints recommendations (add `permissions` for your own identity and set `workspace.root_path`), no error. We did not check the paused schedule.
   *Stuck? Module 09, 13 (`run_as`, permissions).*
8. **Watch it.** In the SQL editor run `sql/01_audit_who_changed.sql` (who touched the silver order table `dda_order`), `sql/04_failed_runs.sql` (failed runs)
   and `sql/02_billing_by_job.sql` or `sql/03_cost_by_sku.sql` (what it cost). Read the rows before you trust any filter.
   *Checkpoint:* you can answer "who ran what, and did it fail or cost?" *Stuck? Module 12, 13.*
9. **Ship it with CI.** Read `ci/pr-validate.yml` and `ci/deploy-main.yml`. To use them, copy them into `<your-repo>/.github/workflows/`
   (this repository's own workflows are NOT touched), set the environment variables and secrets named in the comments, and create the
   federation policy. *Checkpoint:* a pull request runs validate and plan. *Stuck? Module 11.*
10. **Document and share.** Write a one-page README for your data product (what it is, owner, tables, how to run it, how to roll back).
    Then do the "teach it back" exercise from the slides: explain the architecture to a colleague in 5 minutes. Sharing mechanics
    (Delta Sharing and friends) are in module 15. *Checkpoint:* the colleague can deploy to dev without asking you anything.
11. **Clean up.** `destroy` of this lab removes the job, the pipeline and the volume. The tables and views stay in the base schemas (observed for modules 05, 06 and this one, 2026-12-29), so drop them yourself afterwards, and destroy the base bundle last. The layer schemas are shared with other labs (module 06 uses the same ones), so drop only the capstone tables and view:
    ```
    databricks bundle destroy -t prod --profile <your-profile>
    databricks bundle destroy -t dev --profile <your-profile>
    ```
    ```sql
    -- dev; repeat without the dev_ prefix for prod. Check the names twice. These DROP forms ran without error on 2026-12-30 (prod, log row 44):
    -- DROP VIEW for the metric view, DROP MATERIALIZED VIEW for the pipeline views. If one errors for you, use Catalog Explorer.
    DROP VIEW IF EXISTS <catalog>.dev_gold_sales.dda_revenue_metric;
    DROP MATERIALIZED VIEW IF EXISTS <catalog>.dev_gold_sales.dda_revenue_by_city;
    DROP MATERIALIZED VIEW IF EXISTS <catalog>.dev_gold_sales.dda_daily_revenue;
    DROP MATERIALIZED VIEW IF EXISTS <catalog>.dev_gold_sales.dda_order_fact;
    DROP MATERIALIZED VIEW IF EXISTS <catalog>.dev_gold_shared.dda_customer;
    -- the streaming tables of the pipeline are NOT removed by bundle destroy (observed); drop them:
    DROP TABLE IF EXISTS <catalog>.dev_silver.dda_order;  -- and dda_order_event_checked, dda_order_rejected, dda_customer_history, bronze.dda_orders, bronze.dda_customers
    ```

## Notes
- The schema check uses the CLI JSON schema; the files under `resources/` are merged before the check. A workspace-side `bundle validate` is still the real test.
- Capstone and module 06 build the same kind of data, in the same layer schemas. Their table and volume names differ on purpose (`dda_` / `capstone_feed` against the unprefixed names of 06), so both can be deployed in the big bundle. On Free Edition only one pipeline of this type is active: the big bundle takes one pipeline at a time (`--pipeline 99` or `--pipeline 06`).
- The CI files live under `ci/` on purpose: GitHub only runs workflows from `.github/workflows/`.
- `sql/` files are templates: replace names and read the docs pages linked in modules 12 and 13 before you rely on a filter.
