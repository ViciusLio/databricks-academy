# Lab test log

**Nothing has been run yet.** This file starts empty on purpose. Every row below the template is written by the person who ran the command, from the real terminal, never from memory and never by a script or an AI assistant.
(Nothing was executed against a workspace by the authors of this file, the guide or `academy-bundle/`.)

## The rule

`lab_tested: true` in a module's `module.yml` is set **only by the owner**, after a real run with evidence in this log: the command, the CLI version, the date, and the real output or error text.
No evidence, no `true`. A run that failed is still evidence, and a useful one. If you are not sure whether a row proves the lab works, leave `lab_tested` as it is and write the doubt in the Notes column.

## How to fill it

1. Run the commands of [DEPLOY_ACADEMY.md](DEPLOY_ACADEMY.md) (or the module's own lab README).
2. Right after each command, add a row. One row per command is better than one row per module.
3. Copy the **exact** error text between backticks (cut secrets, hosts and your name; see the privacy line below). Do not paraphrase it.
4. Result is one of: `ok`, `failed`, `partial`, `limit` (a Free Edition limit was hit; quote the message), `skipped`.
5. Privacy: this repository is public. No workspace host, no profile name, no tokens, no emails, no real names. Replace them with `<workspace-url>`, `<your-profile>`, `<you>`.

## Run context (fill once per session)

| Field | Value |
|---|---|
| Date | |
| Edition | Free Edition / other |
| CLI version (`databricks -v`) | |
| Python version | |
| `uv` version (module 08) | |
| Built with | `python scripts/build_academy_bundle.py --tier ... --pipeline ...` |
| Target | dev / prod |

## Smoke test (do this first)

| Date | CLI version | Command | Result | Error text (exact) | Notes |
|---|---|---|---|---|---|
| | | `databricks bundle validate -t dev --profile <your-profile>` (module 00 lab) | | | |
| | | `databricks bundle deploy -t dev --profile <your-profile>` (module 00 lab) | | | |
| | | `databricks bundle run hello_job -t dev --profile <your-profile>` (module 00 lab) | | | |
| | | `databricks bundle destroy -t dev --profile <your-profile>` (module 00 lab) | | | |

## Big bundle

| Date | CLI version | Command | Result | Error text (exact) | Notes |
|---|---|---|---|---|---|
| | | `databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"` | | | |
| | | `databricks bundle deploy -t dev ...` | | | |
| | | `databricks bundle summary -t dev ...` | | | |

## Per module

One block per module you ran. Add the rows you need; the module list follows [FREE_EDITION.md](FREE_EDITION.md).

| Module | Date | CLI version | Command | Result | Error text (exact) | Evidence (run URL without host, task log line) | Notes |
|---|---|---|---|---|---|---|---|
| 00 welcome | | | `databricks bundle run m00_hello_job ...` | | | | |
| 01 platform | | | `databricks bundle run m01_explore_trips ...` | | | | |
| 02 unity-catalog | | | (deploy only: schema, volume, grants) | | | | |
| 03 delta | | | `databricks bundle run m03_delta_lifecycle ...` | | | | |
| 04 ingestion | | | `databricks bundle run m04_land_and_ingest ...` | | | | |
| 05 pipelines | | | `m05_generate_landing`, then `m05_orders_pipeline` | | | | |
| 06 medallion | | | `m06_medallion_run` (needs `--pipeline 06`) | | | | |
| 07 orchestration | | | `databricks bundle run m07_daily_orders ...` | | | | |
| 08 transformations | | | `databricks bundle run m08_orders_tx ...` | | | | |
| 09 dabs-101 | | | `databricks bundle run m09_generate_data ...` | | | | |
| 10 dabs-advanced | | | `databricks bundle run m10_orders_pipeline ...` | | | | |
| 11 cicd | | | `databricks bundle run m11_orders_report ...` | | | | |
| 12 audit-observability | | | `m12_refresh_checked_orders` (needs `--pipeline 12`), SQL files by hand | | | | |
| 13 security-cost | | | `m13_tagged_job`; policy only with `--with-cluster-policy` | | | | |
| 14 genie-aibi | | | `databricks bundle run m14_build_gold ...` (big bundle; the single lab key is `build_gold`) | | | | |
| 15 sharing | | | `databricks bundle run m15_build_gold ...` (big bundle; the single lab key is `build_gold`); SQL files by hand | | | | |
| 99 capstone | | | `m99_great_work_run` (`--tier capstone` picks pipeline 99 by itself; `--pipeline 99` is optional) | | | | |

## Limits hit (write the message, it is the missing documentation)

| Date | What I was doing | Limit (from the limits page) | Exact message | What happened next (for how long was compute off?) |
|---|---|---|---|---|
| | | | | |

## Questions we want answered by real runs

- Do the CLI and bundle commands work on Free Edition at all?
- Does `--pipeline all` deploy and run, or does "one active pipeline per pipeline type" stop it? Which message?
- Do the `samples` catalog, the catalog you chose and the groups `users` and `account users` exist, and can you grant to them?
- Does `bundle destroy` delete a bundle-created schema that still contains tables, or fail?
- Can you read any `system.*` table (modules 12, 13, 99)?
- Do `CREATE SHARE` and metric views (`WITH METRICS`) work (modules 14, 15, 99)?

Only after the rows above exist does anyone get to say "tested".

## First runs (2026-12-29)

Run by the owner by hand: CLI 1.14.0, Windows, Python 3.15, `uv` 0.14.0. Host, mail and ids removed. Reported to the coordinator through the book session. Rows 1 to 11 were predicted before the result (partial prediction on row 6); row 12 was not.

| # | Workspace | Command | Result | Exact text / data |
|---|---|---|---|---|
| 1 | company workspace (account A) | `bundle validate -t dev --profile <p>`, lab 00 | ok | `Validation OK!` |
| 2 | company workspace (account A) | `bundle deploy -t dev --var="greeting=Ciao"`, lab 00 | FAILED | `Files: 4 uploaded`, then job creation refused: organization "has been cancelled or is not active yet" (403 PERMISSION_DENIED) on `POST /api/2.2/jobs/create`. Not a bundle problem: upload and login worked |
| 3 | personal Free Edition | `validate`, `deploy --var="greeting=Ciao"`, `bundle run hello_job`, lab 00 | ok | three commands OK: the CLI and bundles run on Free Edition |
| 4 | personal Free Edition | `destroy`, lab 00 | ok | output not recorded |
| 5 | personal Free Edition | `build_academy_bundle.py --tier core --pipeline 05` | ok | bundle `academy_core` built |
| 6 | personal Free Edition | `bundle deploy -t dev --var="catalog=main"` (big bundle) | FAILED | `uv` not recognised during `uv build --wheel` (the build starts it in `cmd`: `uv` must be on the PATH of the process). Then `Catalog 'main' does not exist. (404 CATALOG_DOES_NOT_EXIST)` |
| 7 | personal Free Edition | `databricks catalogs list` | info | `system`, `samples`, `workspace`: the writable catalog is `workspace` |
| 8 | personal Free Edition | `bundle deploy -t dev --var="catalog=workspace"` | ok | `Resources: 9 created, 9 changed, 0 deleted, 0 unchanged`. No `Deployment complete!` line. Module 02 grants were created: the group `account users` exists. The failed first deploy had already created 9 jobs |
| 9 | personal Free Edition | `bundle summary` | info | 11 jobs, 1 pipeline, 2 schemas, 2 volumes. Declared schemas were named `dev_<user>_academy_dev_m02` and `..._m10` (development prefix applied) while jobs used `academy_dev_mNN`. Fixed in the generator, see NAMING_STANDARD.md |
| 10 | personal Free Edition | `bundle run m00_hello_job` | ok | `TERMINATED SUCCESS` in about 30 s; log: `Hello from the Academy! target=dev catalog=workspace schema=academy_dev_m00` |
| 11 | personal Free Edition | `bundle destroy -t dev --var="catalog=workspace"` (asks to confirm, answered `y`) | ok | `Destroy: 16 deleted`: 11 jobs, 1 pipeline, 2 declared schemas, 2 volumes. CLI warnings: "Any underlying data may be lost" for schemas; managed volume files are deleted from cloud storage within 30 days; for the pipeline, managed streaming tables and materialized views are deleted (`cascade_on_destroy: false` keeps them); all files under `.bundle/academy_core/dev` are deleted. No `complete` line |
| 12 | personal Free Edition | job `academy_chain` of the big bundle (after the rename, via `bundle run`) | ok | the owner reported the chain finished successfully; no per-module detail was recorded |

What these rows settle:

- `Deployment complete!` is not in the CLI 1.14.0 output, neither for deploy nor for destroy.
- `destroy` deletes the declared schemas and volumes (rows 11). Still unknown: a schema that holds tables created by jobs.
- Development prefix on declared schemas: observed (row 9).
- The default catalog `main` does not exist on this Free Edition workspace; `workspace` does (rows 6, 7).
- `uv` must be on the PATH of the process that runs `databricks bundle deploy` (row 6).
- `-t dev` together with `--profile` was accepted by CLI 1.14.0 in every command. The bundle-commands page still recommends `--profile` without `--target`.

Not run yet: m01, m03, m04, m05 and its pipeline, m07, m08, m09, m10, m15 one by one; tiers `ops` and `capstone`; modules 11 to 17; orphan schemas after destroy (check in Catalog).
