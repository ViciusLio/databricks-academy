# Lab: a small tested transformation package, deployed by a bundle

You will run unit tests on a tiny Python package, deploy it as a wheel with a bundle, run a job with two tasks (`transform`, then `check`),
and clean up. Everything is **synthetic**. Every command carries `--profile <your-profile>`: replace the placeholder with a profile you
created yourself (see module 00). Never paste a host, token or secret into a file in this folder.

Layout follows the module 09 lab (`databricks.yml`, `resources/`, `src/`, variables for catalog and environment prefix, targets `dev` and `prod`).
The tables go to the layer schemas of [the naming standard](../../../docs/NAMING_STANDARD.md): `bronze`, `silver` and `gold_sales`, with `dev_` in front in dev (no user name).

```
lab/
  databricks.yml            bundle, variables, whl build, targets dev/prod
  pyproject.toml            package orders_tx + dev dependencies
  resources/orders_tx.job.yml   a job with three tasks: transform, check, apply_governance
  src/orders_tx/            data.py (pure Python), transforms.py (PySpark), governance.py (comments and tags, pure Python), main.py (entry points)
  tests/                    conftest.py, test_data.py, test_transforms.py, test_governance.py
```

## Prerequisites
- Module 09 (bundle basics). Databricks CLI installed (use a recent release, check `databricks -v`) and a logged-in profile:
  `databricks auth login --host <workspace-url> --profile <your-profile>`
- `uv` installed: the bundle builds the wheel with `uv build --wheel`, as the default-python template does
  (docs: https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel).
- A workspace with Unity Catalog and **serverless** jobs, and a catalog where you can create schemas.
- The **base bundle** deployed first (`base/` in the repo root, README there): it creates `bronze`, `silver` and `gold_sales`. This lab only uses them. For the prod step of this lab, deploy the base with `-t prod` too.
- Optional: `academy.config.yml` and `python scripts/academy_config.py --apply` (repo root) so you do not type `--var` for catalog and prefix.
- Free Edition: the docs do not say whether CLI, bundles or Databricks Connect work there (UNVERIFIED). The documented limits
  (serverless only, max 5 concurrent job tasks) fit this lab, but it was not run there. Test it before you promise it to anyone.

## Steps

1. Go to the lab folder: `cd modules/08-transformations/lab`
2. Read the code in this order: `src/orders_tx/data.py` (pure Python, no Spark), `transforms.py` (DataFrame in, DataFrame out), `main.py`
   (the only file that reads and writes tables), `governance.py` (comments and tags, built as SQL text), then `tests/`. Find: which functions have no Spark dependency?
3. Run the pure Python tests. They need only pytest:
   ```
   python -m pip install pytest
   python -m pytest tests/test_data.py tests/test_governance.py -q
   ```
   Expected: `8 passed`. (This is how the author ran them. Executed: yes.)
4. Run all tests, including the Spark ones, through Databricks Connect. Create the environment and run:
   ```
   uv run pytest -q
   ```
   `conftest.py` creates the session with `DatabricksSession`, so Databricks Connect must be able to authenticate and find compute:
   see https://docs.databricks.com/aws/en/dev-tools/databricks-connect/ . Without `databricks-connect`, the Spark tests are skipped.
   Expected with a working connection: all tests pass. (Executed by the author: no.)
5. Break a test on purpose: in `transforms.py` change `F.col("amount") > 0` to `>= 0`. Which test still passes? Which one should catch a `0` amount?
   Add a row with amount `0.0` to `test_clean_orders_drops_bad_rows_and_normalizes` and watch it fail, then revert.
