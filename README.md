# Databricks Academy

From Zero to Hero for Data and AI Engineers, with development through **Declarative Automation Bundles (DABs)**.
Modular: each module is a puzzle piece with slides, a theory recap and a hands-on lab. English default, Italian available.

- Course map: [docs/CURRICULUM.md](docs/CURRICULUM.md)
- How content is verified: [docs/VERIFICATION.md](docs/VERIFICATION.md)
- Build locally: `pip install -r requirements.txt && python site/build.py` then open `_site/en/index.html`
- Everything is synthetic data. Always pass `--profile <your-profile>` to CLI commands.

Author: ViciusLio. Facts are checked against the official Databricks documentation; every slide links its source.

## Modules

<!-- modules:start -->
| Module | What you can do after it | Skills | Badge |
|---|---|---|---|
| **Prologue: the dark wood** | | | |
| [00-welcome](modules/00-welcome/) · Welcome & setup: workspace, CLI, profiles | Sign up for Free Edition and name its documented limits Install the Databricks CLI and check its version | cli, authentication, profiles, bundles | Day-One Deployer |
| [01-platform](modules/01-platform/) · Platform & Lakehouse: where your code runs | Explain control plane vs compute plane in your own words Choose between serverless, classic compute and a SQL warehouse, and name the main serverless limits | platform, serverless, compute, sql, notebooks | Platform Navigator |
| [02-unity-catalog](modules/02-unity-catalog/) · Unity Catalog and governance | Explain the metastore, catalog, schema, table and volume model Grant least-privilege access with GRANT and read ownership | unity-catalog, governance, grants, column-masks, lineage, bundles | Governance Guardian |
| **Book I, Inferno (nigredo): the raw** | | | |
| [03-delta](modules/03-delta/) · Delta Lake: the table lifecycle | Create a managed Delta table with liquid clustering Upsert with MERGE and evolve the schema | delta-lake, liquid-clustering, merge, time-travel, optimize, vacuum | Table Time Traveler |
| [04-ingestion](modules/04-ingestion/) · Ingestion and connectors | Choose between Auto Loader, COPY INTO, streaming tables, Lakeflow Connect and federation Ingest files from a volume into a bronze table with Auto Loader | ingestion, auto-loader, schema-evolution, unity-catalog-volumes | Ingestion Wrangler |
| **Book II, Purgatorio (albedo): the cleansing** | | | |
| [05-pipelines](modules/05-pipelines/) · Lakeflow Pipelines: declare your data flow | Build a pipeline with streaming tables and materialized views Protect data quality with warn, drop and fail expectations | pipelines, expectations, cdc, bundles | Pipeline Seraph |
| [07-orchestration](modules/07-orchestration/) · Lakeflow Jobs: orchestrate your pipeline | Build a multi-task job with dependencies, if/else and for each Choose between retry and repair for a failed run | lakeflow-jobs, orchestration, bundles, retries | Orchestra Conductor |
| [08-transformations](modules/08-transformations/) · Transformations & testing | Structure transformation code as a small tested Python package Write and run unit tests with pytest, locally or through Databricks Connect | pyspark, sql, testing, pytest, dbt, bundles, performance | Transformation Tester |
| **Book III, Paradiso (citrinitas): the gold** | | | |
| [06-medallion](modules/06-medallion/) · Medallion in practice: bronze, silver, gold | Design bronze, silver and gold layers and say who reads each one Apply a change feed with AUTO CDC as SCD Type 1 and Type 2 | medallion, auto-cdc, scd, expectations, data-modeling | Medallion Maker |
| [14-genie-aibi](modules/14-genie-aibi/) · Genie & AI/BI: gold tables people can talk to | Name the Genie family today (Genie One, Genie Agents, Genie Code) and what changed from Genie spaces Prepare gold tables for Genie with table and column comments, clear names and a metric view | genie, ai-bi, dashboards, metric-views, bundles | Genie Whisperer |
| **Book IV, The Return (rubedo): descend and share** | | | |
| [09-dabs-101](modules/09-dabs-101/) · DABs 101: your first bundle | Read a databricks.yml and name its main parts (bundle, include, variables, resources, targets) Deploy, run and destroy a job on a dev and a prod target with the Databricks CLI | bundles, cli, variables, deployment-modes | Bundle Builder |
| [10-dabs-advanced](modules/10-dabs-advanced/) · DABs advanced: one bundle, many resources | Declare a schema, a volume and a job in separate included files and link them with resource references Use complex variables, lookups, substitutions, presets and target overrides, and say which value wins | bundles, resources, variables, templates, python, direct-engine | Bundle Architect |
| [11-cicd](modules/11-cicd/) · CI/CD with GitHub Actions: ship bundles while you sleep | Build a GitHub Actions workflow that tests, validates and plans a bundle on every pull request Deploy a bundle to dev and prod from main, with the CLI version pinned | ci-cd, github-actions, service-principals, oidc, testing | Pipeline Pilot |
| [12-audit-observability](modules/12-audit-observability/) · Audit & observability: who did what, and what did it cost? | Query system tables for audit events, billing usage, lineage and job runs Explain how a system schema is enabled, who can read it and what it does not cover | system-tables, audit, lineage, billing, expectations, data-quality, monitoring, alerts | Audit Detective |
| [13-security-cost](modules/13-security-cost/) · Security and cost: who may do what, and who pays | Explain what a compute policy controls and define one as a bundle resource Choose between serverless and classic compute for a job, using the criteria in the docs | cost, compute-policies, system-tables, secrets, service-principals, run-as | Budget Guardian Angel |
| [15-sharing](modules/15-sharing/) · Sharing: the data and the knowledge go back down | Explain what a share, a recipient and a provider are, and the difference between Databricks-to-Databricks and open sharing Create a share, add a table, create a recipient and grant SELECT, in SQL | sharing, opensharing, unity-catalog, tags, templates, bundles | Bridge Builder |
| [16-governance-quality](modules/16-governance-quality/) · Governance and data quality: the map of trust | Tell free-form tags from governed tags and say who may create and assign each Write one ABAC policy that masks every column carrying a governed tag | unity-catalog, governed-tags, abac, data-quality, lineage, certification | Trust Cartographer |
| [17-agent-factory](modules/17-agent-factory/) · The Agentic Factory: agents build, humans approve | State what Databricks documents today for agents (Agent Bricks, MCP, evaluation, Unity Gateway) and the exact label of each: Beta, Public Preview or none shown Say which agent-related things are bundle resources and which are not, and show the documented way for the rest | agents, agent-bricks, mlflow-evaluation, mcp, bundles, ci-cd, governance | Factory Foreman |
| [99-capstone](modules/99-capstone/) · The Great Work: your end-to-end data product | Assemble an end-to-end data product as one bundle with a dev and a prod target Combine ingestion, a pipeline with expectations, a job and a metric view by reusing the patterns of the earlier modules | capstone, bundles, pipelines, jobs, ci-cd, observability, teaching | Magnum Opus |
<!-- modules:end -->

