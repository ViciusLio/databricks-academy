# Theory recap: the Great Work (capstone)

The capstone does not teach new features. It asks you to combine what modules 00 to 15 taught, in ONE bundle, and to prove you can explain it.
Every claim below links to the official page it comes from. Checked 2026-12-22. Draft: not yet reviewed by a second person.
Nothing in the lab has been executed on a workspace by the author.

## Architecture recap

<div class="flow" markdown="1">
<span class="step">files in a volume</span><span class="arrow">→</span><span class="step">pipeline: bronze, silver, gold</span><span class="arrow">→</span><span class="step gold">job</span><span class="arrow">→</span><span class="step">metric view, dashboard, Genie</span>
</div>

| Layer of the product | What the bundle defines | Module to revisit |
|---|---|---|
| Storage and governance | `schemas` and `volumes` resources, privileges | 02, 10 |
| Ingestion | files land in a volume; the pipeline reads them (Auto Loader and `read_files` patterns) | 04 |
| Transformation | a pipeline with bronze, silver (expectations, AUTO CDC) and gold (materialized views) | 05, 06, 08 |
| Orchestration | a job with dependent tasks, parameters, a paused schedule | 07 |
| Serving | a metric view; dashboards and Genie resources generated from the UI | 14 |
| Deployment | `databricks.yml` with `dev` and `prod` targets, variables, modes | 09, 10 |
| Delivery | CI workflow templates (validate on pull request, deploy from main) | 11 |
| Operations | audit, failed-run and cost queries; policies, budgets, `run_as` | 12, 13 |
| Knowledge | a README for the product and a colleague who can run it | 15 |

