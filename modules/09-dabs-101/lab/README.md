# Lab: your first bundle (DABs 101)

You will deploy a tiny job that generates **synthetic** orders into a Unity Catalog table, first to `dev`, then to `prod`, and then clean up.
Nothing here uses real data. Every command carries `--profile <your-profile>`: replace the placeholder with a profile name you created
yourself (see module 00). Never paste a host, token or secret into a file in this folder.

## Prerequisites
- Databricks CLI installed. Docs minimum for bundles: v0.218.0; this lab uses `bundle plan`, so use a recent release
  (check `databricks -v`). Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A profile logged in: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog and **serverless** jobs, and a catalog you can create schemas in.
- **Standalone: no base bundle needed.** This lab uses no layer schema (`landing`, `bronze`, ...). It writes only to its own schema `<env_prefix>sandbox_m09` (dev: `dev_sandbox_m09`, prod: `sandbox_m09`; see [the naming standard](../../../docs/NAMING_STANDARD.md)). The job creates it with `CREATE SCHEMA IF NOT EXISTS`.
- Optional: fill your `academy.config.yml` once and run `python scripts/academy_config.py --apply` (repo root): it writes `catalog` and `env_prefix` for this lab, so you do not type `--var`. With the defaults (`workspace`, `dev_`) you need neither.
- Free Edition: the docs do not say whether CLI and bundles work there (UNVERIFIED). The documented Free Edition limits
  (serverless only, 5 concurrent job tasks) fit this lab, but test it before you promise it to anyone.

## Steps

1. Go to the lab folder: `cd modules/09-dabs-101/lab`
2. Read `databricks.yml`, then `resources/generate_job.yml`, then `src/generate_data.py`. Find: the variables, the two targets, the job.
3. Pick your catalog. The default is `workspace`; if your workspace uses another catalog, set it for every command with
   `--var="catalog=<your-catalog>"` (the same flag on validate, deploy and run).
4. Validate (syntax and schema check, no deployment):
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: a short summary (name, target, workspace host and user, path) and `Validation OK!`.
5. See what a deploy would do:
   ```
   databricks bundle plan -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the job is listed as a resource to create.
6. Deploy to dev:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the CLI reports that the deployment finished (wording varies by CLI version). The job is named `[dev <your-short-name>] dabs101_generate_data`
   (development mode adds the prefix) and its schedule is not involved because there is none.
7. Inspect what you deployed:
   ```
   databricks bundle summary -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: bundle name, target, workspace path and the job with a link. In the workspace, open the path and look for the `files` folder.
8. Run it:
   ```
   databricks bundle run generate_data -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the CLI prints a run URL and waits for the run to finish. In the run, the task log shows
   `Wrote 1000 synthetic rows to` followed by the table `<catalog>.dev_sandbox_m09.orders` (the log prints the catalog and the schema in backticks).
9. Check the data in a SQL editor or notebook: `SELECT count(*) FROM <catalog>.dev_sandbox_m09.orders;` returns 1000.
10. Change a value: in `databricks.yml` set the dev `row_count` to `"2000"` (add it under `targets.dev.variables`), redeploy and rerun
    (steps 6 and 8). The count becomes 2000. Same code, different variable.
11. Deploy to prod (production mode runs extra validations; without a service principal as `run_as` it checks that `run_as` and `permissions` are set):
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle run generate_data -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: no `[dev ...]` prefix on the job name, schema `sandbox_m09`, 5000 rows.
12. Clean up. `destroy` asks for confirmation and permanently deletes the previously deployed jobs, pipelines, other resources and artifacts of that target:
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    `destroy` removes the job and its files. It **leaves the schema and the table** `orders`: the job creates them with SQL, so they are not bundle resources (same behaviour seen for job-created sandbox schemas, 2026-12-29). Drop the schemas yourself (SQL editor):
    `DROP SCHEMA <catalog>.dev_sandbox_m09 CASCADE; DROP SCHEMA <catalog>.sandbox_m09 CASCADE;`

## Notes
- "Expected" outputs are written from the docs and the bundle config, not pasted from a real run: wording may differ slightly by CLI version.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace.
  The `resources/*.yml` file is merged by the CLI at validate time; check it with `databricks bundle validate`.
- Local CLI used to check the schema: v1.14.0 (older than the docs' latest). The keys used here
  (`environments`, `run_as`, `permissions`) were accepted by that schema.
- The bundle commands page notes that, to use a different profile from inside a bundle folder, you pass `--profile` and no `--target`.
  This bundle sets no host or profile in YAML, so the lab passes both `-t` and `--profile`; if your CLI complains, check that note.
- `environment_version: "2"` is the value in the docs example. The serverless docs list newer versions and end-of-support dates:
  https://docs.databricks.com/aws/en/release-notes/serverless/environment-version/
