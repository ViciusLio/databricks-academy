# Pilot path (first group of learners)

Status: **a cautious first route, not a promise.** It is built only from what was actually run on 2026-12-29 (see `docs/LAB_TEST_LOG.md`) and from what is still untested. Anything marked "not run yet" may fail. Please report what you see.

## Before you start (everyone, on their own account)

1. Make your own **Databricks Free Edition** workspace (not a company workspace: a company workspace refused job creation in our first try, 403). Free Edition is for non-commercial use: check the terms if your group is a work group ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Install the Databricks CLI, Python 3.10+ and `uv`, and make sure **`uv` is on the PATH** of the terminal where you deploy (a deploy failed at `uv build --wheel` when it was not).
3. Create your own CLI profile (module 00) and use your own profile name instead of `<your-profile>`.
4. The writable catalog on Free Edition was **`workspace`** (`main` did not exist). Check yours with `databricks catalogs list --profile <your-profile>` and write it in the configuration file (next section).
5. The CLI may not print `Deployment complete!`. A deploy that ends without an error is fine.

## Set up once: the configuration file and the base bundle

The modules that use the base (see the table below) share five layer schemas that the `base/` bundle creates once. You fill one file, not a pile of `--var` flags.

1. Copy `academy.config.example.yml` to `academy.config.yml` (the copy is ignored by git). Replace the placeholders: `<your-profile>`, `<your-name>`, and the catalog if yours is not `workspace`. The file holds names only: never a host, a token or a password.
2. Run `python scripts/academy_config.py --apply`. It writes `variable-overrides.json` files that the CLI reads on `validate`, `deploy` and `run` ([variables docs](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)). A `--var` on the command line always wins over that file.
3. The profile is **not** in the config file: every command still carries `--profile <your-profile>`. Instead of typing it each time you can set the environment variable `DATABRICKS_CONFIG_PROFILE` to your profile name in your terminal (tested, log row 33). Never run a command with neither: the CLI then uses the default profile of your machine, which may be another workspace (log row 34).
4. Deploy `base/` first: `databricks bundle deploy -t dev --profile <your-profile>` from the `base/` folder. Then deploy the modules you want, one at a time, each from its own `lab/` folder.

Two bundles that declare the same schema fail with `SCHEMA_ALREADY_EXISTS` (tested, log row 18). That is why only `base/` declares the layer schemas.

## Which modules use the base

| Group | Modules | Meaning |
|---|---|---|
| Use the base | 04, 08, 15, 05, 06, 99 | merged, and each ran on a Free Edition workspace after the change (log rows 22 to 28; the SQL share steps of 15 and step 8 and prod of 99 were not run) |
| Standalone | 00, 01, 02, 03, 07, 09, 10 | declared by the lab itself, as before (their own sandbox schemas); they do not need `base/` |

Modules 11 to 14, 16 and 17 are read-only in the pilot (see the route), so they are not part of this choice.

## The route

| Step | Modules | State |
|---|---|---|
| 1. Start now | 00 Welcome, 01 Platform, 03 Delta, 09 DABs 101, 10 DABs advanced | the chained job of the big bundle finished successfully for the owner (no per-module detail recorded); 00 also run alone |
| 2. Start now | 02 Unity Catalog | deploy and grants (`account users`) worked; the lab itself was not walked through step by step |
| 3. After the base is deployed | 04 Ingestion, 08 Transformations, 15 Sharing | they use the base schemas by name; each was run alone on Free Edition (log rows 22 to 25; the SQL share steps of 15 were not run) |
| 4. Pipelines | 05 Pipelines, 06 Medallion, 07 Orchestration | 05 and 06 use the base (log rows 26, 27: runs finished, then cleanup). 07: standalone, ran end to end (log row 38). Free Edition allows one active pipeline per type: do 05, 06 or 99 one at a time and destroy it before the next |
| 5. Read only | 11, 12, 13 (CI/CD, audit, security and cost) | need account-level features (service principals, system tables); Free Edition has no account console |
| 6. Read only | 14 Genie, 16 Governance, 17 Agent factory | 14 ran up to step 6 (row 40), 16 up to step 5 and parts of 6 to 10 (rows 36, 42: the ABAC policy needs an account group), 17 dev bundle and offline part (row 43); the UI steps were not run; `genie_agents` needs CLI 1.29.0 or newer; Genie is free for users until 31 January 2027, price afterwards not stated; 17 has an offline part (steps 1 to 4) |
| 7. Later | 99 Capstone | uses the base (log row 28); needs the pipeline slot, so destroy 05 or 06 first |

## How to work

- Do one module at a time: read its slides and theory page, then its `lab/README.md`. The README of a module that uses the base says so and has its own cleanup step.
- Deploy only to `-t dev`. Never use `prod` on a shared workspace.
- When you finish a module, run `databricks bundle destroy -t dev --profile <your-profile>` from its `lab/` folder (add the same `--var` flags if you used any). For a module that uses the base, destroy removes the job and the volume or wheel but **leaves the tables it wrote** in the base schemas (tested, log rows 20 and 23 to 25). For the pipeline modules (05, 06, 99) destroy removes the pipeline, the jobs and the volume but leaves the pipeline tables and views too (log rows 26 to 28). Drop them as the module README lists them (`DROP TABLE` in the SQL editor; the tests used `databricks tables delete`).
- Clean up in this order: modules first, `base/` last. Destroying `base/` deletes the five layer schemas **and every table inside them**.
- Standalone modules: destroy deletes the schemas and volumes they declare, and **the data inside may be lost**. Schemas created only by a job script (for example `dev_sandbox_*`) stay: drop them yourself.
- If a redeploy after a destroy skips files (the job cannot read a file of `src/`), delete the folder `.databricks/bundle/dev/sync-snapshots` in that lab and deploy again. Seen once (log row 22), cause not proven beyond the stale local state.

## What to send back

For each command that fails or surprises you: the command (without host, token or e-mail), the **exact** error text, your CLI version (`databricks -v`), and what you expected. Success is useful too: "ran, finished in about N seconds" counts. The owner collects it in `docs/LAB_TEST_LOG.md`; only the owner marks a module as tested.
