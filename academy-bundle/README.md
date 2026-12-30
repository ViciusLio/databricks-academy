# academy-bundle: the whole Academy as one bundle

**Nothing in this folder was executed against a workspace.** The files were generated and checked offline against the CLI's JSON schema
(`python scripts/validate_bundles.py`). Whether the CLI and bundles work on Databricks Free Edition is **not stated in the docs**; the guide
has a smoke test to find out. Every command carries `--profile <your-profile>` (a placeholder for a profile you created yourself).

## The idea in one minute

The module labs (`modules/*/lab/`) stay the **single source of truth**. This folder holds no copy of them. A script reads the labs and builds
one bundle in `academy-bundle/build/` (not committed, rebuild any time):

```powershell
python scripts/build_academy_bundle.py --tier core --pipeline 05
cd academy-bundle/build
databricks bundle validate -t dev --profile <your-profile>
```

Step by step guide for a first deploy: [docs/DEPLOY_ACADEMY.md](../docs/DEPLOY_ACADEMY.md) (Italiano: [docs/DEPLOY_ACADEMY.it.md](../docs/DEPLOY_ACADEMY.it.md)).
What fits Free Edition, module by module: [docs/FREE_EDITION.md](../docs/FREE_EDITION.md). Where to write results: [docs/LAB_TEST_LOG.md](../docs/LAB_TEST_LOG.md).

## Why a generator and not `include: ../modules/...`

1. **Keys collide.** Several labs use the same resource keys (`landing` volume in 02, 06, 10 and 99; `build_gold` job in 14 and 15) and the same
   variable names (`schema`, `row_count`). Included files are merged by key, so one lab would silently overwrite another.
2. **The docs do not promise that `include` can leave the bundle root.** They say the globs are "relative to the location of the bundle configuration file"
   ([bundle configuration reference, include](https://docs.databricks.com/aws/en/dev-tools/bundles/reference#include)).
   (In an offline test with CLI v1.14.0 and no credentials, a glob such as `../outside/*.yml` was read. That is one observation of one version, not a doc statement,
   and it would not fix point 1 anyway.)
3. Lab files are found by relative paths (`../src/x.py`). Files outside the bundle root only reach the workspace through `sync.paths`, which the docs describe
   as re-anchoring the root to a common ancestor ([sync.paths](https://docs.databricks.com/aws/en/dev-tools/bundles/reference#syncpaths)). That is a lot of behaviour to trust without a first run.

So the script copies each lab's `src/` (and `sql/`) into `build/mNN/` and writes the resource files with prefixed keys.

## What the build changes in each lab (and nothing else)

| Item | Rule |
|---|---|
| Resource keys | `<key>` becomes `mNN_<key>`; every `${resources.<type>.<key>...}` reference is rewritten to match |
| Names of jobs, pipelines, cluster policies | prefixed with `mNN_` |
| Variable `catalog` | shared by all modules (one catalog) |
| Variables `schema` and `schema_name` | replaced by `${var.env_prefix}sandbox_mNN`: **one schema per module**, for example `dev_sandbox_m03` (dev) or `sandbox_m03` (prod); see [the naming standard](../docs/NAMING_STANDARD.md) |
| Any other variable | becomes `mNN_<name>` with the lab's own default; the lab's per-target overrides (for example `row_count: "5000"` in prod) are carried over |
| Relative paths | `../src/x.py` becomes `../mNN/src/x.py` |
| Targets | two shared targets, `dev` (development mode) and `prod` (production mode, `run_as` your own user, `CAN_VIEW` for `users`). Lab-level `run_as`, `permissions` and `presets` are not carried over; `build/BUILD_REPORT.md` lists them |
| `bundle.engine` | set to `direct` only with `--with-cluster-policy` (module 13's policy needs it, per that lab) |

Slides, theory, `sources.yml` and `module.yml` are never touched.

## Profiles of the deploy ("tiers")

These are choices of *what to deploy*. They are not CLI profiles (those are the `--profile <your-profile>` credentials).

| Tier | Modules | Bundle name | Idea |
|---|---|---|---|
| `core` | 00 to 10 and 15 | `academy_core` | what the documented limits allow. Start here |
| `ops` | 11, 12, 13, 14 | `academy_ops` | modules whose labs lean on features the Free Edition pages do not mention or exclude (system tables, policies, service principals, Genie resources). Try after `core` |
| `capstone` | 99 | `academy_capstone` | the end to end project; needs the single pipeline slot |
| `all` | every module above | `academy_all` | everything in one bundle; Free Edition quotas will bite |

Modules 16 and 17 are now on `main`, but they are **not mapped yet** (the lines in `scripts/build_academy_bundle.py` are still commented out):
when they are reviewed, add them to `MODULES` in `scripts/build_academy_bundle.py` (the commented lines show where) and to the matrix.
Do not assume they fit: a module that creates Apps, Lakebase projects or serving endpoints needs a check against the Free Edition quotas first.

## One pipeline at a time

The limits page says "One active pipeline per pipeline type". Modules 05, 06, 12 and 99 each define a Lakeflow pipeline. `--pipeline` gives the slot to one of them
(`05` by default for `core`); the other pipeline modules are **skipped entirely** (their jobs would point at a pipeline that is not there) and listed in the report.
`--pipeline all` builds them all, on purpose, to test what "active" means in practice. The page does not define "active": whether a deployed but idle pipeline counts is unknown.

```powershell
python scripts/build_academy_bundle.py --tier core --pipeline 06     # medallion instead of module 05
python scripts/build_academy_bundle.py --tier all --pipeline all     # to find out where the limit really bites (expect errors)
```

## Free Edition guard rails in the build (a lint, not a proof)

The build fails if a resource defines a cluster (`new_cluster`, `job_clusters`, `existing_cluster_id`, pipeline `clusters`), if a pipeline is not `serverless: true`, if it
meets a resource type outside the reviewed list (jobs, pipelines, schemas, volumes, cluster policies), or if a job's widest level of tasks exceeds 5
(a for-each task counts as 1 plus its concurrency). The cluster policy of module 13 is left out unless you ask for it.

An optional job `academy_chain` runs the other jobs strictly one after the other (`run_job_task`), so one click does not start many tasks at once. It is generated. The chains of the tiers `ops` (11 to 14) and `core` (rows 46, 47 of docs/LAB_TEST_LOG.md) ran to the end on Free Edition on 2026-12-30; the tier `all` was not run, and it
skips modules 05 (needs a manual pipeline step) and 07 (for-each fan-out).

## Build from the configuration file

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

## Files

```
academy-bundle/
  README.md       this file (committed)
  build/          generated, git-ignored: databricks.yml, resources/, m00/ ... m15/, BUILD_REPORT.md
scripts/build_academy_bundle.py   the generator (committed)
```

`python scripts/validate_bundles.py` builds six variants (five tier/pipeline combinations and one from the example config) into a temporary folder and validates them with the module labs.
