# Lab: an orders dataset, bronze to gold

You will take a **synthetic** orders feed end to end: raw JSON files in a Unity Catalog volume, a bronze layer, a silver layer that cleans
and applies changes (SCD Type 1 for orders, SCD Type 2 for customers), and a small gold layer for dashboards. Two batches of files simulate
"day 1" and "day 2", so you can watch late data, deletes and bad rows being handled.

Nothing here uses real data. Every command carries `--profile <your-profile>`: replace the placeholder with a profile name you created
yourself (see module 00). Never paste a host, token or secret into a file in this folder.

## What is in the folder

| File | What it does |
|---|---|
| `databricks.yml` | Bundle name, variables (`catalog`, `env_prefix`), targets `dev` and `prod`, `experimental.skip_name_prefix_for_schema` |
| `resources/medallion.yml` | The landing volume `shop_changes`, the pipeline and a three-task job (land files, refresh the pipeline, apply comments and tags) |
| `src/apply_governance.py` | Column comments and tags on the silver and gold tables (proposed tag names `domain`, `owner`, `classification`, `pii`) |
| `src/land_files.py` | Writes the synthetic JSON files for batch 1 or batch 2 into the volume |
| `src/transformations/01_bronze.sql` | Two streaming tables: raw orders and raw customers, everything as `STRING` |
| `src/transformations/02_silver.sql` | Typed + checked orders, quarantine table, `AUTO CDC` SCD1 for orders, SCD2 for customers |
| `src/transformations/03_gold.sql` | A customer dimension, an orders fact and two aggregates (materialized views) |

## Prerequisites
- The **base bundle** deployed first (`base/` in the repo root, README there): it creates the layer schemas. This lab only uses them. For the prod step, deploy the base with `-t prod` too.
- Optional: `academy.config.yml` and `python scripts/academy_config.py --apply` (repo root) so you do not type `--var` for catalog and prefix.
- Databricks CLI installed. The docs' tutorial for pipeline bundles asks for CLI 0.283.0 or above (check `databricks -v`), so use a recent release.
  Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A profile logged in: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog, **serverless** jobs and pipelines, and a catalog where you can create schemas and volumes.
- Free Edition: the docs list Lakeflow pipelines (one active pipeline per type) and serverless compute, but say nothing about the CLI or bundles
  (UNVERIFIED). Test it before you promise it to anyone.

## Steps

1. Go to the lab folder: `cd modules/06-medallion/lab`
2. Read the files in the order of the table above. Find: the two variables, the schema names (they follow [the naming standard](../../../docs/NAMING_STANDARD.md): the layer, with `dev_` in front in dev, no user name), the pipeline `parameters`, the job `batch` parameter.
3. Pick your catalog. The default is `workspace` (the catalog we could write to on Free Edition); if your workspace uses another one, add `--var="catalog=<your-catalog>"` to every command below.
4. Validate (no deployment):
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: a short summary and `Validation OK!`.
5. Deploy to dev:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test). The schemas, the volume, the pipeline and the job now exist. In development mode the pipeline and job names get the
   `[dev <your-short-name>]` prefix. The schemas are named `dev_landing`, `dev_bronze`, `dev_silver`, `dev_gold_sales` and `dev_gold_shared`, without your name, because of `skip_name_prefix_for_schema` (check the names in Catalog Explorer; this key is `experimental`).
6. **Day 1**: land batch 1 and refresh the pipeline (the job does both, in order):
   ```
   databricks bundle run medallion_run -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the CLI prints a run URL and waits. Task `land_files` prints `Wrote 40 rows to .../orders/orders_batch1.json` and
   `Wrote 8 rows to .../customers/customers_batch1.json`; task `refresh_pipeline` runs one pipeline update; task `apply_governance` adds column comments and tags.
   **First thing to check:** the pipeline SQL writes names as `${silver_schema}.`order``, a text substitution of the pipeline `configuration` (the [parameters page](https://docs.databricks.com/aws/en/ldp/parameters) lists `${key}` for SQL). The first real run of module 05 (2026-12-29) showed that `IDENTIFIER(:schema || '.table')` is rejected in `AUTO CDC INTO`, so this lab uses `${...}`. Not yet confirmed by a run of this module: if the update rejects it, write down the exact error.
7. Look at the layers (SQL editor or notebook; replace `<catalog>` with your catalog; the schemas are `dev_bronze`, `dev_silver` and so on in dev, and `order` needs backticks because it is a SQL word):
   ```sql
   SELECT count(*) FROM <catalog>.dev_bronze.orders;                -- 40
   SELECT count(*) FROM <catalog>.dev_silver.`order`;               -- 37
   SELECT order_id, quantity, customer_id FROM <catalog>.dev_silver.order_rejected;  -- orders 7, 13, 21
   SELECT * FROM <catalog>.dev_gold_sales.daily_revenue ORDER BY order_date;
   ```
   The three bad rows (negative quantity, zero quantity, missing customer) never reach silver, and you can still see them in quarantine.
   In the pipeline UI, open the **Tables** tab and the data quality view of `order_event_checked` to see the expectation counts.
8. **Day 2**: land batch 2 and refresh again:
   ```
   databricks bundle run medallion_run --params batch=2 -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: 22 order events and 3 customer events are landed; the pipeline processes only the new files (streaming tables are incremental).
