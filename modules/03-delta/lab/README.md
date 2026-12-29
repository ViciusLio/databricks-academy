# Lab: the life of a Delta table

You will deploy one small job that creates a **managed** Delta table with **liquid clustering** from **synthetic** orders, upserts
with `MERGE`, evolves the schema, and prints the history. Then you will time travel, restore, optimize and vacuum from SQL.
Nothing here uses real data. Every command carries `--profile <your-profile>`: replace the placeholder with a profile name you
created yourself (see module 00). Never paste a host, token or secret into a file in this folder.

Layout follows the pilot module 09 (`databricks.yml`, `resources/*.yml`, `src/`; `catalog` and `schema` are variables; targets `dev` and `prod`).

## Prerequisites
- Databricks CLI installed (check `databricks -v`; use a recent release). Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A profile logged in: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog and **serverless** jobs, and a catalog where you can create schemas (module 02).
- **Standalone: no base bundle needed.** This lab uses no layer schema (`landing`, `bronze`, ...). It writes only to its own schema `<env_prefix>sandbox_m03` (dev: `dev_sandbox_m03`, prod: `sandbox_m03`; see [the naming standard](../../../docs/NAMING_STANDARD.md)). The first task creates it with `CREATE SCHEMA IF NOT EXISTS`.
- Optional: fill your `academy.config.yml` once and run `python scripts/academy_config.py --apply` (repo root): it writes `catalog` and `env_prefix` for this lab, so you do not type `--var`. With the defaults (`workspace`, `dev_`) you need neither.
- Free Edition: the docs do not mention Delta, managed tables, OPTIMIZE, VACUUM, the CLI or bundles (UNVERIFIED). Serverless-only and
  5 concurrent job tasks fit this lab (tasks run one after another). Test it before you promise it to anyone.

## Steps
1. `cd modules/03-delta/lab`
2. Read `databricks.yml`, `resources/lifecycle_job.yml`, `src/lifecycle.py`. Find: the four tasks, the `CLUSTER BY`, the `MERGE`.
3. Pick your catalog (default `workspace`). If different, add `--var="catalog=<your-catalog>"` to every command below.
4. Validate: `databricks bundle validate -t dev --profile <your-profile>`. Expected: summary and `Validation OK!`.
5. Deploy: `databricks bundle deploy -t dev --profile <your-profile>`. Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test).
6. Run: `databricks bundle run delta_lifecycle -t dev --profile <your-profile>`. Expected: four tasks run in order
   (create, merge, evolve, inspect). Task logs should show about: 1000 rows created; 1050 after MERGE (100 updated, 50 new);
   the column list now ends with `coupon`; a history table with one row per commit; `Rows at VERSION AS OF 1: 1000`.
   (Expected values are derived from the script, not from a real run.)
7. Open a SQL editor and look at the log of commits (newest first):
   ```sql
   DESCRIBE HISTORY <catalog>.dev_sandbox_m03.orders;
   ```
8. Time travel. Use a version number from step 7:
   ```sql
   SELECT count(*) FROM <catalog>.dev_sandbox_m03.orders VERSION AS OF 1;
   SELECT * FROM <catalog>.dev_sandbox_m03.orders@v1 LIMIT 5;
   ```
9. Oops moment: break something, then undo it.
   ```sql
   DELETE FROM <catalog>.dev_sandbox_m03.orders WHERE status = 'updated';
   SELECT count(*) FROM <catalog>.dev_sandbox_m03.orders;                       -- fewer rows
   RESTORE TABLE <catalog>.dev_sandbox_m03.orders TO VERSION AS OF <version before the DELETE>;
   SELECT count(*) FROM <catalog>.dev_sandbox_m03.orders;                       -- back
   ```
   RESTORE is itself a new commit: check `DESCRIBE HISTORY` again.
10. Maintenance. `OPTIMIZE` groups data by the clustering key; `VACUUM` removes files older than the retention threshold:
    ```sql
    OPTIMIZE <catalog>.dev_sandbox_m03.orders;
    VACUUM <catalog>.dev_sandbox_m03.orders DRY RUN;
    ```
    DRY RUN only lists files. Do not shorten the retention in a real table (see the theory page).
11. Is predictive optimization on? Look for it in the output of `DESCRIBE TABLE EXTENDED <catalog>.dev_sandbox_m03.orders;`
    (the docs say it is enabled by default for Unity Catalog managed tables and that `DESCRIBE` shows the setting).
12. Prod: `databricks bundle deploy -t prod --profile <your-profile>` then `databricks bundle run delta_lifecycle -t prod --profile <your-profile>`.
    Expected: no `[dev ...]` prefix on the job, schema `sandbox_m03`, 5000 rows to start.
13. Clean up. `bundle destroy` removes the job and its files. It **leaves the schema and the table** `orders`: the first task creates them with SQL, so they are not bundle resources (same behaviour seen for job-created sandbox schemas, 2026-12-29). Drop the schemas yourself:
    ```
    databricks bundle destroy -t prod --profile <your-profile>
    databricks bundle destroy -t dev --profile <your-profile>
    ```
    ```sql
    DROP SCHEMA <catalog>.dev_sandbox_m03 CASCADE;
    DROP SCHEMA <catalog>.sandbox_m03 CASCADE;   -- only if you deployed prod
    ```
    Dropped managed tables stay recoverable for 7 days by default (`UNDROP TABLE`, see the theory page) before the data files are purged.

## Notes
- Not executed against a workspace by the author. Rerunning `run` restarts from scratch: the `create` task drops and recreates the table.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema; `resources/*.yml` is merged at `bundle validate` time.
