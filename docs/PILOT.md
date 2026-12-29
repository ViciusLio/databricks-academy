# Pilot path (first group of learners)

Status: **a cautious first route, not a promise.** It is built only from what was actually run on 2026-12-29 (see `docs/LAB_TEST_LOG.md`) and from what is still untested. Anything marked "not run yet" may fail. Please report what you see.

## Before you start (everyone, on their own account)

1. Make your own **Databricks Free Edition** workspace (not a company workspace: a company workspace refused job creation in our first try, 403). Free Edition is for non-commercial use: check the terms if your group is a work group ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Install the Databricks CLI, Python 3.10+ and `uv`, and make sure **`uv` is on the PATH** of the terminal where you deploy (a deploy failed at `uv build --wheel` when it was not).
3. Create your own CLI profile (module 00) and use your own profile name instead of `<your-profile>`.
4. The writable catalog on Free Edition was **`workspace`** (`main` did not exist). Check yours with `databricks catalogs list --profile <your-profile>` and pass it with `--var="catalog=<your-catalog>"`.
5. The CLI may not print `Deployment complete!`. A deploy that ends without an error is fine.

## The route

| Step | Modules | State |
|---|---|---|
| 1. Start now | 00 Welcome, 01 Platform, 03 Delta, 09 DABs 101, 10 DABs advanced | the chained job of the big bundle finished successfully for the owner (no per-module detail recorded); 00 also run alone |
| 2. Start now | 02 Unity Catalog | deploy and grants (`account users`) worked; the lab itself was not walked through step by step |
| 3. Wait a few days | 04 Ingestion, 08 Transformations, 15 Sharing | they ran in the chain **before** the naming phase 2 changed their schemas: not run since |
| 4. Start after the fix is merged | 05 Pipelines, 06 Medallion, 07 Orchestration | 05 and 06 ran on 2026-12-29 after the naming fix (pipeline COMPLETED; 06 job twice); 07 not run; 05 and 07 are left out of the chain on purpose |
| 5. Read only | 11, 12, 13 (CI/CD, audit, security and cost) | need account-level features (service principals, system tables); Free Edition has no account console |
| 6. Read only | 14 Genie, 16 Governance, 17 Agent factory | never run; `genie_agents` needs CLI 1.29.0 or newer; Genie is free for users until 31 January 2027, price afterwards not stated; 17 has an offline part (steps 1 to 4) |
| 7. Later | 99 Capstone | needs the pipeline slot and the phase 2 names |

## How to work

- Do one module at a time: read its slides and theory page, then its `lab/README.md`.
- Deploy only to `-t dev`. Never use `prod` on a shared workspace.
- When you finish a module, run `databricks bundle destroy -t dev --profile <your-profile>` (add the same `--var` you deployed with). It deletes the jobs, pipelines, declared schemas and volumes, and **the data inside may be lost**.

## What to send back

For each command that fails or surprises you: the command (without host, token or e-mail), the **exact** error text, your CLI version (`databricks -v`), and what you expected. Success is useful too: "ran, finished in about N seconds" counts. The owner collects it in `docs/LAB_TEST_LOG.md`; only the owner marks a module as tested.
