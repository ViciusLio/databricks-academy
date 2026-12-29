# Lab: files in a volume to a bronze table with Auto Loader

You will land **synthetic** JSON order files in a Unity Catalog volume and ingest them into a bronze Delta table with Auto Loader,
then watch what happens when a new column shows up. Every command carries `--profile <your-profile>`: use a profile you created
yourself (module 00). Never paste a host, token or secret into this folder.

**Honesty note.** This lab was written from the docs and was **not executed** by its author. The reviewer checked that the docs show `trigger(availableNow=True)` (recommended for serverless compute), `.writeStream.option("mergeSchema", "true")` with Auto Loader, `CREATE VOLUME IF NOT EXISTS` and `os.mkdir` on a `/Volumes` path; the behaviour of this exact job was not run. If something differs,
trust your run, and tell us. "Expected" outputs below are what the docs and the code imply.

## Prerequisites
- Databricks CLI (module 00; docs install page: https://docs.databricks.com/aws/en/dev-tools/cli/install). A logged-in profile.
- A workspace with Unity Catalog and serverless jobs, and a catalog where you can create schemas and volumes
  (privileges `USE CATALOG`, `USE SCHEMA`, `CREATE VOLUME`, see https://docs.databricks.com/aws/en/volumes/utility-commands).
- The **base bundle** deployed first (`base/` in the repo root, README there): it creates the schemas `landing` and `bronze`. This lab only uses them. Without it the volume step fails because the schema is missing.
- Optional: your `academy.config.yml` and `python scripts/academy_config.py --apply` (repo root), so you do not type `--var` for catalog and prefix. With the defaults (`workspace`, `dev_`) you need neither.
- Free Edition: the docs do not mention Auto Loader or volumes (UNVERIFIED). Test it before promising it.

## What is in the bundle
- `databricks.yml`: variables `catalog` (default `workspace`), `env_prefix` (`dev_` in dev, empty in prod), `batch`, `evolution_mode`; targets `dev` and `prod` (same conventions as module 09). Names follow [the naming standard](../../../docs/NAMING_STANDARD.md): the lab writes to the schemas `<env_prefix>landing` (volume `partner_orders`) and `<env_prefix>bronze`, so dev uses `dev_landing` and `dev_bronze`. `experimental.skip_name_prefix_for_schema` keeps the CLI from adding your user name to them.
- `resources/data.yml`: the volume only. The two schemas come from the base bundle (a second bundle declaring them fails with `SCHEMA_ALREADY_EXISTS`, tested).
- `resources/ingest_job.yml`: one job, two tasks: `land_files` then `ingest_bronze`.
- `src/land_files.py`: writes 3 files x 50 rows into `/Volumes/<catalog>/<env_prefix>landing/partner_orders/orders`. Batch 1 has 5 columns, batch 2 adds
  `coupon_code`, batch 3 adds `channel`.
- `src/ingest_bronze.py`: Auto Loader (`cloudFiles`, JSON) into `<catalog>.<env_prefix>bronze.partner_orders` (bronze: one table per source entity, named after the source) and sets a table comment. Schema and checkpoint go in
  `/Volumes/<catalog>/<env_prefix>landing/partner_orders/_state/partner_orders`, outside the source folder.

Variables are deploy-time values, so to change `batch` or `evolution_mode` you redeploy with a new `--var`.

## Steps
All commands: replace `<your-catalog>`. Run from `modules/04-ingestion/lab`.

1. Read the three files. Find: where the checkpoint lives, which option turns on schema inference, which one sets the evolution mode.
2. Validate: `databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: summary and `Validation OK!`.
3. Batch 1. Deploy and run:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>" --var="batch=1"
   databricks bundle run land_and_ingest -t dev --profile <your-profile> --var="catalog=<your-catalog>" --var="batch=1"
   ```
   Expected: `Landed 3 files (150 rows) for batch 1`, then `Rows now in ...bronze.partner_orders: 150`.
4. Look at the data: `SELECT * FROM <your-catalog>.dev_bronze.partner_orders LIMIT 10;` and `DESCRIBE <your-catalog>.dev_bronze.partner_orders;`.
   Expected: columns `order_id`, `customer`, `product`, `amount`, `order_date`, `_ingested_at` and `_rescued_data` (empty). With
   `inferColumnTypes` set to `true`, `amount` should be a number, not a string (check what you get).
5. Run batch 1 again (same command as step 3). Expected: still 150 rows. The checkpoint remembers the 3 files, nothing is reprocessed.
6. Batch 2 with `rescue`:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>" --var="batch=2" --var="evolution_mode=rescue"
   databricks bundle run land_and_ingest -t dev --profile <your-profile> --var="catalog=<your-catalog>" --var="batch=2" --var="evolution_mode=rescue"
   ```
   Expected: 300 rows; the schema has no `coupon_code`; for the new rows `SELECT _rescued_data FROM <your-catalog>.dev_bronze.partner_orders WHERE _rescued_data IS NOT NULL LIMIT 5`
   shows a JSON blob with `coupon_code` and the file path.
7. Batch 3 with `addNewColumns`:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>" --var="batch=3" --var="evolution_mode=addNewColumns"
   databricks bundle run land_and_ingest -t dev --profile <your-profile> --var="catalog=<your-catalog>" --var="batch=3" --var="evolution_mode=addNewColumns"
   ```
   Expected per the docs: the ingest task **fails** (`UnknownFieldException`) after updating the schema. Run the same command again: it succeeds
   and `channel` (and `coupon_code`) are now columns. Note that the batch 3 files are landed again by the first task (same names, same content).
   Docs: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema
8. Optional: deploy and run with `--target prod` after reading the production-mode note in module 09.
9. Clean up. `bundle destroy` of this lab removes the job and the volume. **It leaves the table** `<your-catalog>.dev_bronze.partner_orders` (tested): it lives in a schema that belongs to the base bundle. Drop it yourself, then destroy:
   ```
   databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   DROP TABLE IF EXISTS <your-catalog>.dev_bronze.partner_orders;
   ```
   If you deploy again after a destroy and the job says it cannot read `src/land_files.py`, delete the folder `.databricks/bundle/dev/sync-snapshots` in this lab and deploy again (the local sync state still believed the files were uploaded; seen once, 2026-12-29).
   (The `DROP` line is SQL for the SQL editor, not a CLI command. When you are done with the whole Academy, destroy the base bundle last: that deletes the schemas and everything inside.)

## Notes
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema; the `resources/*.yml` file is merged by the CLI at
  validate time. The author's CLI is v1.14.0, older than the docs era; the keys used here were accepted by that schema.
- `scripts/validate_bundles.py` translates the CLI schema's `\p{L}` and `\p{N}` regex classes (function `fix_regex`) and drops patterns that still
  do not compile. An earlier crash on those classes was not reproduced. See `sources.yml`.
- Landing files with plain Python file I/O on `/Volumes/...` is our choice; check the volumes page if your compute refuses it.
