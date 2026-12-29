# Lab: a pipeline as a bundle resource (module 05)

You will deploy a bundle with two resources: a small **job** that writes synthetic files into a Unity Catalog volume, and a
**pipeline** that reads them (Auto Loader), cleans orders with expectations, applies a customer change feed with AUTO CDC and builds a
materialized view. All data is synthetic. Every command carries `--profile <your-profile>`: replace the placeholder with a profile
you created yourself (module 00). Never put a host, token or secret in this folder.

## Prerequisites
- Databricks CLI installed, a recent release (`databricks -v`). Docs: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A logged-in profile: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog and serverless compute, and a catalog where you can create a schema and a volume (default `main`; to change it, pass `--var="catalog=<your-catalog>"` on every command).
- Free Edition: serverless pipelines fit the documented limit "One active pipeline per pipeline type". Whether the CLI and bundles work on
  Free Edition is **not documented** (UNVERIFIED): try it, and if it fails paste `src/pipeline/*` into the pipeline editor instead.

## Files
- `databricks.yml`: variables `catalog`, `schema`; targets `dev` (mode development) and `prod` (mode production).
- `resources/landing_job.yml`: job that creates the schema and volume `landing`, and writes JSON files.
- `resources/orders_pipeline.yml`: the pipeline. Serverless, Python and SQL source files, `configuration.landing_path`.
- `src/pipeline/orders.py`: bronze streaming tables, silver table with 3 expectations.
- `src/pipeline/customers.sql`: AUTO CDC flow (SCD type 1) and a materialized view.

## Steps
1. `cd modules/05-pipelines/lab`
2. Validate: `databricks bundle validate --profile <your-profile>`
   Expected: a summary with the bundle name `pipelines_05_lab`, target `dev`, and `Validation OK!`.
   If your CLI is older than the docs and complains about a key, note it and see `sources.yml`.
3. Deploy to dev: `databricks bundle deploy --profile <your-profile>`
   Expected: files uploaded, job and pipeline created. In dev mode names get the prefix `[dev <your user>]`, and the pipeline is deployed with `development: true`.
4. Generate the landing files: `databricks bundle run generate_landing --profile <your-profile>`
   Expected: the run ends with success and prints `Wrote synthetic files under /Volumes/<catalog>/pipelines05_dev/landing`.
5. Run the pipeline: `databricks bundle run orders_pipeline --profile <your-profile>`
   Expected: update completes. Tables in `<catalog>.pipelines05_dev`: `orders_bronze` (202 rows), `orders_silver` (200 rows),
   `customers_bronze` (25 rows), `customers_current` (18 rows: 20 inserts, 2 deleted), `revenue_by_city`.
6. Look at quality: open the pipeline (`databricks bundle open orders_pipeline --profile <your-profile>`), Tables tab, **View data quality**
   on `orders_silver`: the two bad rows (null `order_id`, negative `amount`) show as dropped.
7. Look at CDC: `SELECT * FROM <catalog>.pipelines05_dev.customers_current ORDER BY customer_id;` Customers 11 and 12 are gone, customers 2, 5, 7 have their updated city.
8. Break it on purpose: change `expect_or_drop("positive_amount", ...)` to `expect_or_fail`, deploy and run again. Expected: the update fails and rolls back. Change it back.
9. Full refresh (reprocesses everything): `databricks bundle run orders_pipeline --full-refresh-all --profile <your-profile>`. Check the flag with `databricks bundle run --help` on your CLI version.
10. Prod target: `databricks bundle deploy --target prod --profile <your-profile>`, run the job and the pipeline with `--target prod`. Prod uses the schema `pipelines05_prod` and `development: false`.
11. Clean up: `databricks bundle destroy --target dev --profile <your-profile>` (and `--target prod`). The schema and volume were created by the job, not by the bundle: drop them with
    `DROP SCHEMA <catalog>.pipelines05_dev CASCADE` when you are done.

## Notes
- The expected row counts come from the fixed seed in `src/generate_landing.py` (200 good orders + 2 bad; 20 customers, 3 updates, 2 deletes).
  They were derived from the generator, not from a live run: if your numbers differ, trust the run and tell us.
- `edition` and `development` are not set in the pipeline resource: serverless pipelines require ADVANCED edition, and the target `mode` sets `development`.
