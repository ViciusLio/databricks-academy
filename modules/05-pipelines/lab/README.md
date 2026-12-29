# Lab: a pipeline as a bundle resource (module 05)

You will deploy a bundle with two resources: a small **job** that writes synthetic files into a Unity Catalog volume, and a
**pipeline** that reads them (Auto Loader), cleans orders with expectations, applies a customer change feed with AUTO CDC and builds a
materialized view. All data is synthetic. Every command carries `--profile <your-profile>`: replace the placeholder with a profile
you created yourself (module 00). Never put a host, token or secret in this folder.

## Prerequisites
- The **base bundle** deployed first (`base/` in the repo root, README there): it creates the layer schemas. This lab only uses them. For the prod step, deploy the base with `-t prod` too.
- Optional: `academy.config.yml` and `python scripts/academy_config.py --apply` (repo root) so you do not type `--var` for catalog and prefix.
- Databricks CLI installed, a recent release (`databricks -v`). Docs: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A logged-in profile: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog and serverless compute, and a catalog where you can create a schema and a volume (default `workspace`, the catalog we could write to on Free Edition; to change it, pass `--var="catalog=<your-catalog>"` on every command).
- Free Edition: serverless pipelines fit the documented limit "One active pipeline per pipeline type". Whether the CLI and bundles work on
  Free Edition is **not documented** (UNVERIFIED): try it, and if it fails paste `src/pipeline/*` into the pipeline editor instead.

## Files
- `databricks.yml`: variables `catalog` (default `workspace`) and `env_prefix` (`dev_` in dev, empty in prod); targets `dev` (mode development) and `prod` (mode production). Names follow [the naming standard](../../../docs/NAMING_STANDARD.md): the lab writes to the layer schemas `<env_prefix>landing`, `<env_prefix>bronze`, `<env_prefix>silver` and `<env_prefix>gold_sales`, so dev uses `dev_bronze` and so on (no user name: `experimental.skip_name_prefix_for_schema`).
- `resources/data.yml`: the volume `landing.web_feed` only. The four schemas come from the base bundle (a second bundle declaring them fails with `SCHEMA_ALREADY_EXISTS`, tested).
- `resources/landing_job.yml`: job `generate_landing` (writes JSON files) and job `apply_governance` (column comments and tags, run after the pipeline).
- `resources/orders_pipeline.yml`: the pipeline. Serverless, Python and SQL source files; `configuration` for Python and `parameters` for SQL carry the schema names.
- `src/pipeline/orders.py`: bronze streaming tables (`bronze.web_orders`, `bronze.web_customer_events`), silver table `silver.web_order` with 3 expectations.
- `src/pipeline/customers.sql`: AUTO CDC flow (SCD type 1) into `silver.web_customer` and a materialized view `gold_sales.web_revenue_by_city`. Names are written `${schema}.table` (pipeline `configuration` values).
- `src/apply_governance.py`: column comments and tags (proposed names `domain`, `owner`, `classification`, `pii`) on the silver and gold tables.

## Steps
1. `cd modules/05-pipelines/lab`
2. Validate: `databricks bundle validate --profile <your-profile>`
   Expected: a summary with the bundle name `pipelines_05_lab`, target `dev`, and `Validation OK!`.
   If your CLI is older than the docs and complains about a key, note it and see `sources.yml`.
3. Deploy to dev: `databricks bundle deploy --profile <your-profile>`
   Expected: files uploaded, job and pipeline created. In dev mode names get the prefix `[dev <your user>]`, and the pipeline is deployed with `development: true`.
4. Generate the landing files: `databricks bundle run generate_landing --profile <your-profile>`
   Expected: the run ends with success and prints `Wrote synthetic files under /Volumes/<catalog>/dev_landing/web_feed`.
