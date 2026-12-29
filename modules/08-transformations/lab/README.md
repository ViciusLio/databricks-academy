# Lab: a small tested transformation package, deployed by a bundle

You will run unit tests on a tiny Python package, deploy it as a wheel with a bundle, run a job with two tasks (`transform`, then `check`),
and clean up. Everything is **synthetic**. Every command carries `--profile <your-profile>`: replace the placeholder with a profile you
created yourself (see module 00). Never paste a host, token or secret into a file in this folder.

Layout follows the module 09 lab (`databricks.yml`, `resources/`, `src/`, variables for catalog and schema, targets `dev` and `prod`).

```
lab/
  databricks.yml            bundle, variables, whl build, targets dev/prod
  pyproject.toml            package orders_tx + dev dependencies
  resources/orders_tx.job.yml
  src/orders_tx/            data.py (pure Python), transforms.py (PySpark), main.py (entry points)
  tests/                    conftest.py, test_data.py, test_transforms.py
```

## Prerequisites
- Module 09 (bundle basics). Databricks CLI installed (use a recent release, check `databricks -v`) and a logged-in profile:
  `databricks auth login --host <workspace-url> --profile <your-profile>`
- `uv` installed: the bundle builds the wheel with `uv build --wheel`, as the default-python template does
  (docs: https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel).
- A workspace with Unity Catalog and **serverless** jobs, and a catalog where you can create schemas.
- Free Edition: the docs do not say whether CLI, bundles or Databricks Connect work there (UNVERIFIED). The documented limits
  (serverless only, max 5 concurrent job tasks) fit this lab, but it was not run there. Test it before you promise it to anyone.

## Steps

1. Go to the lab folder: `cd modules/08-transformations/lab`
2. Read the code in this order: `src/orders_tx/data.py` (pure Python, no Spark), `transforms.py` (DataFrame in, DataFrame out), `main.py`
   (the only file that reads and writes tables), then `tests/`. Find: which functions have no Spark dependency?
3. Run the pure Python tests. They need only pytest:
   ```
   python -m pip install pytest
   python -m pytest tests/test_data.py -q
   ```
   Expected: `3 passed`. (This is how the author ran them. Executed: yes.)
4. Run all tests, including the Spark ones, through Databricks Connect. Create the environment and run:
   ```
   uv run pytest -q
   ```
   `conftest.py` creates the session with `DatabricksSession`, so Databricks Connect must be able to authenticate and find compute:
   see https://docs.databricks.com/aws/en/dev-tools/databricks-connect/ . Without `databricks-connect`, the Spark tests are skipped.
   Expected with a working connection: all tests pass. (Executed by the author: no.)
5. Break a test on purpose: in `transforms.py` change `F.col("amount") > 0` to `>= 0`. Which test still passes? Which one should catch a `0` amount?
   Add a row with amount `0.0` to `test_clean_orders_drops_bad_rows_and_normalizes` and watch it fail, then revert.
6. Pick your catalog. The default is `main`; if your workspace uses another one, add `--var="catalog=<your-catalog>"` to every bundle command below.
7. Validate, then preview:
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   databricks bundle plan     -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: `Validation OK!` and a job to create.
8. Deploy to dev. This builds the wheel (`artifacts`) and uploads it:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test); the job is named `[dev <your-short-name>] orders_tx`.
9. Run it:
   ```
   databricks bundle run orders_tx -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: two tasks, `transform` then `check`. The `transform` log prints raw and clean row counts (clean is smaller than raw:
   missing and negative amounts and duplicates are removed); `check` prints `check OK`.
10. Look at the tables in `<catalog>.orderstx_dev`: `orders_raw`, `orders_clean`, `daily_revenue`.
    ```
    SELECT count(*) FROM <catalog>.orderstx_dev.orders_raw;
    SELECT count(*) FROM <catalog>.orderstx_dev.orders_clean;
    SELECT * FROM <catalog>.orderstx_dev.daily_revenue ORDER BY order_date LIMIT 5;
    ```
11. Make the integration check fail: in `transforms.py` remove the `.filter(...)` line from `clean_orders` locally, redeploy (step 8) and rerun (step 9).
    The unit test would also fail. The `check` task now raises, and the run is marked failed. Revert and redeploy.
12. Prod: production mode runs extra validations (for example that `run_as` and `permissions` are set):
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy   -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle run orders_tx -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: no `[dev ...]` prefix, schema `orderstx_prod`, 5000 raw rows.
13. Optional, not part of this bundle: see how dbt would be deployed. In an empty folder outside this repo run
    `databricks bundle init dbt-sql --profile <your-profile>` and read the generated `resources/*.job.yml` (a job with a `dbt_task`) and
    `dbt_profiles/profiles.yml`. It asks for some inputs (the prompts are not described on the docs page). Template: https://docs.databricks.com/aws/en/dev-tools/bundles/templates
14. Clean up (asks for confirmation), then drop the lab schemas yourself (the docs do not say what destroy does to tables):
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t dev  --profile <your-profile> --var="catalog=<your-catalog>"
    DROP SCHEMA <catalog>.orderstx_dev CASCADE;  DROP SCHEMA <catalog>.orderstx_prod CASCADE;
    ```

## Notes
- "Expected" outputs are written from the docs and the code, not pasted from a real run: wording may differ by CLI version.
  Only step 3 was executed by the author. Steps 4 to 12 (Spark tests, `uv build`, deploy, run) were not executed.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace. The job in
  `resources/` was checked separately against the same schema (local CLI v1.14.0, older than the docs' latest; no key was dropped).
- UNVERIFIED: the serverless `environment_version: "2"` is copied from the module 09 lab. The pages read show other values (for example "5" on the job task types page) and no list of valid ones. Check the serverless environment versions page before use.
- Do not commit `dist/` or `.databricks/` (see `.gitignore`): the developer best practices say not to commit build artifacts.
