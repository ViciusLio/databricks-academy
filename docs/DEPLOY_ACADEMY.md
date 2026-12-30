# Deploy the whole Academy on Databricks Free Edition

Italiano: [DEPLOY_ACADEMY.it.md](DEPLOY_ACADEMY.it.md)

**Nothing in this guide, in `academy-bundle/` or in `scripts/build_academy_bundle.py` was executed against a workspace.** The commands are written from the live docs
(re-read on 2026-12-28) and the generated files were only checked offline against the CLI's JSON schema. "Expected" lines are what the docs lead us to expect, not pasted output.
Your first real run is the experiment. Write down what happens in [LAB_TEST_LOG.md](LAB_TEST_LOG.md), good or bad.

**The honest caveat.** The Free Edition pages do not say whether the Databricks CLI and bundles (Declarative Automation Bundles) work on Free Edition
([Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition), [limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
Step 6, the smoke test, is how you find out. If it fails, stop there: nothing else in this guide will work either, and you are welcome to open an issue with the error text.

What you get if it works: one bundle that deploys the labs of the Academy as jobs, pipelines, schemas and volumes, one schema per module, with names that never collide.
How it is built and what it changes: [academy-bundle/README.md](../academy-bundle/README.md). What fits and what does not: [FREE_EDITION.md](FREE_EDITION.md).

Every CLI command below carries `--profile <your-profile>`: replace the placeholder with the profile name you create in step 4. Never put a token, a host or a profile name in a file of this repository.
`<workspace-url>` is the address of your workspace as shown in the browser.

---

## 1. Sign up for Free Edition

1. Go to the Free Edition sign-up page linked from [Sign up for Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) and pick a sign-up method.
   The limits page lists email OTP, Google and Microsoft sign-in ([administrative limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)).
2. Free Edition is for non-commercial use ([additional limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#additional-limitations)). Learning counts; client work does not.
3. Open your workspace once and copy its address: that is your `<workspace-url>`.
4. Read the [limits page](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) once, coffee in hand. The five lines that matter here:
   serverless only; one SQL warehouse (2X-Small); at most 5 concurrent job tasks per account; one active pipeline per pipeline type; no account console.

## 2. Find the catalog you will write to

The bundle needs **one existing catalog** where you may create schemas (`USE CATALOG` and `CREATE SCHEMA`). The big bundle defaults to `workspace` (the catalog we could write to in our first Free Edition test; the Free Edition pages we read do not name your catalogs, so check Catalog in your workspace). The single labs of modules 04, 05, 06, 08, 15 and 99 default to `workspace` too; the other single labs still default to `main`.
Open Catalog in the workspace, find a catalog you can use, and note its name: you pass it as `catalog` in step 7. Schemas are created by the bundle and the jobs. Modules 04, 05, 06, 08, 15 and 99 write to layer schemas, declared once and shared: `<env_prefix>landing`, `<env_prefix>bronze`, `<env_prefix>silver`, `<env_prefix>gold_sales`, `<env_prefix>gold_shared` (for example `dev_bronze` in the `dev` target, `bronze` in `prod`). The other modules still write to one schema each, `<env_prefix>sandbox_mNN`, for example `dev_sandbox_m03`. The names follow [the naming standard](NAMING_STANDARD.md).

## 3. Install the CLI and Python bits

Docs: [Install or update the Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install). Pick your system:

```powershell
winget install Databricks.DatabricksCLI
```
macOS (Homebrew, per the docs): `brew tap databricks/tap`, then `brew trust databricks/tap` (Homebrew 6.0.0 and above), then `brew install databricks`.
Linux or WSL: `curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh` (the docs suggest reading the script first).

Open a **new** terminal and check:

```powershell
databricks -v
```
Expected: a version number. Use a recent release: the docs mention keys and commands that need newer versions than the minimum for bundles (v0.218.0), and module 13 needs 1.14.0 or newer.

You also need Python 3.10 or newer with this repo's requirements (for the generator and the validator), and `uv` for module 08 (the lab builds its wheel with `uv build --wheel`; see that lab's README):

```powershell
pip install -r requirements.txt
```

## 4. Log in with a named profile

Docs: [Authentication for the Databricks CLI, OAuth user-to-machine](https://docs.databricks.com/aws/en/dev-tools/cli/authentication#oauth-user-to-machine-u2m-authentication).

```powershell
databricks auth login --host <workspace-url> --profile <your-profile>
```
Expected: the browser opens, you sign in, the terminal confirms. You may be offered a suggested profile name: accept it or type your own. Then list your profiles:

```powershell
databricks auth profiles -o text
```
Expected: your profile name appears. The token lives in the operating system's secure storage, not in a file of this repo (docs: "Token storage").
Do not open or paste `~/.databrickscfg` anywhere. If the browser cannot open, the docs describe a device-code login for machines without a browser; it needs a newer CLI and an admin setting, so it may not exist for you.

## 5. Build the bundle

The labs stay in `modules/`; the script assembles them into `academy-bundle/build/` (not committed). Nothing here talks to Databricks.

```powershell
python scripts/build_academy_bundle.py --tier core --pipeline 05
```
Expected: `built 11 modules into ...\academy-bundle\build (pipeline slot: 05)` and a line saying module 06 was skipped (only one pipeline at a time, see below).
Read `academy-bundle/build/BUILD_REPORT.md`: it lists, per module, what was reused, renamed and dropped.

Choices you can make now:

| You want | Command |
|---|---|
| Modules 00 to 10 and 15, pipeline of module 05 | `python scripts/build_academy_bundle.py --tier core --pipeline 05` |
| Same, but the medallion pipeline (06) instead of 05 | `python scripts/build_academy_bundle.py --tier core --pipeline 06` |
| Modules 11 to 14 (need more from the workspace, see matrix) | `python scripts/build_academy_bundle.py --tier ops` |
| The capstone | `python scripts/build_academy_bundle.py --tier capstone` (it picks pipeline 99 by itself; `--pipeline 99` is optional) |
| Everything, to test the limits on purpose | `python scripts/build_academy_bundle.py --tier all --pipeline all` |

Why one pipeline by default: the limits page says "One active pipeline per pipeline type", and does not define "active". Whether a deployed but idle pipeline counts is **unknown**. Build with `--pipeline all` later to find out, and log it.
Pick one tier at a time and deploy that. The tiers are different bundles (`academy_core`, `academy_ops`, ...); building `all` after `core` would try to create the same job names again.

### Build from the configuration file

If you filled `academy.config.yml` (copy of `academy.config.example.yml`, see `scripts/academy_config.py`), you can skip the choices above:

```powershell
python scripts/build_academy_bundle.py --config academy.config.yml
```
- The file is used by default when it exists in the repo root; without it the build works exactly as before.
- `modules` selects the modules. Of the pipeline modules (05, 06, 12, 99) only the first one listed gets the single Free Edition pipeline slot; the others are reported as skipped.
- `workspace.catalog`, `workspace.env_prefix` and the `schemas` names become the defaults of the bundle variables (and of target `dev`). Governance values become defaults only if a built module declares a variable for them; otherwise `BUILD_REPORT.md` says they were ignored.
- If you also pass `--tier`, `--pipeline` or `--with-cluster-policy`, the flags choose the modules and `BUILD_REPORT.md` says so.
- The profile in the file is never written into the bundle. The build also writes `.databricks/bundle/dev/variable-overrides.json` (only variables the bundle declares; `--no-overrides` skips it).
- Nothing is deployed: you still run `bundle validate` and `bundle deploy` with `--profile <your-profile>`.

## 6. Smoke test: the module 00 hello job (this is where you find out if the CLI works at all)

Use the small original lab, not the big bundle. If something breaks, you want the smallest possible suspect.

```powershell
cd modules/00-welcome/lab
```
```powershell
databricks bundle validate -t dev --profile <your-profile>
```
Expected (docs: [bundle validate](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-validate)): a summary with name, target, host, user and path, then `Validation OK!`.

```powershell
databricks bundle deploy -t dev --profile <your-profile>
```
Expected: the deploy ends without an error. Older CLI versions print `Deployment complete!`; our first test with CLI 1.14 did not print it. The job is named with the development prefix `[dev <your short name>]` ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes#development-mode)).

```powershell
databricks bundle run hello_job -t dev --profile <your-profile>
```
Expected: a run URL, then success; the task log prints the greeting.

If all three steps worked: the CLI and bundles work on your Free Edition workspace. Log it. If one failed: copy the **exact** error text into the log and stop. Do not guess a fix from memory; the docs are the source.

Clean up the smoke test (the destroy scope is explained in step 12):

```powershell
databricks bundle destroy -t dev --profile <your-profile>
```
```powershell
cd ../../..
```

## 7. Set the catalog (and anything else) with variables

Variables are deploy-time values ([Substitutions and variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables#set-a-variables-value)). Three documented ways: `--var="name=value"` on the command,
an environment variable named `BUNDLE_VAR_<name>`, or the `variables` of a target. The big bundle has these, all with defaults (see `academy-bundle/build/databricks.yml`):

| Variable | Default | Meaning |
|---|---|---|
| `catalog` | `workspace` | the one catalog for every module |
| `env_prefix` | `dev_` (dev) / empty (prod) | prefix of every schema: layer schemas (`dev_bronze`) and `<env_prefix>sandbox_mNN` for modules not moved yet; no user name in it |
| `m03_row_count`, `m08_row_count`, `m09_row_count`, `m10_rows` | `"1000"` (prod `"5000"`) | synthetic row counts |
| `m02_reader_group` | `account users` | group that gets read grants in module 02; may not exist on Free Edition (unknown), change it if deploy complains |
| `m07_alert_email` | `data-team@example.com` | goes nowhere; put your own address |
| others (`m00_greeting`, `m04_batch`, ...) | the lab's own default | |

Example: `--var="catalog=<your-catalog>" --var="m07_alert_email=<your-email>"`. Note: bundle variables are fixed at deploy time; to change a value, deploy again ([docs note](https://docs.databricks.com/aws/en/dev-tools/bundles/variables#set-a-variables-value)).
Keep the same `--var` flags on **every** command (validate, deploy, run, destroy), or set them as `BUNDLE_VAR_` variables once.

## 8. Validate the big bundle

```powershell
cd academy-bundle/build
```
```powershell
databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Expected: summary, `Validation OK!`. Warnings about unknown properties would mean the schema of your CLI differs from the one we checked (v1.14.0): upgrade the CLI first.
Optional preview of what a deploy would create (documented, but a newer feature: check `databricks bundle plan -h` on your version):

```powershell
databricks bundle plan -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```

## 9. Deploy

```powershell
databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
What the docs say development mode does: prefixes names of deployed resources with `[dev <short_name>]`, pauses schedules and triggers (modules 07 and 99 have a paused schedule anyway), and allows concurrent runs.
Module 08 builds a wheel on your machine first (`uv build --wheel`): if `uv` is missing, the deploy fails there. Deploying only creates things; it starts no job, so it cannot hit the 5-task cap.
Look at what exists:

```powershell
databricks bundle summary -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Expected: the bundle name, target, and a list of jobs, pipelines, schemas and volumes with links (docs: [bundle summary](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-summary)).

## 10. Run the first job, then the others, one at a time

```powershell
databricks bundle run m00_hello_job -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Expected: a run URL, then success. Job keys follow the pattern `mNN_<lab job key>`. In a single lab the keys stay without the prefix (`hello_job`, `explore_trips`, `delta_lifecycle`, `land_and_ingest`, `build_gold`). Suggested order (each waits for the previous one; this is the Free Edition way: one thing at a time):

| Order | Run | What it makes (schema `<env_prefix>sandbox_mNN`, or the layer schemas for 04, 05, 06, 08, 15, 99) |
|---|---|---|
| 1 | `m00_hello_job` | prints a greeting (the same job you already ran in the smoke test, now from the big bundle) |
| 2 | `m01_explore_trips` | a summary of the `samples.nyctaxi.trips` sample table |
| 3 | `m03_delta_lifecycle` | a Delta table through create, merge, evolve, inspect |
| 4 | `m04_land_and_ingest` | JSON files in the volume `landing.partner_orders`, then `bronze.partner_orders` via Auto Loader |
| 5 | `m05_generate_landing`, then `bundle run m05_orders_pipeline`, then `m05_apply_governance` | landing files in `landing.web_feed`, then the pipeline update (bronze, silver, `gold_sales`; only if the pipeline slot is 05), then column comments and tags |
| 5b | `m06_medallion_run` (job parameter `batch`: 1, then 2) | landing, bronze, silver, `gold_sales`, `gold_shared`, comments and tags (only if the pipeline slot is 06, see `--pipeline 06`) |
| 6 | `m07_daily_orders` | ingest, branch, for-each over regions (concurrency 2), publish |
| 7 | `m08_orders_tx` | wheel job: transform (`bronze.pos_orders`, `silver.pos_order`, `gold_sales.pos_daily_revenue`), check, then comments and tags |
| 8 | `m09_generate_data` | synthetic orders table |
| 9 | `m10_orders_pipeline` | schema + volume + generate + summarise |
| 10 | `m15_build_gold` | table `gold_sales.store_order` for the sharing lab |

Module 02 has no job: its schema and volume exist after the deploy. Modules 06, 12, 99 (pipelines), 11, 13, 14 are in other tiers or need another `--pipeline`.
To run the simple ones in a row without clicking, there is a generated job that calls them **one after the other**:

```powershell
databricks bundle run academy_chain -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
It ran for real only for the tier `ops` (log row 46); the tier `capstone` has no chain (one job), and its job was run on its own (row 46). The `core` chain ran too (log row 47, with `--pipeline 05`). It skips 05 (manual pipeline step) and 07 (fan-out). Pass job parameters with `--params` (docs: [bundle run](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-run)) where a job has them, for example the `batch` of module 06 or 99.

## 11. Read the results

- The `bundle run` output ends with the run status and a URL. Open it to see each task and its log.
- `databricks bundle summary` (step 9) gives deep links to every resource.
- Tables and volumes: Catalog in the workspace, `<your-catalog>`, schema `dev_bronze`, `dev_silver`, `dev_gold_sales` and so on (modules 04, 05, 06, 08, 15, 99) or `dev_sandbox_mNN` (the others).
- Each module's own README (`modules/<NN>-.../lab/README.md`) says what to look at and what the expected output is.
- A task that fails is data, not a verdict on you. Copy the error text to the log. Wrong guesses cost quota; right questions are free.

## What to expect when a limit is hit

What the limits page says ([top of the page](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)): if you exceed your quota, your workspace's compute resources are shut down and unavailable for the rest of the day
(in extreme cases, the rest of the month); your data and settings are not deleted; you resume when the limit resets.
So: stop running things for the day, do not redeploy in a loop, and come back tomorrow. Other limits (5 concurrent job tasks, one active pipeline per type, one 2X-Small warehouse) have no documented error text on that page.
When you hit one, **write the exact message in the log**. That is the missing documentation, and you are the one who can write it.

## 12. Stop and clean up

```powershell
databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
What the docs say ([bundle destroy](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-destroy)): it permanently deletes the previously deployed jobs, pipelines and artifacts (and other resources) of that bundle, target and workspace, and cannot be undone.
It asks you to confirm; `--auto-approve` skips the question (do not use it while you are learning).

Mind the data:

- **Schemas and volumes defined as bundle resources** (modules 02, 04, 05, 06, 08, 10, 15, 16, 17 and 99; the layer schemas `landing`, `bronze`, `silver`, `gold_*` are declared once and shared by every module that uses them) are bundle resources: the `bundle destroy` page lists jobs, pipelines and artifacts and does not name schemas or volumes, so `destroy` probably deletes them, but this has to be verified by running it. The docs pages we read do not say what happens to the tables inside. `DROP SCHEMA` refuses a non-empty schema by default (`RESTRICT`)
  ([DROP SCHEMA](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-drop-schema)); whether the destroy fails or cascades is **unknown**. Look at what is inside before you destroy.
- **Schemas created by the job scripts** (every other module, i.e. all except 02, 04, 05, 06, 08, 10, 15, 16, 17 and 99) are **not** bundle resources, so `destroy` leaves them and their tables. Remove them yourself in the SQL editor when you are done, for example
  `DROP SCHEMA IF EXISTS <your-catalog>.dev_sandbox_m03 CASCADE;` (per the page above, CASCADE soft-deletes the schema and its child objects; data of managed tables and volumes stays for a recovery period, 7 days by default). Check the schema name twice. Then check again.
- The `.databricks/` folder next to `databricks.yml` is local state; it sits under the git-ignored `build/` folder.
- Deployed files live in the workspace under the bundle's root path (default `~/.bundle/<bundle name>/<target>`, per the deploy docs). The destroy page speaks of jobs, pipelines and artifacts; look at that folder afterwards and delete what is left.
- Changing the bundle name, the target or the workspace makes the CLI forget the link to the deployed resources ([deploy docs](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#bundle-target-and-identity)): destroy first, then change.

## 13. Record what happened

Open [LAB_TEST_LOG.md](LAB_TEST_LOG.md) and add a row per module: date, CLI version, command, result, error text. Evidence first, conclusions second.
The field `lab_tested: true` in a module's `module.yml` is set **only by the owner**, after a real run with evidence in the log. Not by a script, not by an AI assistant, not by hope.

---

## If something goes wrong (a short list, not a replacement for the docs)

| Symptom | What to check |
|---|---|
| `bundle validate` complains about a catalog or a variable | the `--var` flags on this very command; the catalog name in Catalog |
| Deploy fails on permissions for the `users` group (prod target) | the group is an assumption copied from the labs; edit `permissions` of the `prod` target in your generated file, or stay on `dev` |
| Deploy fails for module 02 grants | `m02_reader_group` (default `account users`) may not exist for you; pass another group, or none |
| Deploy fails in module 08 | is `uv` installed and on the PATH? |
| Files missing in the workspace after deploy | the build keeps `sync.include` for `resources/**` and `mNN/**`, because `.gitignore` rules can hide files from sync ([sync include and exclude](https://docs.databricks.com/aws/en/dev-tools/bundles/reference#include-and-exclude)); check the `.gitignore` files above the build folder |
| A pipeline refuses to start | the single pipeline slot; stop the other pipeline and log what the message says |
| Everything stopped for the day | the quota behaviour above; tomorrow is another day |

Final thought: a deploy that fails with a clear error is a good first date. It tells you something true about the other party.

---

## The modular path (base bundle + one module at a time)

This is a second way to deploy, next to the big bundle above. Instead of one generated bundle, you deploy `base/` once and then one module bundle at a time. It was run on a Free Edition workspace for modules 04, 08, 15, 05, 06 and 99 ([LAB_TEST_LOG.md](LAB_TEST_LOG.md), rows 21 to 28). Modules 05, 06 and 99 (pipelines) also use the base now (rows 26 to 28). Modules 00, 01, 02, 03, 07, 09 and 10 are standalone, declared by the lab itself. Design and reasons: [DESIGN_MODULAR_BUNDLES.md](DESIGN_MODULAR_BUNDLES.md).

**1. Fill the configuration file once.** Copy `academy.config.example.yml` (repo root) to `academy.config.yml`, replace the `<placeholders>` and check the catalog (`workspace` on Free Edition). Names only: no host, token or password. Then:

```powershell
python scripts/academy_config.py --apply
```

It writes `.databricks/bundle/dev/variable-overrides.json` into each bundle that declares those variables. The CLI reads it on `validate`, `deploy` and `run` ([variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)). If you also pass `--var`, the `--var` wins. The profile is **not** in the file: every command below keeps `--profile <your-profile>`.

**2. Deploy the base once** (from the `base/` folder). It creates the layer schemas `landing`, `bronze`, `silver`, `gold_shared`, `gold_sales`, with the prefix `dev_` in dev:

```powershell
databricks bundle deploy -t dev --profile <your-profile>
```

**3. Deploy and run a module** (from its `lab/` folder, for example `modules/04-ingestion/lab`). The module does not declare the schemas, it uses them by name. Follow the steps of its `lab/README.md` for the run command and the variables it needs:

```powershell
databricks bundle deploy -t dev --profile <your-profile>
```

Why only the base declares the schemas: two bundles declaring the same schema fail with `SCHEMA_ALREADY_EXISTS` (log row 18).

**4. Clean up in this order.**

1. Destroy each module (`databricks bundle destroy -t dev --profile <your-profile>`, from its `lab/` folder). It removes the module's jobs, volume or wheel, and for 05, 06 and 99 the pipeline. **It leaves the tables (and views) the module wrote** in the base schemas (log rows 20, 23 to 28).
2. Drop those tables (the module README lists them; `DROP TABLE` in the SQL editor, or `databricks tables delete`, which the tests used).
3. Destroy the base **last**. It deletes the five schemas and **everything inside them** (log rows 20, 21).

**Two things that went wrong once.**

- After a destroy, a redeploy of module 04 uploaded 4 files instead of 6 and the job could not read `src/land_files.py`. Deleting the local folder `.databricks/bundle/dev/sync-snapshots` and deploying again fixed it (log row 22). Only the stale local state was observed; the exact cause is not proven.
- Free Edition is for non-commercial use and allows one active pipeline per type ([limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). Modules with a pipeline (05, 06, 99) compete for that slot: run one at a time and destroy it before the next.

Not tested yet: deploying two modules on the same base and then destroying in the wrong order (base first); how to set the profile from a file.
