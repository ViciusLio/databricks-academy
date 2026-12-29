# Free Edition compatibility matrix

**Mostly a reading of the docs.** The columns below come from the live docs (limits page re-opened on 2026-12-28, page stamped "Last updated on Dec 23, 2026"),
not from tests. Real runs on a personal Free Edition workspace (2026-12-29) are in `docs/LAB_TEST_LOG.md`: modules 01, 03, 04, 05, 06, 08, 09, 10, 15 and 99 ran there; 00, 02 and 07 were only validated offline; 11 to 14, 16 and 17 were not run. No module is marked as tested (`lab_tested` is the owner's switch). Re-open the pages before you rely on any row: Free Edition changes often.

Sources used in this file:
- Limits: [Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations) (sections
  [compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations),
  [unsupported features](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#unsupported-features),
  [administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations),
  [additional](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#additional-limitations)).
- What Free Edition is: [Sign up for Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition).

Anything written as **Inference:** is our reading, not a sentence of the docs. Italian summary at the end.

## What the docs say (the facts we use)

| Fact (paraphrased, short quotes) | Where |
|---|---|
| Only serverless compute; "Custom compute configurations are not supported"; outbound internet limited to trusted domains | [compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations) |
| One SQL warehouse, 2X-Small | same table |
| Jobs: "Max of 5 concurrent job tasks per account" | same table |
| Lakeflow pipelines: "One active pipeline per pipeline type" | same table |
| Model serving endpoints limited (no GPU, no provisioned throughput); one AI Search endpoint; up to 3 Apps (stop after 24 hours); one Lakebase project | same table |
| Over quota: compute is shut down for the rest of the day (extreme cases: the month); data and settings are not deleted | top of the page |
| Not supported: R and Scala, custom workspace storage locations, online tables, CDC database connectors of Lakeflow Connect, clean rooms, Knowledge Assistant, legacy features | [unsupported features](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#unsupported-features) |
| One workspace and one metastore; no account console or account-level APIs; sign-in by email OTP, Google or Microsoft; no SSO or SCIM | [administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations) |
| Non-commercial use only; accounts may be deleted after prolonged inactivity; cannot become Marketplace providers | [additional](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#additional-limitations) |

**What the docs do not say** (checked in the two pages above and the CLI and bundle pages): nothing about the Databricks CLI, bundles (Declarative Automation Bundles), service principals,
system tables, Delta Sharing, cluster policies or SQL grants on Free Edition. Every row below therefore carries the same unknown: *does the CLI/bundle path work at all?* The guide's smoke test answers it.

## Status words

- `likely`: no documented limit or exclusion contradicts what the lab needs. It is **not** a promise.
- `blocked-by-docs`: the docs name a limit or exclusion that the lab (or the named part of it) runs into.
- `unknown`: the docs are silent on something the lab depends on.

The status is about the lab as built by `academy-bundle/`, **assuming the CLI and bundles work**. If the smoke test fails, every row falls back to "run the lab by hand in the UI or paste the code".

## Matrix

| Module | The lab needs | Limit or exclusion that could matter | Status | Notes |
|---|---|---|---|---|
| 00 welcome | One serverless Python job, no tables | Serverless only: fits ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)). Sign-in: email OTP, Google or Microsoft ([administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)) | `likely` | The smoke test of the guide. CLI and bundle support itself is not documented for Free Edition |
| 01 platform | Serverless notebook job reading `samples.nyctaxi.trips`, writing one summary table | Serverless notebook compute is "Limited" in size and usage ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `likely` | Inference: the `samples` catalog is assumed to exist in your workspace; the pages we read do not list it. Check in Catalog Explorer |
| 02 unity-catalog | Schema, managed volume, grants to a group; SQL mask (SQL warehouse); optional `pii_readers` group | No account console or account-level APIs ([administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)); one 2X-Small warehouse | `unknown` | The bundle part (schema, volume) likely works. Inference: groups are account-level objects, so the `account users` default and a `pii_readers` group may not be usable. Test with `--var="m02_reader_group=<group>"` |
| 03 delta | Serverless job: create, merge, evolve a managed Delta table | Serverless only ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `likely` | OPTIMIZE and VACUUM are run on serverless; the pages do not mention them either way |
| 04 ingestion | Serverless job: write JSON files to a volume, Auto Loader (`cloudFiles`) into bronze | Unsupported ([unsupported features](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#unsupported-features)): CDC database connectors of Lakeflow Connect (not used here). Outbound internet limited (not used here: files are synthetic and local to the volume) | `likely` | Auto Loader and volumes are not mentioned on the limits page |
| 05 pipelines | One serverless Lakeflow pipeline (Python + SQL) and a landing job | "One active pipeline per pipeline type" ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `likely` | Takes the single pipeline slot (the build gives it to 05 by default). Inference: all four lab pipelines are the same type (ETL pipelines), so they compete for one slot. What "active" means is not defined on the page |
| 06 medallion | One serverless pipeline (SQL, expectations, AUTO CDC) + job landing files | Same pipeline limit | `likely` | Takes the pipeline slot if built with `--pipeline 06` (then 05 is skipped) |
| 07 orchestration | One job with condition, for-each (concurrency 2), retries, paused schedule, email on failure | "Max of 5 concurrent job tasks per account" ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)): the build's lint estimates at most 4 at once (a for-each of concurrency 2 counts as 1 + 2, next to the condition task) | `likely` | Inference: the cap counts running tasks, so one run of this job stays below it; two runs at once could reach it. Keep one run at a time. Email goes to a placeholder address |
| 08 transformations | Serverless Python wheel job built locally with `uv`; two tasks in sequence | Serverless only; outbound internet limited ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `likely` | Needs `uv` on your machine. The wheel is uploaded by the bundle, so the job needs no internet (inference). Databricks Connect tests of the lab are not part of the bundle |
| 09 dabs-101 | One serverless job generating a table | Serverless only ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `likely` | Prod target needs `run_as` and permissions: the build uses your own user and `CAN_VIEW` for the `users` group. Inference: that `users` group exists on Free Edition is not documented; if prod deploy fails on permissions, change it |
| 10 dabs-advanced | Schema + volume + two-task job, a complex variable | Serverless only ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `likely` | Dev presets and the prod timeout override of the lab: the timeout is carried over, the presets are not |
| 11 cicd | One job; GitHub Actions workflows (not part of the bundle); prod `run_as` a service principal with OIDC federation | No account console or account-level APIs; no SSO/SCIM ([administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)) | `unknown` | The report job itself is `likely`. Inference: the OIDC federation policy lives at account level, so the CI part is probably not possible; our own FACTS file says the same, unverified. The big bundle runs the job as your own user |
| 12 audit-observability | Part A: queries on `system.access.audit`, `system.billing.usage`, lineage tables. Part B: one serverless pipeline with expectations | "One active pipeline per pipeline type" ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)); no account console ([administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)) | `unknown` | Part A: the pages do not mention system tables and enabling a system schema is an account-admin or metastore-admin task per the lab README. Part B: `likely`, needs the pipeline slot (`--pipeline 12`) |
| 13 security-cost | A cluster policy (classic compute, tags, limits), a tagged serverless job, billing queries | "Custom compute configurations are not supported" ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)); no account console ([administrative](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)) | `blocked-by-docs` (policy part) | Inference: a cluster policy only constrains custom (classic) compute, so it has nothing to govern here. The build leaves it out unless `--with-cluster-policy`. The tagged job is `likely`; the billing queries are `unknown` (system tables) |
| 14 genie-aibi | Gold-table job, a metric view (`WITH METRICS`), a dashboard and a Genie space (added with `bundle generate`); a SQL warehouse | One 2X-Small warehouse; sign-up page lists dashboards with Genie as included ([sign-up page](https://docs.databricks.com/aws/en/getting-started/free-edition)) | `unknown` | Job part `likely`. The lab says metric views need a runtime the docs do not tie to `environment_version: "2"` (unverified). Genie resources need a newer CLI and the `direct` engine, per the lab README |
| 15 sharing | A gold-table job; `CREATE SHARE` and recipient SQL run by hand | Page is silent on Delta Sharing; cannot become Marketplace provider; clean rooms unsupported (not used) | `unknown` | Job part `likely`. The docs do not say whether `CREATE SHARE` works; observed 2026-12-29: `CREATE SHARE`, `ADD TABLE`, `CREATE RECIPIENT` and `GRANT` worked (log row 35). The recipient side needs a second metastore and was not run |
| 99 capstone | Schema, volume, serverless pipeline (SQL, expectations, AUTO CDC), three-task job, metric view, paused schedule; step 8 queries system tables | "One active pipeline per pipeline type" ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)); metric view runtime unverified | `likely` | Bundle part. Needs the pipeline slot (`--tier capstone` picks pipeline 99; `--pipeline 99` is optional). Observed 2026-12-29: the bundle, pipeline and job ran (log row 28). Step 8 (system tables) is `unknown` as in module 12 |
| 16 governance-quality | On `main`: `modules/16-governance-quality/lab/resources/gov.yml` (a schema as bundle resource) | not reviewed | `unknown` | Not mapped in the big bundle yet; status stays `unknown` until it is tried |
| 17 agent-factory | On `main`: `modules/17-agent-factory/lab/resources/agent_eval.yml` (a schema as bundle resource). The lab does not create Apps, Lakebase or serving endpoints | Apps (up to 3, stop after 24 h), serving endpoints and Lakebase are limited ([compute](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#compute-limitations)) | `unknown` | Not mapped in the big bundle yet; status stays `unknown` until it is tried |

## What does not fit, and why (nothing is dropped silently)

| Left out of the generated bundle | Reason | Where it is recorded |
|---|---|---|
| Cluster policy of module 13 (by default) | Docs: "Custom compute configurations are not supported" (inference: a policy governs those). Build it on purpose with `--with-cluster-policy` to see what the workspace says | `BUILD_REPORT.md` of the build |
| Pipelines of 05, 06, 12, 99 beyond the one you choose | Docs: "One active pipeline per pipeline type" (inference: the four are the same type). The jobs of a skipped pipeline module are skipped with it | `BUILD_REPORT.md`, section "Skipped modules" |
| GitHub Actions of 11 and 99 (`lab/ci/`) | Not bundle resources; the OIDC step needs account-level setup (inference) | module READMEs |
| Dashboard and Genie space of 14 | Created by the learner with `bundle generate` in the lab; not part of the lab's committed files | `modules/14-genie-aibi/lab/README.md` |
| Shares and recipients of 15 | The lab's own README: they are not bundle resources; run the SQL files by hand | `modules/15-sharing/lab/README.md` |
| Per-lab `run_as`, `permissions`, dev `presets` | One shared setting per target in the big bundle | `BUILD_REPORT.md` |
| Job `academy_chain` skips 05 and 07 | 05 needs a manual pipeline run; 07 fans out (for-each) | `BUILD_REPORT.md` |
| Apps, Lakebase, model serving, AI Search | no lab among 00 to 15 and 99 uses them | n/a (modules 16 and 17: the labs on `main` do not create them either; still to be tried) |

## Riskiest unknowns for a first deploy

1. The CLI and bundle commands may not be usable on Free Edition (docs silent). The smoke test (module 00 job) tells you in minutes.
2. Catalog and groups: the single labs default to `catalog=main` and the groups `account users` and `users`, assumptions not documented for Free Edition. In our first test (2026-12-29, reported by the owner, not seen by the generator's author) the catalog `main` did not exist and `workspace` was writable; the module 02 grants to `account users` succeeded. The big bundle now defaults to `workspace`.
3. "Active pipeline" and "5 concurrent tasks" are not defined in detail. Run one thing at a time and write down what happens when a limit is hit.

## Riassunto in italiano

Questa tabella legge la documentazione ufficiale (pagina dei limiti riaperta il 2026-12-28). **Non è stato eseguito nulla su un workspace** e nessun modulo è segnato come testato.
Le docs dicono: solo compute serverless ("Custom compute configurations are not supported"), un solo SQL warehouse 2X-Small, massimo 5 task di job in parallelo per account,
una sola pipeline Lakeflow attiva per tipo, niente console account né API a livello account, uso non commerciale. Le docs non dicono nulla su CLI, bundle, service principal,
system tables o Delta Sharing su Free Edition: per questo molte righe sono `unknown`.
Stato: `likely` = nessun limite documentato contraddice il lab (non è una promessa); `blocked-by-docs` = le docs nominano un limite che il lab incontra; `unknown` = le docs tacciono.
In breve: 00, 01, 03 a 10 e 99 (parte bundle) sono `likely`; 02, 11, 12, 14, 15 sono `unknown`; la policy del modulo 13 è `blocked-by-docs` (lettura nostra: una policy governa compute personalizzato).
Ciò che è scritto come **Inference** è una nostra lettura, non una frase delle docs. Guida: [DEPLOY_ACADEMY.it.md](DEPLOY_ACADEMY.it.md).
