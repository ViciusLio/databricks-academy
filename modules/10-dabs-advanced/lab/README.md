# Lab: a multi-resource bundle (DABs advanced)

You will deploy one bundle with three resource kinds: a Unity Catalog **schema**, a **volume** and a two-task **job**, each in its own file.
The job writes a **synthetic** orders CSV into the volume, loads it into a table and builds a small summary. Nothing here uses real data.
Every command carries `--profile <your-profile>`: replace the placeholder with a profile you created yourself (see module 00).
Never paste a host, token or secret into a file in this folder.

## Prerequisites
- Module 09 done (you know validate, deploy, run, destroy).
- Databricks CLI, recent release (`databricks -v`). Docs minimums: bundles v0.218.0, Python bundles 0.275.0, direct engine 0.279.0.
  Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A profile logged in: `databricks auth login --host <workspace-url> --profile <your-profile>`
- Unity Catalog and **serverless** jobs, and a catalog where you can create schemas and volumes.
- Free Edition: the docs do not say whether CLI and bundles work there (UNVERIFIED). Test before you promise it.

## Steps

1. Go to the lab folder: `cd modules/10-dabs-advanced/lab`
2. Read `databricks.yml`, then the three files in `resources/`. Find: the complex variable `env_spec`, the `include`, the resource reference
   `${resources.schemas.orders_schema.name}`, the dev `presets`, and the prod override of the `generate` task (matched by `task_key`).
3. Pick your catalog (default `main`). Add `--var="catalog=<your-catalog>"` to every command below if it differs.
4. Validate:
   ```
   databricks bundle validate -t dev --profile <your-profile>
   ```
   Expected: a short summary and `Validation OK!`.
5. Preview the deploy:
   ```
   databricks bundle plan -t dev --profile <your-profile>
   ```
   Expected: actions to create the schema, the volume and the job (wording varies by CLI version).
6. Deploy to dev:
   ```
   databricks bundle deploy -t dev --profile <your-profile>
   ```
   Expected: the CLI reports that the deployment finished (wording varies by CLI version). Development mode prefixes names, and the docs say the prefix also applies to Unity Catalog schema names (but not to volumes).
7. Look at what exists:
   ```
   databricks bundle summary -t dev --profile <your-profile>
   ```
   In Catalog Explorer, open your catalog and note the real schema name and the `landing` volume.
8. Run the job:
   ```
   databricks bundle run orders_pipeline -t dev --profile <your-profile>
   ```
   Expected: a run URL; task `generate` logs `Wrote 1000 synthetic rows to ...`, then `summarise` logs `Wrote 5 rows to ...revenue_by_product`.
9. Query (use the real schema name from step 7): `SELECT * FROM <catalog>.<schema>.revenue_by_product;` returns 5 products.
10. Change a value: add `rows: "2000"` under `targets.dev.variables`, run `plan`, redeploy, rerun. The count becomes 2000.
11. Try the override: `databricks bundle plan -t prod --profile <your-profile>`. Without a service principal as `run_as`, prod mode checks that `run_as` and `permissions` are specified (set in the file).
    Deploy prod only if you want to: the schema is `dabs_adv_prod`, 5000 rows, and the `generate` task has a 900 second timeout.
12. Optional, adopt an existing job: create any notebook-task job by hand, then
    `databricks bundle generate job --existing-job-id <job-id> --profile <your-profile>`, read the generated YAML in `resources/`, and
    `databricks bundle deployment bind <key> <job-id> -t dev --profile <your-profile>` (the docs say to use bind with the target flag). Then `plan`. Not executed by the author.
13. Optional, custom template: the folder `custom_template/` is a tiny template (one question, `project_name`).
    `databricks bundle init custom_template --output-dir <some-folder> --profile <your-profile>`. Not executed by the author:
    `bundle init` asked for workspace authentication in the author's environment.
14. Clean up:
    ```
    databricks bundle destroy -t dev --profile <your-profile>
    databricks bundle destroy -t prod --profile <your-profile>
    ```
    The destroy docs say previously deployed jobs, pipelines, other resources and artifacts are deleted permanently; they do not name schemas or volumes or say what happens to tables (UNVERIFIED). Check Catalog Explorer, and if the schemas remain,
    drop them: `DROP SCHEMA <catalog>.<schema> CASCADE;`

## Notes
- "Expected" outputs are written from the docs and the bundle config, not pasted from a real run.
- `python scripts/validate_bundles.py` checks `databricks.yml` merged with `resources/*.yml` against the CLI JSON schema, offline.
- Schema and volume property names are on the resources page; which are required comes from the CLI schema (v1.14.0), not from that page.
- Whether `${resources.schemas.orders_schema.name}` resolves to the prefixed schema name in dev mode is UNVERIFIED. Step 7 and 8 are where you find out;
  if the job fails on a missing schema, report it as a finding.
- The bundle commands page notes that, to use a different profile from inside a bundle folder, you pass `--profile` and no `--target`. This bundle sets no host or profile in YAML, so the lab passes both; if your CLI complains, check that note.
- `environment_version: "2"` (in `env_spec`) is the value in the docs example. Newer versions and end-of-support dates: https://docs.databricks.com/aws/en/release-notes/serverless/environment-version/
- Python bundles are not in the lab: they need the `databricks-bundles` package; see theory page.
