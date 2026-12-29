# Lab: explore a sample dataset, by hand and as a bundle

You will explore the Databricks sample table `samples.nyctaxi.trips` with SQL, then deploy a tiny job that does the same
exploration and saves a summary table in your own schema. Only Databricks sample data is used. Every CLI command carries
`--profile <your-profile>`: replace the placeholder with a profile name you created yourself (see module 00). Never paste a host,
token or secret into a file in this folder.

## Prerequisites
- Part A needs only a workspace with Unity Catalog and serverless compute.
- Part B also needs the Databricks CLI (`databricks -v`) and a logged-in profile:
  `databricks auth login --host <workspace-url> --profile <your-profile>`. Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A catalog you can create schemas in. The default in the bundle is `workspace`; use `--var="catalog=<your-catalog>"` if yours differs.
- **Standalone: no base bundle needed.** This lab uses no layer schema (`landing`, `bronze`, ...). It writes only to its own schema `<env_prefix>sandbox_m01` (dev: `dev_sandbox_m01`, prod: `sandbox_m01`; see [the naming standard](../../../docs/NAMING_STANDARD.md)). Part A (SQL by hand) needs no bundle at all.
- Optional: fill your `academy.config.yml` once and run `python scripts/academy_config.py --apply` (repo root): it writes `catalog` and `env_prefix` for this lab, so you do not type `--var`. With the defaults (`workspace`, `dev_`) you need neither.
- Free Edition: the docs say you can query datasets with the SQL editor and notebooks, but they do not say whether the CLI, bundles
  or the `samples` catalog are available there (UNVERIFIED). Try Part A first; test Part B before promising it to anyone.

## Part A: by hand (SQL)

1. In the workspace, open **SQL Editor** (or create a notebook) and attach serverless compute or a serverless SQL warehouse.
2. Look at the catalog: in **Catalog Explorer** find the `samples` catalog and its schemas (the docs list `databricks`, `nyctaxi`,
   `tpcds_sf1`, `tpch`, `wanderbricks`).
3. Run `SELECT * FROM samples.nyctaxi.trips LIMIT 10;`. Expected: ten rows of taxi trips.
4. Run `DESCRIBE TABLE samples.nyctaxi.trips;`. Expected: the column list. Check that `pickup_zip`, `fare_amount` and `trip_distance`
   exist (they are used in step 5 and in the bundle notebook). If they do not, use the names you see.
5. Run:
   ```sql
   SELECT pickup_zip, count(*) AS trips, round(avg(fare_amount), 2) AS avg_fare
   FROM samples.nyctaxi.trips
   GROUP BY pickup_zip
   ORDER BY trips DESC
   LIMIT 10;
   ```
   Expected: ten rows, one per pickup zip, most trips first.
6. Question to answer in your own words: which compute ran your query, and in which plane (control or compute, Databricks or your account)?
   Open the compute selector or query history to see what was used.

## Part B: the same thing as a bundle

7. Go to the lab folder: `cd modules/01-platform/lab`
8. Read `databricks.yml`, `resources/explore_job.yml`, then `src/explore_trips.py`. Find: the two variables, the two targets, the job with
   one notebook task and no cluster section, and the notebook parameters (`base_parameters`, read with `dbutils.widgets.get`).
9. Validate (schema and syntax check, no deployment):
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: a short summary and `Validation OK!`.
10. Deploy to dev:
    ```
    databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: the CLI reports a successful deployment (exact message not checked in the docs). The job is named `[dev <your-short-name>] platform101_explore_trips`
    (development mode adds the prefix). In the workspace, look for the deployed `files` folder and confirm the notebook is shown as a notebook.
11. Run it:
    ```
    databricks bundle run explore_trips -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: the CLI prints a run URL and waits. The task has no cluster defined, so it runs on serverless compute (docs: for a notebook
    task you can omit the cluster). In the run output you should see the last cell print `Wrote summary table <catalog>.dev_sandbox_m01.trips_by_zip`.
12. Check the result: `SELECT * FROM <catalog>.dev_sandbox_m01.trips_by_zip ORDER BY trips DESC LIMIT 10;` returns the same top zips as step 5
    (with `avg_distance` as an extra column).
13. Optional, production target (without a service principal, production mode validates that `run_as` and `permissions` are specified; here `run_as` is you; check the deployment modes page before using this pattern for real):
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy   -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
14. Clean up. `destroy` asks for confirmation:
    ```
    databricks bundle destroy -t dev  --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    `destroy` removes the job and its files. It **leaves the schema and the table** `trips_by_zip`: the notebook creates them with `CREATE SCHEMA IF NOT EXISTS`, so they are not bundle resources (the same happened with other job-created sandbox schemas in our first big test, 2026-12-29). Drop the schemas yourself (SQL editor):
    `DROP SCHEMA <catalog>.dev_sandbox_m01 CASCADE; DROP SCHEMA <catalog>.sandbox_m01 CASCADE;` (the second only if you deployed `prod`).

## Notes
- "Expected" outputs are written from the docs and the bundle config, not pasted from a real run. Nothing in this lab was executed
  against a workspace by the author: only the bundle schema check was run (CLI v1.14.0 schema, no key rejected).
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace; the
  `resources/*.yml` file is merged by the CLI at validate time.
- Layout and variables follow the pilot module 09 (`variables` catalog/schema, targets dev/prod, `--profile <your-profile>`).
