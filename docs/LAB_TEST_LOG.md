# Lab test log

**Who ran what.** The file started empty on purpose. Rows 1 to 12 were run by the owner by hand, in a real terminal. From row 13 on, the coordinator session (an AI assistant) ran the commands on the owner's explicit request, on the owner's personal Free Edition workspace, and copied the real output; module 15 SQL (row 35) went through the SQL statements API. Each section below says who ran its rows. The same rule holds for everybody: write what the terminal printed, never from memory.

## The rule

`lab_tested: true` in a module's `module.yml` is set **only by the owner**, after a real run with evidence in this log: the command, the CLI version, the date, and the real output or error text.
No evidence, no `true`. A run that failed is still evidence, and a useful one. If you are not sure whether a row proves the lab works, leave `lab_tested` as it is and write the doubt in the Notes column.

## How to fill it

1. Run the commands of [DEPLOY_ACADEMY.md](DEPLOY_ACADEMY.md) (or the module's own lab README).
2. Right after each command, add a row. One row per command is better than one row per module.
3. Copy the **exact** error text between backticks (cut secrets, hosts and your name; see the privacy line below). Do not paraphrase it.
4. Result is one of: `ok`, `failed`, `partial`, `limit` (a Free Edition limit was hit; quote the message), `skipped`.
5. Privacy: this repository is public. No workspace host, no profile name, no tokens, no emails, no real names. Replace them with `<workspace-url>`, `<your-profile>`, `<you>`.

## Run context (fill once per session)

| Field | Value |
|---|---|
| Date | |
| Edition | Free Edition / other |
| CLI version (`databricks -v`) | |
| Python version | |
| `uv` version (module 08) | |
| Built with | `python scripts/build_academy_bundle.py --tier ... --pipeline ...` |
| Target | dev / prod |

## Smoke test (do this first)

| Date | CLI version | Command | Result | Error text (exact) | Notes |
|---|---|---|---|---|---|
| | | `databricks bundle validate -t dev --profile <your-profile>` (module 00 lab) | | | |
| | | `databricks bundle deploy -t dev --profile <your-profile>` (module 00 lab) | | | |
| | | `databricks bundle run hello_job -t dev --profile <your-profile>` (module 00 lab) | | | |
| | | `databricks bundle destroy -t dev --profile <your-profile>` (module 00 lab) | | | |

## Big bundle

| Date | CLI version | Command | Result | Error text (exact) | Notes |
|---|---|---|---|---|---|
| | | `databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"` | | | |
| | | `databricks bundle deploy -t dev ...` | | | |
| | | `databricks bundle summary -t dev ...` | | | |

## Per module

One block per module you ran. Add the rows you need; the module list follows [FREE_EDITION.md](FREE_EDITION.md).

| Module | Date | CLI version | Command | Result | Error text (exact) | Evidence (run URL without host, task log line) | Notes |
|---|---|---|---|---|---|---|---|
| 00 welcome | | | `databricks bundle run m00_hello_job ...` | | | | |
| 01 platform | | | `databricks bundle run m01_explore_trips ...` | | | | |
| 02 unity-catalog | | | (deploy only: schema, volume, grants) | | | | |
| 03 delta | | | `databricks bundle run m03_delta_lifecycle ...` | | | | |
| 04 ingestion | | | `databricks bundle run m04_land_and_ingest ...` | | | | |
| 05 pipelines | | | `m05_generate_landing`, then `m05_orders_pipeline` | | | | |
| 06 medallion | | | `m06_medallion_run` (needs `--pipeline 06`) | | | | |
| 07 orchestration | | | `databricks bundle run m07_daily_orders ...` | | | | |
| 08 transformations | | | `databricks bundle run m08_orders_tx ...` | | | | |
| 09 dabs-101 | | | `databricks bundle run m09_generate_data ...` | | | | |
| 10 dabs-advanced | | | `databricks bundle run m10_orders_pipeline ...` | | | | |
| 11 cicd | | | `databricks bundle run m11_orders_report ...` | | | | |
| 12 audit-observability | | | `m12_refresh_checked_orders` (needs `--pipeline 12`), SQL files by hand | | | | |
| 13 security-cost | | | `m13_tagged_job`; policy only with `--with-cluster-policy` | | | | |
| 14 genie-aibi | | | `databricks bundle run m14_build_gold ...` (big bundle; the single lab key is `build_gold`) | | | | |
| 15 sharing | | | `databricks bundle run m15_build_gold ...` (big bundle; the single lab key is `build_gold`); SQL files by hand | | | | |
| 99 capstone | | | `m99_great_work_run` (`--tier capstone` picks pipeline 99 by itself; `--pipeline 99` is optional) | | | | |

## Limits hit (write the message, it is the missing documentation)

| Date | What I was doing | Limit (from the limits page) | Exact message | What happened next (for how long was compute off?) |
|---|---|---|---|---|
| | | | | |

## Questions we want answered by real runs

- Do the CLI and bundle commands work on Free Edition at all?
- Does `--pipeline all` deploy and run, or does "one active pipeline per pipeline type" stop it? Which message?
- Do the `samples` catalog, the catalog you chose and the groups `users` and `account users` exist, and can you grant to them?
- Does `bundle destroy` delete a bundle-created schema that still contains tables, or fail?
- Can you read any `system.*` table (modules 12, 13, 99)?
- Do `CREATE SHARE` and metric views (`WITH METRICS`) work (modules 14, 15, 99)?

Only after the rows above exist does anyone get to say "tested".

## First runs (2026-12-29)

Run by the owner by hand: CLI 1.14.0, Windows, Python 3.15, `uv` 0.14.0. Host, mail and ids removed. Reported to the coordinator through the book session. Rows 1 to 11 were predicted before the result (partial prediction on row 6); rows 12 to 17 were not. Rows 13 to 17 were run by the coordinator session in the owner's terminal, on the owner's request, with a personal CLI profile (name not recorded here: use your own, `<your-profile>`).

| # | Workspace | Command | Result | Exact text / data |
|---|---|---|---|---|
| 1 | company workspace (account A) | `bundle validate -t dev --profile <p>`, lab 00 | ok | `Validation OK!` |
| 2 | company workspace (account A) | `bundle deploy -t dev --var="greeting=Ciao"`, lab 00 | FAILED | `Files: 4 uploaded`, then job creation refused: organization "has been cancelled or is not active yet" (403 PERMISSION_DENIED) on `POST /api/2.2/jobs/create`. Not a bundle problem: upload and login worked |
| 3 | personal Free Edition | `validate`, `deploy --var="greeting=Ciao"`, `bundle run hello_job`, lab 00 | ok | three commands OK: the CLI and bundles run on Free Edition |
| 4 | personal Free Edition | `destroy`, lab 00 | ok | output not recorded |
| 5 | personal Free Edition | `build_academy_bundle.py --tier core --pipeline 05` | ok | bundle `academy_core` built |
| 6 | personal Free Edition | `bundle deploy -t dev --var="catalog=main"` (big bundle) | FAILED | `uv` not recognised during `uv build --wheel` (the build starts it in `cmd`: `uv` must be on the PATH of the process). Then `Catalog 'main' does not exist. (404 CATALOG_DOES_NOT_EXIST)` |
| 7 | personal Free Edition | `databricks catalogs list` | info | `system`, `samples`, `workspace`: the writable catalog is `workspace` |
| 8 | personal Free Edition | `bundle deploy -t dev --var="catalog=workspace"` | ok | `Resources: 9 created, 9 changed, 0 deleted, 0 unchanged`. No `Deployment complete!` line. Module 02 grants were created: the group `account users` exists. The failed first deploy had already created 9 jobs |
| 9 | personal Free Edition | `bundle summary` | info | 11 jobs, 1 pipeline, 2 schemas, 2 volumes. Declared schemas were named `dev_<user>_academy_dev_m02` and `..._m10` (development prefix applied) while jobs used `academy_dev_mNN`. Fixed in the generator, see NAMING_STANDARD.md |
| 10 | personal Free Edition | `bundle run m00_hello_job` | ok | `TERMINATED SUCCESS` in about 30 s; log: `Hello from the Academy! target=dev catalog=workspace schema=academy_dev_m00` |
| 11 | personal Free Edition | `bundle destroy -t dev --var="catalog=workspace"` (asks to confirm, answered `y`) | ok | `Destroy: 16 deleted`: 11 jobs, 1 pipeline, 2 declared schemas, 2 volumes. CLI warnings: "Any underlying data may be lost" for schemas; managed volume files are deleted from cloud storage within 30 days; for the pipeline, the CLI WARNING says managed streaming tables and materialized views are deleted (`cascade_on_destroy: false` keeps them); that is the warning text, not something checked in this row, and rows 26 to 28 observed that the pipeline tables and views **stayed** after `destroy`; all files under `.bundle/academy_core/dev` are deleted. No `complete` line |
| 12 | personal Free Edition | job `academy_chain` of the big bundle (after the rename, via `bundle run`) | ok | the owner reported the chain finished successfully; no per-module detail was recorded |
| 13 | personal Free Edition | `bundle deploy` + `bundle run m04_land_and_ingest`, `m08_orders_tx`, `m15_build_gold` (naming phase 2, run by the coordinator session from the owner's terminal) | ok | schemas `dev_landing`, `dev_bronze`, `dev_silver`, `dev_gold_sales` with no user name in them (`experimental.skip_name_prefix_for_schema` works on CLI 1.14.0); 04: 150 rows in `dev_bronze.partner_orders`; 08: comments and tags applied to the three `pos_*` tables; 15: `store_order` 500 rows. The SQL share steps of 15 were not run |
| 14 | personal Free Edition | `bundle run m05_orders_pipeline` (first form) | FAILED | `PARSE_SYNTAX_ERROR` at or near `||` (line 2, pos 28) in `CREATE FLOW web_customer_cdc_flow AS AUTO CDC INTO IDENTIFIER(:silver_schema || '.web_customer')`. `IDENTIFIER(:p || '.name')` is not accepted in `AUTO CDC INTO` |
| 15 | personal Free Edition | same pipeline after switching the SQL to `${silver_schema}.web_customer` with the schema names in the pipeline `configuration` | ok | update `COMPLETED`: bronze, silver (AUTO CDC) and gold flows `COMPLETED`; job `m05_apply_governance` TERMINATED SUCCESS (comments and 4 tags on `web_order`, `web_customer`, `web_revenue_by_city`) |
| 16 | personal Free Edition | deploy with `--pipeline 06`, `bundle run m06_medallion_run`, then again with `--params batch=2` | ok | deploy replaced the 05 pipeline, volume and jobs with the 06 ones and created `dev_gold_shared`; both runs TERMINATED SUCCESS (about 2.5 min each); governance applied to 8 tables including `dev_silver.order` (backticks work); the second run re-applied tags without error |
| 17 | personal Free Edition | `bundle destroy -t dev --auto-approve` (from the bundle built with `--pipeline 06`) | ok | `Destroy: 23 deleted`: jobs, the 06 pipeline, 7 declared schemas, 4 volumes. The tables written by jobs into declared schemas (`dev_bronze.partner_orders`, `dev_silver.pos_order`, ...) went with the schemas: `schemas get` says the five layer schemas do not exist. Left behind: the schemas `dev_sandbox_m01`, `m03`, `m04`, `m05`, `m07`, `m08`, `m09`, `m15` created by earlier job runs (not declared by the bundle) |
| 18 | personal Free Edition | base bundle (2 schemas), then the standalone lab 04 on top | FAILED | `SCHEMA_ALREADY_EXISTS: Schema 'dev_bronze' already exists`: two bundles cannot declare the same schema |
| 19 | personal Free Edition | module 04 without schema declarations, deploy + `bundle run` | ok | created the job and the volume only; `TERMINATED SUCCESS` in about 70 s |
| 20 | personal Free Edition | `bundle destroy` of the module, then of the base | ok | module destroy leaves the base schemas and the table `dev_bronze.partner_orders`; base destroy: `Destroy: 2 deleted` |
| 21 | personal Free Edition | `base/` bundle: `academy_config.py --apply` (config with `bronze: bronze_raw`), `bundle deploy -t dev` with no `--var`, then `bundle destroy` | ok | created 5 schemas: `dev_bronze_raw`, `dev_gold_sales`, `dev_gold_shared`, `dev_landing`, `dev_silver` (names from the config file, no user name); `Destroy: 5 deleted`; nothing left |
| 22 | personal Free Edition | module 04 on the base bundle: base deploy, module deploy (schemas not declared), `bundle run land_and_ingest` | FAILED first | `Cannot read the python file .../src/land_files.py`: the module deploy uploaded 4 files, not 6. Cause: stale local `sync-snapshots` from an earlier deploy + destroy. Deleting `.databricks/bundle/dev/sync-snapshots` and deploying again uploaded 6 files |
| 23 | personal Free Edition | same, after the fix | ok | job succeeded, `workspace.dev_bronze.partner_orders` 150 rows. Cleanup in the documented order: module destroy (2 deleted), `databricks tables delete` of the table, base destroy (5 deleted); no `dev_` layer schema left |
| 24 | personal Free Edition | module 08 on the base bundle: base deploy, module deploy (wheel via uv, schemas not declared), `bundle run orders_tx` (transform, check, apply_governance) | ok | `TERMINATED SUCCESS` after several minutes (serverless environment build); tables `dev_bronze.pos_orders`, `dev_silver.pos_order`, `dev_gold_sales.pos_daily_revenue` with comments and tags. Cleanup: module destroy (1 deleted), `databricks tables delete` x3, base destroy (5 deleted); nothing left |
| 25 | personal Free Edition | module 15 on the base bundle: base deploy, module deploy (schema `gold_sales` not declared), `bundle run build_gold` | ok | `TERMINATED SUCCESS` in about 40 s, `Built store_order (500 rows) in workspace.dev_gold_sales`. Cleanup: module destroy (job removed), `databricks tables delete`, base destroy (5 deleted); nothing left. The SQL share steps were still not run |
| 26 | personal Free Edition | module 05 on the base bundle: base deploy, module deploy (volume, 2 jobs, pipeline; schemas not declared), `generate_landing`, pipeline update, `apply_governance` | ok | landing job `TERMINATED SUCCESS`; pipeline update COMPLETED (bronze, silver AUTO CDC, gold `web_revenue_by_city`); governance applied on 3 tables (comments and 4 tags each). `bundle destroy` (4 deleted) removed pipeline, jobs and volume but **left the 5 tables** the pipeline wrote in the base schemas; dropped by hand |
| 27 | personal Free Edition | module 06 on the base bundle (uses `gold_shared` too): deploy, `medallion_run` batch 1, then `--params batch=2` | ok | both runs `TERMINATED SUCCESS`. `bundle destroy` (3 deleted) left 10 tables in `dev_bronze`, `dev_silver`, `dev_gold_sales`, `dev_gold_shared`; dropped by hand; base destroy (5 deleted); nothing left |
| 28 | personal Free Edition | module 99 (capstone) on the base bundle, first real run: base deploy, module deploy (volume, pipeline, job; schemas not declared), `bundle run great_work_run` (land files, refresh pipeline, governance, publish metrics) | ok | `TERMINATED SUCCESS`; 11 tables and views in the base schemas, e.g. `dda_customer` 8 rows, `dda_daily_revenue` 21 rows, `dda_revenue_metric` defined. `bundle destroy` (3 deleted) left all 11 tables and views; dropped by hand; base destroy (5 deleted); nothing left. Step 8 (system tables) and prod not run |
| 29 | personal Free Edition | module 03 standalone (schema `dev_sandbox_m03` from `env_prefix`): `bundle deploy -t dev`, `bundle run delta_lifecycle`, `bundle destroy`, then `databricks schemas delete --force` | ok | run `TERMINATED SUCCESS`: 1000 rows, 1070 after the MERGEs, column `coupon` added, history versions 0 to 3. `destroy`: 1 deleted (the job); the schema `dev_sandbox_m03` and the table `orders` **stayed** (they are created by SQL in the job, not by the bundle) and were removed by hand |
| 30 | personal Free Edition | module 01 standalone: deploy, `bundle run explore_trips`, destroy | ok | `TERMINATED SUCCESS` in about 25 s; table `dev_sandbox_m01.trips_by_zip`. `destroy`: 1 deleted; schema and table stayed (job-created), removed by hand. The schema `dev_sandbox_m01` already existed from the first big test (row 17) |
| 31 | personal Free Edition | module 09 standalone: deploy (2 resources: job and its permissions), `bundle run generate_data`, destroy | ok | `TERMINATED SUCCESS` in about 25 s, `Wrote 1000 synthetic rows to workspace.dev_sandbox_m09.orders` (catalog and schema in backticks in the log). `destroy`: 1 deleted; schema and table stayed, removed by hand. The schema already existed from the first big test |
| 32 | personal Free Edition | module 10 standalone (the bundle declares the schema `dev_sandbox_m10` and a volume, with `experimental.skip_name_prefix_for_schema`): plan, deploy (4 created), `bundle run orders_pipeline`, destroy | ok | job succeeded; schema name exactly `dev_sandbox_m10` (no user name); tables `orders_raw`, `revenue_by_product` and volume `landing` inside. `destroy`: 3 deleted (job, schema, volume); the schema was gone with its tables, nothing left |
| 33 | personal Free Edition | `base/` and module 04 with `academy_config.py --apply` (config has `env_prefix: zz_`), profile only from the environment variable `DATABRICKS_CONFIG_PROFILE`, **no `--profile` and no `--var`**: `deploy`, `deploy`, `bundle run land_and_ingest` | ok | the override file was read by `deploy` and by `run`: the table is `workspace.zz_bronze.partner_orders` (150 rows). Cleanup: module destroy (2 deleted), table deleted, base destroy (5 deleted); no `zz_` schema left |
| 34 | personal Free Edition | `bundle validate` in `base/` with NO profile and no environment variable | FAILED | the CLI fell back to the default profile of the machine and failed to sign in (`invalid_grant`), before doing anything. Lesson: always set the profile (flag or `DATABRICKS_CONFIG_PROFILE`); never rely on the default one |
| 35 | personal Free Edition | module 15 SQL steps via the SQL statements API (serverless warehouse): `01_document.sql` (column comment, 4 tags, `system.certification_status`), `02_share.sql` (`CREATE SHARE`, `ALTER SHARE ... ADD TABLE ... AS gold_sales.store_order`, `CREATE RECIPIENT ... USING ID` with the id of the own metastore, `GRANT SELECT ON SHARE`) | ok after one fix | 01: all statements ok, including `certified`. 02: `ADD TABLE` first failed `PERMISSION_DENIED: ... grant yourself USE_CATALOG / USE_SCHEMA`; after granting both to the user it worked and `SHOW ALL IN SHARE` listed `gold_sales.store_order`. Recipient with own metastore id created, grant listed. `03_recipient_side.sql` not run: `SHOW PROVIDERS` was empty (needs a second metastore). Cleanup: REVOKE, DROP SHARE, DROP RECIPIENT, revoke the two grants, drop table, destroy module and base; nothing left |
| 36 | personal Free Edition | module 16 after the review fix (`experimental.skip_name_prefix_for_schema`, default catalog `workspace`): `bundle deploy -t dev` with `DATABRICKS_CONFIG_PROFILE`, then `sql/01_table_and_quality.sql` through the SQL statements API | ok | schema is `workspace.gov_lab_dev` (no user name). Table created, 3 rows inserted, CHECK constraint added, the insert with `country = 'XX'` was rejected with `DELTA_VIOLATE_CONSTRAINT_WITH_VALUES`, column comment ok. Steps 6 onwards (governed tags, ABAC, certification, lineage) not run. Cleanup: `bundle destroy` (1 deleted); nothing left |
| 37 | personal Free Edition | module 05 on the base bundle, generator run TWICE: first `generate_landing` and pipeline update, counts; then `generate_landing` again and a second update, counts | ok (finding) | first update: `web_orders` 202, `web_customer_events` 25, `web_order` (silver) 200. After the second generator run and a second update: 404, 50 and 400. The generator rewrites the files under new names, Auto Loader reads them as new files, so everything doubles. That is how streaming ingestion works, not a pipeline bug. The README now says: run the generator once per clean start. Cleanup: three tables dropped by hand, `destroy` of lab and base; nothing left |
| 38 | personal Free Edition | module 07 standalone: `bundle validate`, `deploy`, `run daily_orders` with defaults, `run ... --params run_mode=full`, then a deliberate failure (`--fail-region west` added to the nested task), `validate -t prod`, `destroy` | ok | validate OK, deploy 1 resource created, both runs `SUCCESS` (so `environment_version: "2"` is accepted). `orders` 500 rows, `summary_north` one row (121 orders). With `west` broken: `per_region` FAILED, `publish` UPSTREAM_FAILED, `alert_on_failure` SUCCESS, `full_reload_notice` EXCLUDED, `ingest` and `check_mode` SUCCESS. `validate -t prod`: 1 warning, 2 recommendations. Not checked: which tasks ran in the `run_mode=full` run (only the final state was read), the failure e-mail, Repair run in the UI. `destroy` deleted the job; the schema `dev_sandbox_m07` stayed (created by SQL) and was dropped by hand |
| 39 | personal Free Edition | module 12: first try with the shipped default catalog `main`; then with default `workspace`: `deploy`, `run refresh_checked_orders`, `sql/05` event log, the SQL of part A, `destroy` | first FAILED, then ok | with `main`: `Catalog 'main' does not exist (404 CATALOG_DOES_NOT_EXIST)`, the pipeline was not created and `bundle run` said "not yet deployed". The default is now `workspace` (also in modules 11 and 14). With `workspace`: job `TERMINATED SUCCESS`, `orders_checked` 172 rows as predicted; event log: `has_store` 180 passing / 20 failing, `amount_positive` 172 / 28. Part A on Free Edition: `system.access.audit` and `system.access.column_lineage` queries ran and returned no rows; `system.billing` (with `list_prices`) and `system.lakeflow.job_run_timeline` returned rows (job runs with ERROR states from earlier tests). So system tables are readable here, at least these four. The deliberate failure step was NOT completed: the CLI lost the connection while waiting (`unexpected EOF`) and `destroy` ran while the update was still running. `destroy` deleted 2 resources but `DROP SCHEMA ... CASCADE` failed until the materialized view `orders_checked` was dropped by hand; then nothing was left |
| 40 | personal Free Edition | module 14 steps 2 to 6: `bundle validate`, `deploy`, `run build_gold`, metric view query with `MEASURE()`, `DESCRIBE TABLE`, then `destroy` | ok | job `TERMINATED SUCCESS`: `Built gold_orders (2000 rows), gold_stores (4 rows) and view revenue_metrics in workspace.genie_lab_dev`. The metric view answers: Napoli 516, Bologna 504, Torino 505, Palermo 475 orders (sum 2000). Column comments present. So the metric view creation works on `environment_version: "2"` here. Not run: steps 7 to 11 (Genie Agent, dashboard, `bundle generate`, the break-it step): they need the UI. `destroy`: 1 deleted; the view and schema were dropped by hand; nothing left |
| 41 | personal Free Edition | module 13 steps 3 to 7 and 9: `validate`, `plan`, `deploy`, `run tagged_job`, the three queries of `sql/cost_questions.sql`, `destroy`; then again with `--var="team_group=users"` | first FAILED, then ok | with the default group: `plan` lists policy, policy permissions and job; `deploy` fails with `Principal: GroupName(data-engineers) does not exist (404 RESOURCE_DOES_NOT_EXIST)` on the policy permission (groups present: `admins`, `users`). The job still ran: `TERMINATED SUCCESS`, prints the one line. Queries: Q1 (per SKU) and Q3 (per job id) returned rows from earlier tests; Q2 (by `cost_center`) returned no rows, as the README says it may; usage of this run was not waited for (billing rows can take up to 12 hours). With `team_group=users`: 3 resources created and the policy definition holds the two rules (`autotermination_minutes` max 60 default 30; `custom_tags.cost_center` allowlist of two values). Not run: steps 8 and 10 (wait for billing), 11 (service principal, needs account admin), 12 (secrets). `destroy`: 2 deleted each time; no policy left |
| 42 | personal Free Edition | module 16 SQL steps 5 to 10 and cleanup, each statement of `sql/01` to `05` and `99` run through the SQL statements API after `bundle deploy -t dev` | partly ok | `01`: as in row 36. `02`: `CREATE GOVERNED TAG gov_lab_pii` ok, the column tag ok and visible in `information_schema.column_tags`. `03`: the masking function was created, but `CREATE OR REPLACE POLICY ... TO account users EXCEPT pii_readers` FAILED with `PRINCIPAL_DOES_NOT_EXIST.POLICY_PRINCIPAL_DOES_NOT_EXIST`: `Could not find principal with name pii_readers. For a group, use an account-level group. Workspace-local groups are unsupported.` (Free Edition has no account console, so the group cannot be created; the policy was never tested, `SHOW POLICIES` returned nothing; the unmasked email stayed readable). `04`: `SET TAG ... system.certification_status = certified` ok (then `deprecated`, as the file does). `05`: the downstream table was created; the lineage query ran and returned no rows right away (lineage can take time). Not run: Catalog Explorer search for `certificationStatus:certified`, Impact analysis, anomaly monitor. Cleanup: `DROP POLICY` failed because no policy existed (expected); governed tag, function and tables dropped; `destroy` 1 deleted; nothing left |
| 43 | personal Free Edition | module 17: offline steps (`pytest`, `evaluate_offline.py`, deliberate break, `policy_check.py` in three cases), then dev bundle: `validate`, `plan`, `deploy`, `run agent_eval_gate`, `destroy`, several attempts | ok after three fixes | offline: 15 passed, gate 1.00 (exit 0); with `"refund"` changed to `"refunds"`: accuracy 0.88, `GATE FAILED`, exit 1 (restored); policy: forbidden paths reported (`tools/policy_check.py`, `policy/AGENTS.template.md`), `permissions:` caught only with `--diff`, a clean change passes. Bundle, attempt 1: `validate` failed because the variable `agent_sp` had no value in dev (it is used only by prod): now set to an empty string in the dev target. Attempt 2: 5 resources created (schema, experiment `/Workspace/Shared/...`, job, permissions); the schema was named `dev_<user>_agent_factory_dev`: `experimental.skip_name_prefix_for_schema: true` added. The job failed with `NameError: name '__file__' is not defined` (serverless `spark_python_task`): `evaluate_offline.py` now looks for its folder through `argv[0]` or the working directory. Attempt 3 failed with `SystemExit: 0` (the serverless runner reports even `sys.exit(0)` as an error): the script now exits only on failure. Last attempt: job `TERMINATED SUCCESS`, `accuracy=1.00 threshold=0.90`, `GATE PASSED`; schema `workspace.agent_factory_dev`. `destroy`: 3 deleted each time; no schema left. Not run: `validate -t prod` with a real service principal (without `agent_sp` it errors, as designed), GitHub workflows, OIDC, Agent Bricks |
| 44 | personal Free Edition | module 99 in prod: `base` `validate` and `deploy -t prod`; module 99 `validate`, `plan`, `deploy -t prod`; `run great_work_run -t prod` (batch 1); counts; `DROP` of the views and tables; `destroy -t prod` of module 99 and then of the base. Commands shown live in the Terminal panel | ok | base: 1 warning and 2 recommendations on `validate` (permissions of the deploying identity, `workspace.root_path`), no error; deploy ok. Module 99: plan `5 to add` (job, pipeline, volume and their permissions), deploy `5 created`, job name without `[dev ...]`. Run `TERMINATED SUCCESS` (from 09:36 to 09:39): `land_files` wrote 40 order rows and 8 customer rows into `/Volumes/workspace/landing/capstone_feed/...`; `apply_governance` set comments and 4 tags on 8 tables; `publish_metrics`: `dda_order_fact` 37 rows, `dda_customer` 8, `dda_daily_revenue` 21, metric view defined. Counts: `silver.dda_order` 37, `silver.dda_order_rejected` 3. Schemas `landing`, `bronze`, `silver`, `gold_sales`, `gold_shared` (no `dev_`). Cleanup: all `DROP VIEW` / `DROP MATERIALIZED VIEW` / `DROP TABLE` forms of the README ran `OK`; `destroy` module 99: 3 deleted; `destroy` base: 5 deleted; only `default` and `information_schema` left. Not checked: the paused schedule, batch 2 in prod, step 8 system tables for this lab |

What these rows settle:

- `Deployment complete!` is not in the CLI 1.14.0 output, neither for deploy nor for destroy.
- `destroy` deletes the declared schemas and volumes, and the tables that jobs wrote into those schemas (rows 11 and 17). Schemas created only by jobs (`dev_sandbox_*`) stay.
- In pipeline SQL, `${key}` substitution of `configuration` works for table names; `IDENTIFIER(:p || '.name')` fails in `AUTO CDC INTO` (rows 14, 15).
- Development prefix on declared schemas: observed (row 9).
- The default catalog `main` does not exist on this Free Edition workspace; `workspace` does (rows 6, 7).
- `uv` must be on the PATH of the process that runs `databricks bundle deploy` (row 6).
- `-t dev` together with `--profile` was accepted by CLI 1.14.0 in every command. The bundle-commands page still recommends `--profile` without `--target`.

Not run yet: the steps of m99 that need system tables, batch 2 in prod and the paused schedule (the prod target itself ran, row 44); step 03 of m15 (recipient side, needs a second metastore); tiers `ops` and `capstone`; module 11; module 17 prod, GitHub and OIDC parts; module 13 steps 8, 10 to 12; module 14 steps 7 to 11 (UI); module 12 deliberate-failure step (row 39); module 16: ABAC policy (needs an account group), UI steps, anomaly monitor (rows 36, 42); orphan schemas after destroy (check in Catalog).
