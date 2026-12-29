# Lab: governance as code (Unity Catalog)

You will deploy a **schema**, a **managed volume** and their **grants** with a bundle, then protect a column with a **mask**, tag it, and look at lineage.
Synthetic data only. Every command carries `--profile <your-profile>`: replace the placeholder with a profile name you created yourself
(see module 00). Never paste a host, token or secret into a file in this folder.

## Prerequisites
- Databricks CLI installed (docs minimum for bundles: v0.218.0; use a recent release, check `databricks -v`).
  https://docs.databricks.com/aws/en/dev-tools/cli/install
- A profile logged in: `databricks auth login --host <workspace-url> --profile <your-profile>`
- A workspace with Unity Catalog and a catalog where you may create schemas and volumes (`CREATE SCHEMA` on it). The bundle does not create the catalog.
- A SQL warehouse (for the SQL steps).
- **Standalone: no base bundle needed.** This lab uses no layer schema (`landing`, `bronze`, ...). It writes only to its own schema `<env_prefix>sandbox_m02` (dev: `dev_sandbox_m02`, prod: `sandbox_m02`; see [the naming standard](../../../docs/NAMING_STANDARD.md)). The schema is declared by this bundle (with its volume and grants), so no other bundle may declare it. `experimental.skip_name_prefix_for_schema` keeps the CLI from adding your user name to it.
- Optional: fill your `academy.config.yml` once and run `python scripts/academy_config.py --apply` (repo root): it writes `catalog` and `env_prefix` for this lab, so you do not type `--var`. With the defaults (`workspace`, `dev_`) you need neither.
- For step 9: an account group named `pii_readers` (or change the name in the SQL). Being a member or not decides what you see.
- Free Edition: the docs do not say whether CLI, bundles, grants or masks work there (UNVERIFIED). The limits page says accounts have no access to the account console, which may block creating the `pii_readers` group. Test it, then tell the maintainers.

## Layout
- `databricks.yml`: variables (`catalog`, `env_prefix`, `schema_name`, `reader_group`) and targets `dev` and `prod`.
- `resources/uc.yml`: one schema, one managed volume, their grants.
- `src/01_orders_and_mask.sql`: table, mask, tag, inspection queries.

## Steps
1. `cd modules/02-unity-catalog/lab`
2. Read `databricks.yml` and `resources/uc.yml`. Find: the variables, the schema, the volume, where the grants live (inside each resource).
3. Pick your catalog. Default is `workspace`; override on every command with `--var="catalog=<your-catalog>"`.
   Pick a group for `reader_group` (default `account users`; override with `--var="reader_group=<your-group>"`).
4. Validate:
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: summary and `Validation OK!`.
5. Deploy:
   ```
   databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test). In Catalog Explorer, `<catalog>.dev_sandbox_m02` exists and contains a volume `landing`.
   You are the schema owner (the docs say the owner of a bundle schema is always the deploying user).
6. Check the grants in the SQL editor:
   ```sql
   SHOW GRANTS ON SCHEMA <catalog>.dev_sandbox_m02;
   SHOW GRANTS ON VOLUME <catalog>.dev_sandbox_m02.landing;  -- UNVERIFIED: the SHOW GRANTS page does not list volumes; check the docs
   ```
   Expected: `reader_group` with `USE SCHEMA` and `SELECT` on the schema, `READ VOLUME` on the volume (plus your owner rights).
7. Open `src/01_orders_and_mask.sql`, replace `workspace.dev_sandbox_m02` with `<catalog>.dev_sandbox_m02` if needed, and run statements 1 and 2: a three-row `customers` table and the `email_mask` function.
8. Run statement 3 (`SET MASK`) and 4 (`SELECT`). Expected for a user outside `pii_readers`: `email` shows `***@***`.
9. Add yourself to `pii_readers` (admin task, outside this bundle) and query again: the real emails appear. Same table, different answers.
10. Run statement 5 (tag) and 6 (`DESCRIBE TABLE EXTENDED`, `SHOW GRANTS`). Expected: a `pii = email` tag on the column and an owner shown.
11. Look at lineage: Catalog Explorer, open `customers`, tab **Lineage**. Expected: little to see yet (one table, created from literal values). Create a second table with `CREATE TABLE ... AS SELECT ... FROM customers`, run it, and watch the graph show the link.
12. Optional: change the `reader_group` default, redeploy, and run `SHOW GRANTS` again to see what the bundle changes.
13. Deploy to prod (production mode runs extra validations, for example `run_as` and `permissions`):
    ```
    databricks bundle validate -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle deploy   -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Expected: schema `sandbox_m02` with its volume.
14. Clean up. First the mask (statement 7 of the SQL file: `DROP MASK` before `DROP FUNCTION`), then:
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>"
    databricks bundle destroy -t dev  --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    The schema and the volume are bundle resources, so `destroy` deletes them. In our first big test (2026-12-29) it also deleted the tables that were inside such a schema. We did not run this lab's `destroy` with a mask function inside the schema, which is why the mask goes first. Check Catalog Explorer afterwards; if `dev_sandbox_m02` is still there, drop it: `DROP SCHEMA <catalog>.dev_sandbox_m02 CASCADE;` (same for `sandbox_m02`). Dropped managed tables stay recoverable for 7 days by default. The group `pii_readers`, if you created it, is outside this bundle: delete it yourself.

## Notes
- "Expected" outputs are written from the docs and the bundle config, not pasted from a real run: wording may differ by CLI version.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema without a workspace. The `resources/*.yml` file
  is merged by the CLI at validate time, so check it with `databricks bundle validate`. The author could not run it against a workspace.
- Privilege names in bundle grants (`USE_SCHEMA`, `READ_VOLUME`, `SELECT`) were taken from the CLI JSON schema (v1.14.0); the docs only show example values.
- Why no catalog resource: the docs list a `catalog` resource, but it needs the direct deployment engine and a newer CLI than the author's, so it is not taught here.