## Deploy the whole Academy (Free Edition)

One bundle for all the labs, built from `modules/*/lab` by a script, plus a guide for a first deploy. **None of it has been run against a workspace yet**;
whether the CLI and bundles work on Free Edition is not stated in the docs, and the guide starts with a smoke test to find out.

- Guide: [docs/DEPLOY_ACADEMY.md](docs/DEPLOY_ACADEMY.md) (Italiano: [docs/DEPLOY_ACADEMY.it.md](docs/DEPLOY_ACADEMY.it.md))
- What fits Free Edition, module by module: [docs/FREE_EDITION.md](docs/FREE_EDITION.md)
- Modular path: fill `academy.config.example.yml` (copy it to `academy.config.yml`), run `python scripts/academy_config.py --apply`, deploy [`base/`](base/README.md) once (it declares the shared layer schemas), then one module at a time. Steps: the section "The modular path" in the deploy guide above (modules 04, 05, 06, 08, 15 and 99)
- Pilot path for a first group (what to do now, what to wait for): [docs/PILOT.md](docs/PILOT.md) (Italiano: [docs/PILOT.it.md](docs/PILOT.it.md))
- Where to record real runs (and who may set `lab_tested`): [docs/LAB_TEST_LOG.md](docs/LAB_TEST_LOG.md)
- How the bundle is built: [academy-bundle/README.md](academy-bundle/README.md)

## Licence
Code: MIT (`LICENSE`). Texts: CC BY-NC-SA 4.0 (`LICENSE-CONTENT.md`). Independent project, not affiliated with Databricks.