9. Check what the change feed did:
   ```sql
   SELECT count(*) FROM <catalog>.dev_bronze.orders;                -- 62: bronze keeps every event
   SELECT count(*) FROM <catalog>.dev_silver.`order`;               -- 45: 37 + 9 new valid orders - 1 deleted (order 12)
   SELECT status, count(*) FROM <catalog>.dev_silver.`order` GROUP BY status;  -- paid 36, shipped 7, cancelled 2
   SELECT order_id, status FROM <catalog>.dev_silver.`order` WHERE order_id = 9;  -- cancelled (the stale "shipped" with a lower seq was ignored)
   SELECT count(*) FROM <catalog>.dev_silver.order_rejected;        -- 5 (order 7 again, and order 45)
   SELECT customer_id, city, __START_AT, __END_AT FROM <catalog>.dev_silver.customer_history
   WHERE customer_id IN ('C002', 'C005') ORDER BY customer_id, __START_AT;  -- two rows each; the old row has __END_AT = 2
   SELECT * FROM <catalog>.dev_gold_shared.customer ORDER BY customer_id;   -- 9 customers, current city
   ```
   Comments and tags (task `apply_governance`): open `dev_silver.order` in Catalog and read the table comment, the column comments and the tags `domain`, `owner`, `classification`, `pii` (proposed names, see the naming standard); or `SELECT * FROM <catalog>.information_schema.table_tags WHERE schema_name = 'dev_silver';` (the tags page lists `INFORMATION_SCHEMA.TABLE_TAGS`). The first time, the script has nothing to clear; on the second run (day 2) it clears its own tag keys and sets them again. `SET TAG` raises an error when the key exists (SET TAG page), so write down what happens on the serverless job (**untested**).
10. Break it on purpose (each is a good discussion, none is required):
    - Change `quantity_positive` from `DROP ROW` to `FAIL UPDATE` in `02_silver.sql`, redeploy, run with batch 2 on a fresh dev schema, and read the failure.
    - Change `STORED AS SCD TYPE 1` to `SCD TYPE 2` for `silver.order`. What happens to `gold_sales.order_fact`, and why?
    - Add a second gold domain, for example `gold_finance`: which files change (a schema in `medallion.yml`, a `configuration` value, `${...}` in the SQL, the script)?
11. Deploy to prod (production mode runs extra validations, for example that `run_as` and `permissions` are set) and run day 1 there:
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle run medallion_run -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: no `[dev ...]` prefix, schemas without prefix (`bronze`, `silver`, `gold_sales`, ...).
12. Clean up. `destroy` asks for confirmation:
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    The module destroy removes the pipeline, the job and the volume. **The tables stay** in the base schemas (tested, 2026-12-29): drop them in the SQL editor (`dev_bronze.customers`, `dev_bronze.orders`, `dev_silver.customer_history`, `` dev_silver.`order` ``, `dev_silver.order_event_checked`, `dev_silver.order_rejected`, `dev_gold_sales.daily_revenue`, `dev_gold_sales.order_fact`, `dev_gold_sales.revenue_by_city`, `dev_gold_shared.customer`, with `DROP TABLE IF EXISTS <catalog>.<schema>.<table>;`). Destroy the base bundle last, when you are done with the whole Academy.

## Notes (read before trusting the expected output)
- **This lab was not executed against a workspace.** The "expected" numbers come from simulating the rules of `src/land_files.py` in plain Python
  (same data, same checks, same sequencing rule), not from a pipeline run. Counts should match; wording of CLI output may differ by version.
- Each SQL construct is taken from the official examples (links in `sources.yml`). What the docs do not show verbatim, and a first real run may
  therefore reject, is listed there too (named parameters as the path of `read_files`, `schema =>` with `STREAM read_files`).
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace.
  `resources/medallion.yml` is merged by the CLI at validate time; check it with `databricks bundle validate`.
- Local CLI used by the author to check the schema: v1.14.0 (older than the docs' latest, see `sources.yml` for what that schema did not know).
