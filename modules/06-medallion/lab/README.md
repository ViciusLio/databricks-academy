# Lab: an orders dataset, bronze to gold

You will take a **synthetic** orders feed end to end: raw JSON files in a Unity Catalog volume, a bronze layer, a silver layer that cleans
and applies changes (SCD Type 1 for orders, SCD Type 2 for customers), and a small gold layer for dashboards. Two batches of files simulate
"day 1" and "day 2", so you can watch late data, deletes and bad rows being handled.

Nothing here uses real data. Every command carries `--profile <your-profile>`: replace the placeholder with a profile name you created
yourself (see module 00). Never paste a host, token or secret into a file in this folder.

## What is in the folder

| File | What it does |
|---|---|
| `databricks.yml` | Bundle name, variables (`catalog`, `schema`), targets `dev` and `prod` |
| `resources/medallion.yml` | A schema, a landing volume, the pipeline and a two-task job (land files, then refresh the pipeline) |
| `src/land_files.py` | Writes the synthetic JSON files for batch 1 or batch 2 into the volume |
| `src/transformations/01_bronze.sql` | Two streaming tables: raw orders and raw customers, everything as `STRING` |
| `src/transformations/02_silver.sql` | Typed + checked orders, quarantine table, `AUTO CDC` SCD1 for orders, SCD2 for customers |
| `src/transformations/03_gold.sql` | A customer dimension, an orders fact and two aggregates (materialized views) |

## Prerequisites
- Databricks CLI installed. The docs' tutorial for pipeline bundles asks for CLI 0.283.0 or above (check `databricks -v`), so use a recent release.
  Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A profile logged in: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog, **serverless** jobs and pipelines, and a catalog where you can create schemas and volumes.
- Free Edition: the docs list Lakeflow pipelines (one active pipeline per type) and serverless compute, but say nothing about the CLI or bundles
  (UNVERIFIED). Test it before you promise it to anyone.

## Steps

1. Go to the lab folder: `cd modules/06-medallion/lab`
2. Read the files in the order of the table above. Find: the two variables, the pipeline `parameters`, the job `batch` parameter.
3. Pick your catalog. The default is `main`; if your workspace uses another one, add `--var="catalog=<your-catalog>"` to every command below.
4. Validate (no deployment):
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: a short summary and `Validation OK!`.
5. Deploy to dev:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test). Schema, volume, pipeline and job now exist. In development mode the pipeline and job names get the
   `[dev <your-short-name>]` prefix. The docs say volumes are *not* prefixed in development mode, and they do not mention a prefix for schemas
   (check the names in Catalog Explorer).
6. **Day 1**: land batch 1 and refresh the pipeline (the job does both, in order):
   ```
   databricks bundle run medallion_run -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the CLI prints a run URL and waits. Task `land_files` prints `Wrote 40 rows to .../orders/orders_batch1.json` and
   `Wrote 8 rows to .../customers/customers_batch1.json`; task `refresh_pipeline` runs one pipeline update.
7. Look at the layers (SQL editor or notebook; replace `<catalog>` and `<schema>` with your values, `medallion_dev` unless you changed it):
   ```sql
   SELECT count(*) FROM <catalog>.<schema>.bronze_orders;           -- 40
   SELECT count(*) FROM <catalog>.<schema>.silver_orders;           -- 37
   SELECT order_id, quantity, customer_id FROM <catalog>.<schema>.silver_orders_quarantine;  -- orders 7, 13, 21
   SELECT * FROM <catalog>.<schema>.gold_daily_revenue ORDER BY order_date;
   ```
   The three bad rows (negative quantity, zero quantity, missing customer) never reach silver, and you can still see them in quarantine.
   In the pipeline UI, open the **Tables** tab and the data quality view of `silver_orders_checked` to see the expectation counts.
8. **Day 2**: land batch 2 and refresh again:
   ```
   databricks bundle run medallion_run --params batch=2 -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: 22 order events and 3 customer events are landed; the pipeline processes only the new files (streaming tables are incremental).
9. Check what the change feed did:
   ```sql
   SELECT count(*) FROM <catalog>.<schema>.bronze_orders;           -- 62: bronze keeps every event
   SELECT count(*) FROM <catalog>.<schema>.silver_orders;           -- 45: 37 + 9 new valid orders - 1 deleted (order 12)
   SELECT status, count(*) FROM <catalog>.<schema>.silver_orders GROUP BY status;  -- paid 36, shipped 7, cancelled 2
   SELECT order_id, status FROM <catalog>.<schema>.silver_orders WHERE order_id = 9;  -- cancelled (the stale "shipped" with a lower seq was ignored)
   SELECT count(*) FROM <catalog>.<schema>.silver_orders_quarantine;  -- 5 (order 7 again, and order 45)
   SELECT customer_id, city, __START_AT, __END_AT FROM <catalog>.<schema>.silver_customers_history
   WHERE customer_id IN ('C002', 'C005') ORDER BY customer_id, __START_AT;  -- two rows each; the old row has __END_AT = 2
   SELECT * FROM <catalog>.<schema>.gold_dim_customer ORDER BY customer_id;   -- 9 customers, current city
   ```
10. Break it on purpose (each is a good discussion, none is required):
    - Change `quantity_positive` from `DROP ROW` to `FAIL UPDATE` in `02_silver.sql`, redeploy, run with batch 2 on a fresh dev schema, and read the failure.
    - Change `STORED AS SCD TYPE 1` to `SCD TYPE 2` for `silver_orders`. What happens to `gold_fact_orders`, and why?
    - Move the three layers into three schemas (`bronze`, `silver`, `gold`) as in the docs' example, using fully qualified names. What breaks in the bundle?
11. Deploy to prod (production mode runs extra validations, for example that `run_as` and `permissions` are set) and run day 1 there:
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle run medallion_run -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: no `[dev ...]` prefix, schema `medallion_prod`.
12. Clean up. `destroy` asks for confirmation:
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Then check in Catalog Explorer whether the schemas and volumes are gone. If something is left, remove it yourself:
    `DROP SCHEMA <catalog>.medallion_dev CASCADE; DROP SCHEMA <catalog>.medallion_prod CASCADE;`

## Notes (read before trusting the expected output)
- **This lab was not executed against a workspace.** The "expected" numbers come from simulating the rules of `src/land_files.py` in plain Python
  (same data, same checks, same sequencing rule), not from a pipeline run. Counts should match; wording of CLI output may differ by version.
- Each SQL construct is taken from the official examples (links in `sources.yml`). What the docs do not show verbatim, and a first real run may
  therefore reject, is listed there too (named parameters as the path of `read_files`, `schema =>` with `STREAM read_files`).
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace.
  `resources/medallion.yml` is merged by the CLI at validate time; check it with `databricks bundle validate`.
- Local CLI used by the author to check the schema: v1.14.0 (older than the docs' latest, see `sources.yml` for what that schema did not know).