5. Run the pipeline: `databricks bundle run orders_pipeline --profile <your-profile>`
   Expected: update completes. Tables: `<catalog>.dev_bronze.web_orders` (202 rows), `<catalog>.dev_bronze.web_customer_events` (25 rows), `<catalog>.dev_silver.web_order` (200 rows),
   `<catalog>.dev_silver.web_customer` (18 rows: 20 inserts, 2 deleted), `<catalog>.dev_gold_sales.web_revenue_by_city`.
   **Run the generator once per clean start.** Seen on a real run (2026-12-29): a second `generate_landing` writes the files again under new names, Auto Loader reads them as new files, and the next update shows `web_orders` 404, `web_customer_events` 50 and `web_order` 400 (everything doubled). That is how streaming ingestion works, not a bug in the pipeline; to start over, drop the three tables, empty the volume folders (or destroy and redeploy) and run the generator once.
   **First thing to check:** the pipeline SQL writes names as `${silver_schema}.web_customer`, a text substitution of the pipeline `configuration` (the [parameters page](https://docs.databricks.com/aws/en/ldp/parameters) lists `${key}` for SQL). Our first real run (2026-12-29) showed that `IDENTIFIER(:silver_schema || '.web_customer')` is rejected in `AUTO CDC INTO` (PARSE_SYNTAX_ERROR at `||`), which is why the lab uses `${...}`. The `${...}` form is not yet confirmed by a run: if the update rejects it, write down the exact error.
6. Look at quality: open the pipeline (`databricks bundle open orders_pipeline --profile <your-profile>`), Tables tab, **View data quality**
   on `web_order`: the two bad rows (null `order_id`, negative `amount`) show as dropped.
7. Look at CDC: `SELECT * FROM <catalog>.dev_silver.web_customer ORDER BY customer_id;` Customers 11 and 12 are gone, customers 2, 5, 7 have their updated city.
8. Break it on purpose: change `expect_or_drop("positive_amount", ...)` to `expect_or_fail`, deploy and run again. Expected: the update fails and rolls back. Change it back.
9. Full refresh (reprocesses everything): `databricks bundle run orders_pipeline --full-refresh-all --profile <your-profile>`. Check the flag with `databricks bundle run --help` on your CLI version.
10. Prod target: `databricks bundle deploy --target prod --profile <your-profile>`, run the job and the pipeline with `--target prod`. Prod uses the schemas without prefix (`bronze`, `silver`, `gold_sales`) and `development: false`.
11. Comments and tags: run `databricks bundle run apply_governance --profile <your-profile>` (after the pipeline update). Then check in Catalog, on `dev_silver.web_order`: the table comment (from the pipeline), the column comments and the tags `domain`, `owner`, `classification`, `pii`; or `SELECT * FROM <catalog>.information_schema.table_tags WHERE schema_name = 'dev_silver';` (the tags page lists `INFORMATION_SCHEMA.TABLE_TAGS`). Run the job a second time: the script clears its own tag keys before setting them, because `SET TAG` raises an error when the key exists (SET TAG page). Whether that works on a serverless job is **untested**; write down any error.
12. Clean up: `databricks bundle destroy --target dev --profile <your-profile>` (and `--target prod`). This removes the pipeline, the two jobs and the volume. **The tables the pipeline created stay** in the base schemas (tested, 2026-12-29): drop them yourself (SQL editor), for example `DROP TABLE IF EXISTS <catalog>.dev_bronze.web_orders;` and the same for `dev_bronze.web_customer_events`, `dev_silver.web_order`, `dev_silver.web_customer`, `dev_gold_sales.web_revenue_by_city`. Destroy the base bundle last, when you are done with the whole Academy.

## Notes
- Table names changed in phase 2 of the naming standard (before: one schema with `orders_bronze`, `orders_silver`, `customers_current`, `revenue_by_city`). The expected row counts come from the fixed seed in `src/generate_landing.py` (200 good orders + 2 bad; 20 customers, 3 updates, 2 deletes).
  They were derived from the generator, not from a live run: if your numbers differ, trust the run and tell us.
- `edition` and `development` are not set in the pipeline resource: serverless pipelines require ADVANCED edition, and the target `mode` sets `development`.