6. Pick your catalog. The default is `workspace` (the catalog we could write to on Free Edition); if your workspace uses another one, add `--var="catalog=<your-catalog>"` to every bundle command below.
7. Validate, then preview:
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   databricks bundle plan     -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: `Validation OK!` and one job to create (the schemas come from the base bundle).
8. Deploy to dev. This builds the wheel (`artifacts`) and uploads it:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test); the job is named `[dev <your-short-name>] orders_tx`. The schemas are `dev_bronze`, `dev_silver` and `dev_gold_sales`, without your name, because of `skip_name_prefix_for_schema` (check the names in Catalog Explorer; this key is `experimental`).
9. Run it:
   ```
   databricks bundle run orders_tx -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: three tasks, `transform`, `check`, then `apply_governance`. The `transform` log prints raw and clean row counts (clean is smaller than raw:
   missing and negative amounts and duplicates are removed); `check` prints `check OK`; `apply_governance` prints one `applied: ...` line per comment and tag group. **UNVERIFIED:** it runs `COMMENT ON` and `ALTER TABLE ... SET TAGS`, which the docs mark for Databricks SQL and Databricks Runtime 13.3 LTS and above; running them from a serverless wheel task was not tested. Write down the exact error if it fails.
10. Look at the tables: `bronze.pos_orders` (raw, dirty), `silver.pos_order` (clean), `gold_sales.pos_daily_revenue` (one row per day). In dev the schemas carry `dev_`.
    ```
    SELECT count(*) FROM <catalog>.dev_bronze.pos_orders;
    SELECT count(*) FROM <catalog>.dev_silver.pos_order;
    SELECT * FROM <catalog>.dev_gold_sales.pos_daily_revenue ORDER BY order_date LIMIT 5;
    SHOW TAGS ON TABLE <catalog>.dev_silver.pos_order;   -- see docs/NAMING_STANDARD.md for the proposed tags
    DESCRIBE TABLE EXTENDED <catalog>.dev_silver.pos_order;  -- column comments
    ```
11. Make the integration check fail: in `transforms.py` remove the `.filter(...)` line from `clean_orders` locally, redeploy (step 8) and rerun (step 9).
    The unit test would also fail. The `check` task now raises, and the run is marked failed. Revert and redeploy.
12. Prod: production mode runs extra validations (for example that `run_as` and `permissions` are set):
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy   -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle run orders_tx -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: no `[dev ...]` prefix, schemas `bronze`, `silver` and `gold_sales` (no `dev_`), 5000 raw rows.
13. Optional, not part of this bundle: see how dbt would be deployed. In an empty folder outside this repo run
    `databricks bundle init dbt-sql --profile <your-profile>` and read the generated `resources/*.job.yml` (a job with a `dbt_task`) and
    `dbt_profiles/profiles.yml`. It asks for some inputs (the prompts are not described on the docs page). Template: https://docs.databricks.com/aws/en/dev-tools/bundles/templates
14. Clean up (asks for confirmation). Destroying this lab removes the job and the wheel only. The tables stay, because their schemas belong to the base bundle (same behaviour tested for module 04). Drop them, then destroy the base last when you are done with the whole Academy:
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t dev  --profile <your-profile> --var="catalog=<your-catalog>"
    -- only if they are still there; the layer schemas are shared with other labs, so drop just the lab tables
    DROP TABLE IF EXISTS <catalog>.dev_bronze.pos_orders;  DROP TABLE IF EXISTS <catalog>.dev_silver.pos_order;  DROP TABLE IF EXISTS <catalog>.dev_gold_sales.pos_daily_revenue;
    DROP TABLE IF EXISTS <catalog>.bronze.pos_orders;      DROP TABLE IF EXISTS <catalog>.silver.pos_order;      DROP TABLE IF EXISTS <catalog>.gold_sales.pos_daily_revenue;
    ```

## Notes
- "Expected" outputs are written from the docs and the code, not pasted from a real run: wording may differ by CLI version.
  Only step 3 was executed by the author. Steps 4 to 12 (Spark tests, `uv build`, deploy, run) were not executed.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace. The job in
  `resources/` was checked separately against the same schema (local CLI v1.14.0, older than the docs' latest; no key was dropped).
- UNVERIFIED: the serverless `environment_version: "2"` is copied from the module 09 lab. The pages read show other values (for example "5" on the job task types page) and no list of valid ones. Check the serverless environment versions page before use.
- Do not commit `dist/` or `.databricks/` (see `.gitignore`): the developer best practices say not to commit build artifacts.
