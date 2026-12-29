# Design: modular bundles and one configuration file

Status: **design, partly tested.** Written 2026-12-29 after the owner asked for (1) one bundle per module that can be used piece by piece, with the complete bundle at the end, and (2) one generic configuration file that a learner fills in once. Table names stay fixed inside the modules (owner's decision).

## Why we are doing this

Today every lab is a standalone bundle and a generator merges them into the big bundle. A learner has to pass `--var`, the profile and the catalog by hand on every command, and the big bundle is chosen with generator flags. Layer schemas (`bronze`, `silver`, `gold_*`) are shared by several modules, so they cannot be declared by each module.

## Tested on a real workspace (2026-12-29, Free Edition, CLI 1.14.0)

| # | Test | Result |
|---|---|---|
| 1 | A base bundle declares `dev_landing` and `dev_bronze` | ok, 2 schemas created |
| 2 | The standalone lab 04 (which declares the same schemas) is deployed on top | **fails**: `SCHEMA_ALREADY_EXISTS` ("Schema 'dev_bronze' already exists"). Two bundles cannot declare the same schema |
| 3 | Module 04 without schema declarations, using the names `${var.env_prefix}landing` and `${var.env_prefix}bronze` | deploy created only the job and the volume; the job ran `TERMINATED SUCCESS` (about 70 s) |
| 4 | `bundle destroy` of the module only | deleted the job and the volume; the base schemas stayed. **The table the module wrote (`dev_bronze.partner_orders`) also stayed** |
| 5 | `bundle destroy` of the base | deleted the schemas (and the table inside) |

What this settles: a **base bundle** must own the shared schemas, and modules must use them **by name**, not as bundle resources. Consequences: deploy the base first, destroy it last; a module that is destroyed leaves its tables in the shared schema, so each module needs a documented cleanup step (a `cleanup` job or a `DROP TABLE` list).

## Shape

```
academy.config.yml            the one file a learner edits (an example file is in the repo, with placeholders only)
base/                         bundle: catalog, env prefix, the layer schemas (declared once)
modules/NN-slug/lab/          bundle per module: uses the schemas by name, owns its jobs, pipelines and volumes
build/                        generated: the complete bundle (all chosen modules), as today
scripts/academy_config.py     reads academy.config.yml and writes what each bundle needs
```

### The configuration file

Four blocks, each already filled with the recommended value and two lines of explanation that the learner may delete:

1. `workspace`: profile, catalog (`workspace` on Free Edition), environment prefix (`dev_`, empty in prod).
2. `schemas`: names of the layers (`landing`, `bronze`, `silver`, `gold_<domain>`). Rename or delete a layer you do not want.
3. `governance`: tag names (`domain`, `owner`, `classification`, `pii`), owner, the group that may read gold. `account users` exists on Free Edition (module 02 grants worked); other groups are unknown.
4. `modules`: which modules to include.

Table names are **not** in the file.

### How the values reach the bundles

The variables page documents two ways that need no `--var` on each command: the file `.databricks/bundle/<target>/variable-overrides.json` (read on `validate`, `deploy` and `run`, and the page says to use the same approach at deploy and run time) and environment variables named `BUNDLE_VAR_<name>` ([Substitutions and variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables), read 2026-12-29). The script writes the overrides file into each bundle folder; it is generated, ignored by git, and holds no secret. The profile is not a variable: how a profile is set from a file instead of `--profile` is still to be tested (candidates: `workspace.profile` in the target, or `DATABRICKS_CONFIG_PROFILE`).

## Order of work

1. Config file format and `scripts/academy_config.py`, with a test that reads the example file. Not touching the labs.
2. `base/` bundle (schemas once). Test: deploy, destroy. **Done 2026-12-29**: five schemas created with the names from the config file and no `--var`; destroy removed them (log row 21).
3. Move modules to "use schemas by name", one PR per group (**04, 08, 15, 05, 06 and 99 done 2026-12-29**, log rows 22 to 28): 04, 08, 15 first (tested today), then 05, 06 (pipelines: schema names go in the pipeline `configuration`, as in PR 18), then 99.
4. Generator reads the same file and builds the complete bundle; the old flags stay as a fallback until the new path is tested.
5. Update the deploy guide and the pilot page; add the cleanup step to every module README.

## Still to test before writing code

- Tested 2026-12-29 (`bundle validate`, no deploy): a `variable-overrides.json` in a module folder wins over the target's `variables` and over the default (catalog and `env_prefix` resolved to the values of the file, schemas named `zz_bronze`, `zz_landing`). Tested the same day with a real `deploy` and `run` (log row 33): both read it.
- Profile: tested with the environment variable `DATABRICKS_CONFIG_PROFILE` (named in the [unified authentication page](https://docs.databricks.com/aws/en/dev-tools/auth/unified-auth), read 2026-12-29): deploy and run worked with no `--profile` (log row 33). Without any profile the CLI falls back to the machine's default profile (log row 34): never run without one. The profile is not put in a file of the repo.
- Two modules deployed in sequence on the same base, then destroyed in the wrong order (base first): what is left?
- A pipeline module (06) with the schemas coming from the base.