- A bundle is "an end-to-end definition of a project" deployed by the CLI. [Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/)
- The medallion pattern (bronze raw, silver validated, gold enriched) is a recommended practice, not a requirement. [Medallion](https://docs.databricks.com/aws/en/lakehouse/medallion)
- The resources page lists job, pipeline, schema, volume, dashboard, `genie_spaces` and `genie_agents` among the resource types, and shows `dashboards:` and `alerts:` as YAML keys. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- A job can refresh a pipeline with a `pipeline_task` that points to the pipeline id (the pattern used by the lab, taken from module 06). [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- A dashboard or a Genie Agent built in the UI can be turned into bundle files with `databricks bundle generate dashboard` and `databricks bundle generate genie-space`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Best practices recap

- Pass the target every time (`-t dev`); run `validate` then `plan` before `deploy`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Keep one set of resources and move differences into target `variables`; `--var` beats environment variables, the override file, target variables and defaults. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- Development mode prefixes names, pauses schedules and triggers and sets pipelines to development; production mode checks the Git branch, wants pipelines with `development: false`, and recommends a service principal as `run_as`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- Put quality rules in the pipeline as expectations (warn, drop or fail) and keep rejected rows somewhere you can read them (module 06 quarantine pattern). [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- Define a measure once in a metric view and query it with `MEASURE()`; `SELECT *` is not supported on metric views. [Query a metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query)
- CI/CD: version everything, test, validate, deploy; the docs recommend workload identity federation instead of stored secrets. [CI/CD flows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- Watch the product with system tables: audit events, billing usage and job runs. Billing corrections arrive as extra rows, so aggregate with `SUM`. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs), [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing), [Jobs](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- No host, token or profile inside YAML in a public repo: pass `--profile <your-profile>`. (Academy rule, see `docs/VERIFICATION.md`.)

## Common pitfalls

- **Name or target change = new deployment**, because `root_path` is the bundle's identity. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **A paused schedule in dev is not a bug**: development mode pauses schedules and triggers. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **`destroy` and data.** The docs say destroy permanently deletes deployed jobs, pipelines and artifacts; they do not say what happens to the tables, so clean schemas yourself. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Workflow files under `lab/ci/` do nothing** until you copy them into your own repository's workflows folder. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **System tables are not for everybody**: access has to be granted (module 12). [System tables](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Free Edition.** The page describes a serverless-only, quota-limited environment and names dashboards, Genie and Lakeflow, but not the CLI or bundles. Whether the whole lab runs there is UNVERIFIED: test it. [Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition)
- **Course lists, exam fees and exam content change**: this module points to the official pages and does not copy numbers. [Certification](https://www.databricks.com/learn/certification)

## Skills matrix (self-assessment)

Tick what you can do WITHOUT looking. Each line is an outcome from that module's `module.yml`. Every unticked line tells you which module to reopen.

| Module | Outcome (from module.yml) | Can do? |
|---|---|---|
| 00-welcome | Sign up for Free Edition and name its documented limits | [ ] |
| 00-welcome | Install the Databricks CLI and check its version | [ ] |
| 00-welcome | Log in with OAuth and a named profile | [ ] |
| 00-welcome | Validate, deploy, run and destroy a hello job from a bundle | [ ] |
| 01-platform | Explain control plane vs compute plane in your own words | [ ] |
| 01-platform | Choose between serverless, classic compute and a SQL warehouse, and name the main serverless limits | [ ] |
| 01-platform | Describe where notebooks, system data and Unity Catalog tables live | [ ] |
| 01-platform | Explore a sample dataset with SQL | [ ] |
| 01-platform | Run an exploration notebook as a serverless job defined in a bundle | [ ] |
| 02-unity-catalog | Explain the metastore, catalog, schema, table and volume model | [ ] |
| 02-unity-catalog | Grant least-privilege access with GRANT and read ownership | [ ] |
| 02-unity-catalog | Define a schema, a volume and grants as bundle resources | [ ] |
| 02-unity-catalog | Protect a column with a mask and find its lineage | [ ] |
| 03-delta | Create a managed Delta table with liquid clustering | [ ] |
| 03-delta | Upsert with MERGE and evolve the schema | [ ] |
| 03-delta | Travel back in time and RESTORE a table | [ ] |
| 03-delta | Maintain a table with OPTIMIZE, VACUUM and predictive optimization | [ ] |
| 04-ingestion | Choose between Auto Loader, COPY INTO, streaming tables, Lakeflow Connect and federation | [ ] |
| 04-ingestion | Ingest files from a volume into a bronze table with Auto Loader | [ ] |
| 04-ingestion | Choose a schema evolution mode and explain what each one does | [ ] |
| 04-ingestion | Find and read data that did not fit the schema in _rescued_data | [ ] |
| 05-pipelines | Build a pipeline with streaming tables and materialized views | [ ] |
| 05-pipelines | Protect data quality with warn, drop and fail expectations | [ ] |
| 05-pipelines | Apply a change feed with AUTO CDC (SCD type 1) | [ ] |
| 05-pipelines | Deploy a pipeline as a bundle resource to dev and prod | [ ] |
| 06-medallion | Design bronze, silver and gold layers and say who reads each one | [ ] |
| 06-medallion | Apply a change feed with AUTO CDC as SCD Type 1 and Type 2 | [ ] |
| 06-medallion | Quarantine bad rows with expectations instead of losing them | [ ] |
| 06-medallion | Model a small gold star with materialized views | [ ] |
| 06-medallion | Spot the common medallion anti-patterns | [ ] |
| 07-orchestration | Build a multi-task job with dependencies, if/else and for each | [ ] |
| 07-orchestration | Choose between retry and repair for a failed run | [ ] |
| 07-orchestration | Pass parameters and set up schedule and failure notifications | [ ] |
| 07-orchestration | Define the whole job as a bundle resource for dev and prod | [ ] |
| 08-transformations | Structure transformation code as a small tested Python package | [ ] |
| 08-transformations | Write and run unit tests with pytest, locally or through Databricks Connect | [ ] |
| 08-transformations | Add an integration check task and deploy the package as a wheel with a bundle | [ ] |
| 08-transformations | Explain when dbt on Databricks fits and how a dbt task is deployed | [ ] |
| 08-transformations | Diagnose a slow query with the Spark UI before changing configuration | [ ] |
| 09-dabs-101 | Read a databricks.yml and name its main parts (bundle, include, variables, resources, targets) | [ ] |
| 09-dabs-101 | Deploy, run and destroy a job on a dev and a prod target with the Databricks CLI | [ ] |
| 09-dabs-101 | Explain what development and production mode change | [ ] |
| 09-dabs-101 | Parameterise a bundle with variables and explain which value wins | [ ] |
| 10-dabs-advanced | Declare a schema, a volume and a job in separate included files and link them with resource references | [ ] |
| 10-dabs-advanced | Use complex variables, lookups, substitutions, presets and target overrides, and say which value wins | [ ] |
| 10-dabs-advanced | Adopt an existing job with bundle generate and bundle deployment bind | [ ] |
| 10-dabs-advanced | Explain custom templates, Python bundles and the direct deployment engine, with their documented requirements | [ ] |
| 11-cicd | Build a GitHub Actions workflow that tests, validates and plans a bundle on every pull request | [ ] |
| 11-cicd | Deploy a bundle to dev and prod from main, with the CLI version pinned | [ ] |
| 11-cicd | Set up a service principal with OIDC federation and write the subject that matches your repository | [ ] |
| 11-cicd | Use GitHub environments to keep secrets and approvals apart per target | [ ] |
| 12-audit-observability | Query system tables for audit events, billing usage, lineage and job runs | [ ] |
| 12-audit-observability | Explain how a system schema is enabled, who can read it and what it does not cover | [ ] |
| 12-audit-observability | Add warn, drop and fail expectations to a pipeline and read their metrics from the event log | [ ] |
| 12-audit-observability | Name the current data quality monitoring features (anomaly detection, data profiling) | [ ] |
| 12-audit-observability | Set up job notifications and know when a SQL alert fits better | [ ] |
| 13-security-cost | Explain what a compute policy controls and define one as a bundle resource | [ ] |
| 13-security-cost | Choose between serverless and classic compute for a job, using the criteria in the docs | [ ] |
| 13-security-cost | Answer 'what did this cost and who ran it' with system.billing.usage, handling correction rows | [ ] |
| 13-security-cost | Store a secret in a secret scope and explain why redaction is not a security boundary | [ ] |
| 13-security-cost | Set run_as and permissions in a bundle for least privilege | [ ] |
| 14-genie-aibi | Name the Genie family today (Genie One, Genie Agents, Genie Code) and what changed from Genie spaces | [ ] |
| 14-genie-aibi | Prepare gold tables for Genie with table and column comments, clear names and a metric view | [ ] |
| 14-genie-aibi | Define a measure once in a metric view and query it with MEASURE() | [ ] |
| 14-genie-aibi | Say which of dashboards, Genie spaces and Genie agents a bundle can deploy, and generate their files from existing ones | [ ] |
| 14-genie-aibi | State the documented limits and the free-usage end date without guessing | [ ] |
| 15-sharing | Explain what a share, a recipient and a provider are, and the difference between Databricks-to-Databricks and open sharing | [ ] |
| 15-sharing | Create a share, add a table, create a recipient and grant SELECT, in SQL | [ ] |
| 15-sharing | Document a data product with comments, tags and the certified status, as the docs describe them | [ ] |
| 15-sharing | Say what a bundle can and cannot deploy for sharing, and point non-engineers to Genie and dashboards | [ ] |
| 15-sharing | Publish a custom bundle template other teams start from with bundle init | [ ] |

## What next (official pointers)

- Official training page "Databricks Training and Certification": free on-demand trainings and role pathways, including a Data Engineer pathway. Course lists and lengths change, read the page. [Training](https://www.databricks.com/learn/training/home)
- Certification page: it names the exams "Databricks Certified Data Engineer Associate" and "Databricks Certified Data Engineer Professional", and says badges are free, unproctored assessments. We do not teach to an exam and do not copy fees or content: read the page. [Certification](https://www.databricks.com/learn/certification)
- The docs' getting-started page points to free training and to tutorials such as building an ETL pipeline with Lakeflow pipelines. [Get started](https://docs.databricks.com/aws/en/getting-started/)
- Release notes for bundles and the CLI show what changed since this course was written. [Bundle release notes](https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles)

## Final quiz (10 questions)

1. Which file is the single entry point of a bundle?
2. Which deployment mode pauses schedules and triggers?
3. A `--var` flag and a target `variables` value disagree. Which wins?
4. Name the three expectation actions.
5. What does `bundle destroy` delete according to the docs, and what do the docs NOT say?
6. Why do you query a metric view with `MEASURE()`?
7. Why do the CI templates live in `lab/ci/` and not in `.github/workflows/`?
8. You built a dashboard in the UI. How do you bring it into the bundle?
9. Why use `SUM(usage_quantity)` on `system.billing.usage`?
10. Do the docs confirm that the Databricks CLI and bundles work on Free Edition?

**Answers.**
1. `databricks.yml`, one per bundle, at the project root. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
2. `development`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
3. The `--var` flag. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
4. Warn, drop and fail (the SQL form is `ON VIOLATION DROP ROW` or `FAIL UPDATE`, warn is the default). [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
5. Jobs, pipelines and artifacts. They do not say what happens to tables. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
6. The docs require it for measures and do not support `SELECT *` on a metric view. [Query a metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query)
7. the docs put workflow files in `.github/workflows`, and we keep these as copy-ready templates instead of activating them in the Academy repository. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
8. `databricks bundle generate dashboard --existing-id <dashboard-id> ...`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
9. Correction rows (retractions, restatements) carry negative or restated quantities; a sum nets them out. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
10. No. The Free Edition pages do not mention them (UNVERIFIED), so test before you promise. [Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition)
