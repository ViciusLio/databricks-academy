# Lab: a multi-task job as a bundle (Lakeflow Jobs)

You will deploy one job with a graph: `ingest`, then an if/else (`check_mode`) and a For each over regions (`per_region`), then `publish`
or `alert_on_failure`. Everything is **synthetic**. Every command carries `--profile <your-profile>`: use a profile you created yourself
(module 00). Never put a host, token or secret in this folder.

## Prerequisites
- Databricks CLI installed (`databricks -v`). Use a recent release (see module 09).
- A logged-in profile: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog and **serverless** jobs, and a catalog where you can create schemas.
- **Standalone: no base bundle needed.** This lab uses no layer schema (`landing`, `bronze`, ...). It writes only to its own schema `<env_prefix>sandbox_m07` (dev: `dev_sandbox_m07`, prod: `sandbox_m07`; see [the naming standard](../../../docs/NAMING_STANDARD.md)). The first task creates it with `CREATE SCHEMA IF NOT EXISTS`.
- Optional: fill your `academy.config.yml` once and run `python scripts/academy_config.py --apply` (repo root): it writes `catalog` and `env_prefix` for this lab, so you do not type `--var`. With the defaults (`workspace`, `dev_`) you need neither.
- Free Edition: the docs do not say whether CLI and bundles work there; observed 2026-12-29: they do for this lab (docs/LAB_TEST_LOG.md, row 38). Serverless and the 5-concurrent-task cap fit the lab
  (the For each uses concurrency 2). Test before promising it.

## Steps
1. `cd modules/07-orchestration/lab`
2. Read `databricks.yml`, then `resources/daily_orders.yml`, then `src/`. Find: the three job parameters, the condition task, the For each,
   the two `run_if` tasks, the schedule, the email notification.
3. The default catalog is `workspace`; if yours differs, set it on every command with `--var="catalog=<your-catalog>"`. Optionally set `--var="alert_email=<you@your-domain>"`.
4. Validate:
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: a summary and `Validation OK!`.
5. Deploy to dev:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test). The job is named `[dev <your-short-name>] orch_daily_orders`. Its schedule is PAUSED.
6. Run it with defaults:
   ```
   databricks bundle run daily_orders -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: a run URL. In the UI open the run, Graph view: `ingest` succeeds; `check_mode` is false (run_mode is `incremental`) so
   `full_reload_notice` is not run; four `summarize_region` iterations; `publish` succeeds; `alert_on_failure` does not run.
7. Run again with another parameter value (job parameters can be overridden per run; see `--params` in the CLI page):
   ```
   databricks bundle run daily_orders -t dev --profile <your-profile> --var="catalog=<your-catalog>" --params run_mode=full
   ```
   Expected: the condition is true and `full_reload_notice` runs.
8. Check the data: `SELECT * FROM <catalog>.dev_sandbox_m07.summary_north;` returns one row with `orders` and `revenue`.
9. Break it. In `resources/daily_orders.yml`, under the nested task `summarize_region`, add to `parameters`:
   `- --fail-region` and `- west`. Redeploy and run. Expected: the `west` iteration fails, the other three succeed, `publish` is skipped
   (its upstream did not all succeed), `alert_on_failure` runs, and the job-level failure email goes to `alert_email` (only if that address is real).
10. Repair. Remove the two lines you added, redeploy, then in the UI open the failed run and choose **Repair run**.
    Expected: only the failed work and its dependents run again, with the current settings; the successful iterations are not rerun.
    Note the docs: repair keeps the same task graph, and you cannot repair single For each iterations.
11. (Optional) Deploy to prod and look at what production mode demands (`run_as`, `permissions`):
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
12. Clean up (`destroy` asks for confirmation). It removes the job and its files, and **leaves the schema and the tables** (`orders`, `summary_*`): the tasks create them with SQL, so they are not bundle resources. Drop the schemas yourself:
    ```
    databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    `DROP SCHEMA <catalog>.dev_sandbox_m07 CASCADE;` (and `<catalog>.sandbox_m07` if you ever deployed prod, which this lab only validates).

## Notes
- Steps 4 to 9 and the prod validation ran for real (log row 38); the Repair run in the UI (step 10) and the failure e-mail did not. Other "Expected" results come from the docs and the config. Wording and graph labels may differ by version.
- What was checked locally: the merged `databricks.yml` + `resources/daily_orders.yml` against the JSON schema of CLI v1.14.0, 0 errors.
  `python scripts/validate_bundles.py` (merges the `include` files) reports `ok` for this bundle.
- `max_retries` and `min_retry_interval_millis` are listed on the bundle job-task-types page (checked in review). No recommended values are given there.
- `environment_version: "2"` is copied from module 09: the deploy and the runs accepted it (log row 38). The pages read show other values (for example "5") and no list of valid ones: check the serverless environment versions page for what to prefer.
- The schedule stays PAUSED in every target on purpose. Unpause it deliberately, only in a workspace you own.
