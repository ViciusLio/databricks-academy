# FACTS: verified platform facts (shared by all modules)

Compiled 2026-12-22 from two research passes over LIVE official docs (docs.databricks.com/aws/en and related). Pages were read through a summarizing fetch tool,
so wording is paraphrased: **re-open the URL before quoting a number or flag in a slide**. Items marked UNVERIFIED must not be taught as fact.

Coordinator notes:
- The local CLI on the author's machine is older (v1.14.0) than the latest documented release (v1.32.0): lab validation in CI uses setup-cli; upgrade locally before testing newer resource types.
- Review pass 2026-12-22 (see "Review log" at the end): Genie bundle keys, OIDC subject format, resource labels, metric views, Python bundles and auth env vars are now settled from the docs. Still open: Free Edition support for CLI/bundles (docs are silent; test in a real Free workspace).

---
# Part A: names, CLI, bundle configuration
# FACTS part A: names, CLI, bundle config, topic -> doc map

Checked: 2026-12-22. Source rule: live official docs only (docs.databricks.com/aws/en). Base = `https://docs.databricks.com/aws/en`.
Method: each page was fetched and read (WebFetch summarizer, so wording is paraphrased unless in quotes). `UNVERIFIED` = not confirmed on a page.
Re-check exact flags/field names with `databricks bundle schema` or the page itself before quoting them in a module.

## 1. Product names (old -> new)

- Databricks Asset Bundles -> **Declarative Automation Bundles** ("formerly known as Databricks Asset Bundles"). https://docs.databricks.com/aws/en/dev-tools/bundles/ (2026-12-22). Still abbreviated DABs by the project; the docs title pages "Declarative Automation Bundles" (jobs/pipelines tutorials).
- Delta Live Tables (DLT) -> **Lakeflow Spark Declarative Pipelines**; docs page title "Spark Declarative Pipelines on Lakeflow", body says "Lakeflow pipelines", built on Apache Spark Declarative Pipelines (SDP). https://docs.databricks.com/aws/en/ldp/ . The pages read do not carry a "formerly DLT" note, so the rename link DLT -> SDP rests on the module change below (2026-12-22).
- Python module: `from pyspark import pipelines as dp`. "The `dlt` module has been replaced by the `pyspark.pipelines` module." `dlt` still works, `pipelines` recommended. Decorators `@dp.table` (streaming table), `@dp.materialized_view`, `@dp.temporary_view`, `@dp.append_flow`. https://docs.databricks.com/aws/en/ldp/developer/python-ref
- APPLY CHANGES -> **AUTO CDC**: "The AUTO CDC APIs replace the APPLY CHANGES APIs and have the same syntax" (old ones still available). Python `create_auto_cdc_flow()`, `create_auto_cdc_from_snapshot_flow()`; SQL `AUTO CDC INTO`. SCD 1 and 2 both supported. https://docs.databricks.com/aws/en/ldp/cdc
- Datasets in a pipeline: streaming tables, materialized views, views; flows; sinks. https://docs.databricks.com/aws/en/ldp/concepts/
- Workflows -> **Lakeflow Jobs**: "Lakeflow Jobs is workflow automation for Databricks." No "formerly Workflows" note on the page. https://docs.databricks.com/aws/en/jobs/
- **Lakeflow Connect**: umbrella for ingestion. Page "Ingest with SQL and Spark APIs" has three layers: Structured Streaming, Lakeflow pipelines, managed connectors. Managed connectors named: MySQL, PostgreSQL, SQL Server (CDC), Google Drive, SharePoint (files), Salesforce, HubSpot, Jira, Workday (SaaS), Kafka, RabbitMQ (streaming). Release state varies per connector ("various release states"); per-connector status UNVERIFIED. https://docs.databricks.com/aws/en/ingestion/ and https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/
- **Auto Loader**: name unchanged, "What is Auto Loader?". https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/ . Docs call `CREATE STREAMING TABLE` the recommended alternative to `COPY INTO` for incremental cloud storage ingestion (ingestion page above).
- **Genie**: now an umbrella with three names: *Genie One* (business-user interface), *Genie Agents* (configuration for data teams), *Genie Code* (coding/data assistant). "Genie Agents were formerly known as Genie Spaces." The phrase "AI/BI Genie" does not appear on the Genie landing page. https://docs.databricks.com/aws/en/genie/ and https://docs.databricks.com/aws/en/genie/set-up . Old identifiers survive in URLs/API (`genie-spaces`, `genie-list-spaces`); bundle resource keys `genie_spaces` AND `genie_agents` both exist (see section 3 and Part B section 4; reviewed 2026-12-22).
- Dashboards page title is simply "Dashboards" (no "AI/BI" prefix seen in title). https://docs.databricks.com/aws/en/dashboards/ . Whether "AI/BI" branding is retired: UNVERIFIED.
- **Metric views**: page "Unity Catalog metric views"; "core implementation of Unity Catalog semantics". Listed as securable object type next to tables/views in the UC page. Current canonical path is `/uc-semantics/metric-views/` (`/metric-views/` also loads; `/metric-views/requirements` and `/metric-views/yaml-reference` are 404). Reviewed 2026-12-22: **no page carries an overall GA/Preview label for core metric views** (overall status stays UNVERIFIED; the original GA announcement was not found). Beta sub-features: query-time joins in SQL, relationships between metric views. Release notes: parameters Public Preview 2026-06-26, listed GA in Nov 2026 (index only); materialization GA 2026-07-24 (needs DBR 17.3+). Runtime: "Creating a metric view is supported on Databricks Runtime 16.4 and above"; the page's example needs DBR 17.3 and CAN USE on a SQL warehouse or compute on DBR 17.3+; per-feature minimums on the feature-availability page (e.g. parameters DBR 18.2). Syntax: `CREATE OR REPLACE VIEW name WITH METRICS LANGUAGE YAML AS $$ ... $$`, query with `MEASURE(...)`; YAML `version` is required (`1.1` current, `0.1` initial; display_name/format/synonyms need 1.1). https://docs.databricks.com/aws/en/uc-semantics/metric-views/ , .../create , .../feature-availability , .../yaml-reference
- Release notes Dec 2026: "Genie Ontology is now Unity Ontology"; Oct 2026 "Databricks AI Runtime SDK replaces serverless_gpu". https://docs.databricks.com/aws/en/release-notes/product/ (titles only read; detail pages not opened).
- **Databricks Free Edition** replaced Community Edition ("retired in 2025"). https://docs.databricks.com/aws/en/getting-started/free-edition
- Unity Catalog object model: securable objects; three-level namespace `catalog.schema.object` for tables, views, metric views, volumes, functions, models, services; storage credentials, external locations, connections, shares sit directly under the metastore; tables/volumes managed or external. "Services" = model services and MCP services. Full hierarchy list not on that page (UNVERIFIED as a list). https://docs.databricks.com/aws/en/data-governance/unity-catalog/
- CLI feature to know: first successful command of each new CLI version can install "Databricks AI tools for coding agents" after consent; disable with `databricks aitools auto-install disable` or `DATABRICKS_AITOOLS_AUTO_INSTALL=false`. https://docs.databricks.com/aws/en/dev-tools/cli/install

## 2. Databricks CLI

- Latest release seen: **v1.32.0 (17 Dec 2026)**; prior v1.31.0 (10 Dec), v1.30.0 (3 Dec), v1.29.0 (2 Dec). Version line is 1.x (since 1.0.0). https://github.com/databricks/cli/releases
- Docs minimum version: 0.205.0 (`databricks -v` or `databricks version`). Python bundles need >= 0.275.0. https://docs.databricks.com/aws/en/dev-tools/cli/install
- Install:
  - Homebrew: `brew tap databricks/tap`, `brew trust databricks/tap` (needed from Homebrew 6.0.0), `brew install databricks`; or `brew install databricks/tap/databricks`.
  - WinGet: `winget install Databricks.DatabricksCLI` (restart terminal).
  - Chocolatey (Experimental): `choco install databricks-cli`.
  - curl (Linux/macOS/WSL): `curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh`.
  - Manual zip from GitHub Releases (`databricks_cli_X.Y.Z_<os>_<arch>.zip`).
  - Docs recommend WSL on Windows. Source: install page above.
- CI: `databricks/setup-cli` composite action (`uses: databricks/setup-cli@main`; a pinned example uses `@v1.23.0`). Page notes GitHub Actions support is Public Preview. https://docs.databricks.com/aws/en/dev-tools/ci-cd/github
- Auth (https://docs.databricks.com/aws/en/dev-tools/cli/authentication):
  - OAuth U2M: `databricks auth login --host <workspace-url>` (add `--account-id` for account level); tokens expire after one hour.
  - OAuth M2M (service principal): profile with `host`, `client_id`, `client_secret`.
  - PAT: legacy, "Databricks recommends using OAuth instead of PATs".
  - Device code login (Beta): `--use-device-code`, CLI >= 1.29.0, admin must enable.
  - Profiles: `--profile`/`-p`; `databricks auth profiles -o text`.
  - U2M tokens stored in OS-native secure storage by default since 1.0.0; `DATABRICKS_AUTH_STORAGE=plaintext` to change.
  - Precedence: bundle settings files, then env vars, then `.databrickscfg` profiles.
  - Env vars (full list on https://docs.databricks.com/aws/en/dev-tools/auth/env-vars , confirmed 2026-12-22): `DATABRICKS_HOST`, `DATABRICKS_TOKEN`, `DATABRICKS_ACCOUNT_ID` (only effective with host `https://accounts.cloud.databricks.com`), `DATABRICKS_USERNAME`, `DATABRICKS_CLIENT_ID`, `DATABRICKS_CLIENT_SECRET`, `DATABRICKS_CONFIG_FILE`, `DATABRICKS_CONFIG_PROFILE` ("The default named profile to use, other than `DEFAULT`."), `DATABRICKS_AUTH_TYPE` (values `oauth-m2m`, `pat`, `databricks-cli`, `oidc-token`, `env-oidc`, `file-oidc`, `github-oidc`, `azure-devops-oidc`), `DATABRICKS_OIDC_TOKEN_ENV`, `DATABRICKS_OIDC_TOKEN_FILEPATH`, `DATABRICKS_CLUSTER_ID`, `DATABRICKS_SERVERLESS_COMPUTE_ID`; plus `DATABRICKS_AUTH_STORAGE` (CLI page). `.databrickscfg` fields: `host`, `account_id`, `username`, `client_id`, `client_secret`, `token`, `cluster_id`, `serverless_compute_id`, `auth_type`, `oidc_token_env`, `oidc_token_filepath`; the profile is the `[section]` name (default file `~/.databrickscfg`, `%USERPROFILE%\.databrickscfg` on Windows). `DATABRICKS_BUNDLE_TARGET` appears on the GitHub Actions page (target used when `-t` is not passed); `DATABRICKS_BUNDLE_ENGINE` is on the direct-engine page but not on the env-vars page. Order: CLI page says bundle settings files, then env vars, then profiles ("As soon as the CLI finds the required setting, it stops"); the generic unified-auth page lists SDK config, then env vars, then profile and does not mention bundle settings.
  - GitHub OIDC (workload identity federation) is recommended in CI: `permissions: id-token: write`, `DATABRICKS_AUTH_TYPE: github-oidc`, `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID`. https://docs.databricks.com/aws/en/dev-tools/ci-cd/github and https://docs.databricks.com/aws/en/dev-tools/auth/provider-github
- `databricks bundle` subcommands today (https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands):
  `deploy`, `deployment` (`bind`, `migrate`, `unbind`), `bundle-deployments` (Beta; get/list deployments, operations, resources, versions), `destroy`, `generate` (`app`, `dashboard`, `genie-space`, `job`, `pipeline`), `init`, `open`, `plan`, `run` (job, pipeline, app or script), `schema`, `summary`, `sync`, `validate`.
  Internal-only ones are listed too (not for learners).
  Global flags: `--debug`, `--log-file`, `--log-format`, `--log-level`, `-o/--output` (text|json), `-p/--profile`, `--progress-format`, `-t/--target`, `--var`.
  `--plan` and `--select` on `deploy`, `--select` on `plan` only work with the direct engine.
- Deployment engine (https://docs.databricks.com/aws/en/dev-tools/bundles/direct):
  - Direct is default for new bundles from CLI 1.3.0.
  - Terraform bundles auto-migrate to direct on deploy from CLI 1.14.
  - **Terraform engine removed in CLI 1.20.0**; failed auto-migration aborts the deploy; to stay on Terraform pin CLI 1.19.
  - Select with `bundle.engine: direct|terraform` or `DATABRICKS_BUNDLE_ENGINE`; config wins over env var.

## 3. Bundle configuration

- Top-level keys (https://docs.databricks.com/aws/en/dev-tools/bundles/settings): `bundle` (required), `include`, `scripts`, `sync`, `artifacts`, `variables`, `workspace`, `permissions`, `run_as`, `resources`, `targets` (one can be default). `presets` is NOT top-level, only inside a target. The settings page spec does NOT list `python`; the Python page documents a top-level `python:` block in `databricks.yml` (reviewed 2026-12-22).
- Modes (https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes):
  - `development`: prefixes `[dev ${workspace.current_user.short_name}]`, `dev` tag on jobs/pipelines, pipelines `development: true`, pauses schedules/triggers, concurrent runs enabled, deployment lock off.
  - `production`: checks pipelines `development: false`, Git branch match (override `--force`), validates `run_as`/`permissions` specified, no cluster override.
- Presets documented: `name_prefix`, `pipelines_development`, `trigger_pause_status`, `jobs_max_concurrent_runs`, `tags`. Page says it is not the full list; defaults not stated. Presets override mode defaults; per-resource settings override presets.
- Variables (https://docs.databricks.com/aws/en/dev-tools/bundles/variables): `${var.name}`; `type: complex`; `lookup` for alert, cluster_policy, cluster, dashboard, instance_pool, job, metastore, notification_destination, pipeline, query, service_principal, warehouse. Precedence: `--var` > `BUNDLE_VAR_<name>` env > `.databricks/bundle/<target>/variable-overrides.json` > target `variables` > top-level `default`.
- Substitutions: `${bundle.name}`, `${bundle.target}` (use instead of `${bundle.environment}`), `${workspace.host}`, `${workspace.current_user.short_name}`, `${workspace.current_user.userName}`, `${workspace.file_path}`, `${workspace.root_path}`, `${resources.jobs.<name>.id}`, `${resources.pipelines.<name>.name}`. Same page.
- Resource types today = 44 keys under `resources` (https://docs.databricks.com/aws/en/dev-tools/bundles/resources): `alert`, `app`, `catalog`*, `cluster`, `cluster_policy`, `dashboard`, `data_quality_monitor`, `database_catalog`, `database_instance`, `experiment`, `external_location`, `feature`, `feature_spec`, `genie_agents`, `genie_spaces`, `instance_pool`, `job`, `job_run`, `materialization_set`, `mcp_service`, `model`, `model_provider_service`, `model_service`, `model_serving_endpoint`, `pipeline`, `postgres_*` (branch, catalog, data_api, database, endpoint, project, role, snapshot_schedule, synced_table), `quality_monitor`, `registered_model`, `schema`, `secret`, `secret_scope`, `sql_warehouse`, `synced_database_table`, `vector_search_endpoint`, `vector_search_index`, `volume`. *`catalog` is direct-engine-only.
  - Review 2026-12-22: the AWS page's served text is truncated inside `postgres_branch` (about 400k of 424k chars); sections after it were read on the Azure mirror (learn.microsoft.com, `updated_at` 2026-12-17: may lag AWS by days). YAML keys are plural: `alerts`, `apps`, `catalogs`, `clusters`, `cluster_policies`, `dashboards`, `data_quality_monitors`, `database_catalogs`, `database_instances`, `experiments`, `external_locations`, `features`, `feature_specs`, `genie_agents`, `genie_spaces`, `instance_pools`, `jobs`, `job_runs`, `materialization_sets`, `mcp_services`, `model_provider_services`, `model_services`, `model_serving_endpoints`, `pipelines`, `postgres_branches|catalogs|data_apis|databases|endpoints|projects|roles|snapshot_schedules|synced_tables`, `quality_monitors`, `registered_models`, `schemas`, `secrets`, `secret_scopes`, `sql_warehouses`, `synced_database_tables`, `vector_search_endpoints`, `vector_search_indexes`, `volumes`. The legacy `model` has no documented YAML key (UNVERIFIED).
  - Section-level labels (page text, not the JSON schema): **Beta** = all `postgres_*` except data_api; `postgres_data_apis` and `feature_specs` and `materialization_sets` = **Private Preview**. No section-level label (treat as GA, but see field-level labels): `jobs`, `pipelines`, `schemas`, `volumes`, `registered_models`, `quality_monitors`, `dashboards`, `apps`, `alerts`, `clusters`, `experiments`, `model_serving_endpoints`, `secret_scopes`, `sql_warehouses`, `vector_search_indexes`, `genie_spaces`, `genie_agents`, `database_*`. Direct-engine-only note: `catalogs`, `cluster_policies`, `data_quality_monitors`, `external_locations`, `features`, `feature_specs`, `genie_agents`, `genie_spaces`, `instance_pools`, `job_runs`, `materialization_sets`, `mcp_services`, `model_provider_services`, `model_services`, `postgres_snapshot_schedules`, `secrets`, `vector_search_endpoints`. Field-level Beta/Preview labels exist inside GA resources (e.g. `jobs.parent_path`, `pipelines.testing`, `apps.space`, `schemas.secret_storage`): check the field before teaching it. `database_catalogs`/`database_instances`/`synced_database_tables` carry "for new work use the postgres_* resource" notes.
  - "Added in CLI" versions (examples): dashboards 0.232.0, apps 0.239.0, alerts 0.279.0, catalogs 0.287.0, genie_spaces 1.3.0, genie_agents 1.29.0, schemas/volumes see release notes (0.225.0 / 0.236.0). Release-notes page: https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles
- Python bundles (https://docs.databricks.com/aws/en/dev-tools/bundles/python/): PyPI package `databricks-bundles` (pin same version as CLI, e.g. 0.275.0), CLI >= 0.275.0, `python:` section with `venv_path` and `resources: ['resources:load_resources']`, optional `mutators`. Status (reviewed 2026-12-22): **GA** since 2025-10-27 (CLI 0.275.0; Public Preview from 2025-04-16, CLI 0.248.0), per https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles (the Python page itself has no label). Note the CLI page still calls 0.205-0.299 "Public Preview" (stale). Minimum CLI differs by page: Python page says 0.275.0+, PyPI page (`databricks-bundles` 1.32.0, Python >= 3.10) says 1.32.0+; use a current CLI.
- `bundle init` default templates (https://docs.databricks.com/aws/en/dev-tools/bundles/templates): `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs`. Custom: Go templating, `databricks_template_schema.json`, `template/` folder, local path or Git URL.
- Dev vs prod fits the Academy rule "targets dev + prod, catalog/schema as variables".

## 4. Free Edition limits (for the `Free Ed.` column)

Source: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations (2026-12-22)
- Serverless only, no custom compute; one SQL warehouse, 2X-Small; max 5 concurrent job tasks; one active pipeline per pipeline type; Lakeflow Connect CDC database connectors unsupported; up to 3 Apps; one workspace/metastore; no account console/account APIs; limited outbound internet (trusted domains); no R or Scala; no custom workspace storage; quota shutdown rest of day when exceeded.
- CLI/bundles support is NOT mentioned on the Free Edition pages, and Free Edition is NOT mentioned on the CLI, CLI auth, bundles overview, jobs tutorial or OAuth M2M pages (re-checked 2026-12-22): silence both ways, so UNVERIFIED (test in module 00 before promising it). The unsupported list does not include CLI, bundles, Unity Catalog, Genie, Auto Loader or system tables.

## 5. Topic -> canonical URL (HTTP 200 checked 2026-12-22 unless noted; titles from page)

| Module | Topic | URL |
|---|---|---|
| 00 | Free Edition | https://docs.databricks.com/aws/en/getting-started/free-edition |
| 00 | CLI install | https://docs.databricks.com/aws/en/dev-tools/cli/install |
| 00 | CLI auth | https://docs.databricks.com/aws/en/dev-tools/cli/authentication |
| 00 | Jobs bundle tutorial (hello job; title "Develop a job with Declarative Automation Bundles") | https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial |
| 01 | Platform components | https://docs.databricks.com/aws/en/getting-started/concepts |
| 01 | Lakehouse | https://docs.databricks.com/aws/en/lakehouse/ |
| 01 | Compute | https://docs.databricks.com/aws/en/compute/ |
| 01 | Serverless | https://docs.databricks.com/aws/en/compute/serverless/ |
| 02 | Unity Catalog | https://docs.databricks.com/aws/en/data-governance/unity-catalog/ |
| 02 | Privileges | https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ |
| 02 | Row filters, column masks | https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks |
| 02 | Lineage | https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage |
| 02 | Volumes | https://docs.databricks.com/aws/en/connect/unity-catalog/volumes |
| 03 | Delta Lake | https://docs.databricks.com/aws/en/delta/ |
| 03 | Liquid clustering | https://docs.databricks.com/aws/en/delta/clustering |
| 03 | Table history / time travel | https://docs.databricks.com/aws/en/delta/history |
| 03 | OPTIMIZE | https://docs.databricks.com/aws/en/delta/optimize |
| 03 | VACUUM | https://docs.databricks.com/aws/en/delta/vacuum |
| 04 | Ingestion overview | https://docs.databricks.com/aws/en/ingestion/ |
| 04 | Auto Loader | https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/ |
| 04 | COPY INTO | https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/ |
| 04 | Lakeflow Connect | https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/ |
| 04 | Federation | https://docs.databricks.com/aws/en/query-federation/ |
| 04 | SFTP | https://docs.databricks.com/aws/en/ingestion/sftp |
| 04 | Kafka | https://docs.databricks.com/aws/en/connect/streaming/kafka/ (taken from ingestion page link, not fetched) |
| 05 | Pipelines landing | https://docs.databricks.com/aws/en/ldp/ |
| 05 | Concepts | https://docs.databricks.com/aws/en/ldp/concepts/ |
| 05 | Expectations | https://docs.databricks.com/aws/en/ldp/expectations |
| 05 | Python reference | https://docs.databricks.com/aws/en/ldp/developer/python-ref |
| 05 | Tutorials / bundle tutorial | https://docs.databricks.com/aws/en/ldp/tutorials ; https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial |
| 06 | Medallion | https://docs.databricks.com/aws/en/lakehouse/medallion |
| 06 | CDC / SCD (AUTO CDC) | https://docs.databricks.com/aws/en/ldp/cdc |
| 07 | Jobs | https://docs.databricks.com/aws/en/jobs/ |
| 07 | Schedules and triggers | https://docs.databricks.com/aws/en/jobs/triggers |
| 07 | Repair failures | https://docs.databricks.com/aws/en/jobs/repair-job-failures |
| 07 | For each task | https://docs.databricks.com/aws/en/jobs/for-each |
| 08 | dbt Core | https://docs.databricks.com/aws/en/dev-tools/dbt |
| 08 | Notebook unit testing | https://docs.databricks.com/aws/en/notebooks/testing |
| 09 | Bundles intro | https://docs.databricks.com/aws/en/dev-tools/bundles/ |
| 09 | Bundle CLI commands | https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands |
| 09 | Settings | https://docs.databricks.com/aws/en/dev-tools/bundles/settings |
| 10 | Resources | https://docs.databricks.com/aws/en/dev-tools/bundles/resources |
| 10 | Variables and substitutions | https://docs.databricks.com/aws/en/dev-tools/bundles/variables |
| 10 | Deployment modes, presets | https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes |
| 10 | Templates | https://docs.databricks.com/aws/en/dev-tools/bundles/templates |
| 10 | Python bundles | https://docs.databricks.com/aws/en/dev-tools/bundles/python/ |
| 10 | Deployment engine | https://docs.databricks.com/aws/en/dev-tools/bundles/direct |
| 11 | CI/CD overview | https://docs.databricks.com/aws/en/dev-tools/ci-cd/ ; https://docs.databricks.com/aws/en/dev-tools/bundles/ci-cd-bundles |
| 11 | GitHub Actions | https://docs.databricks.com/aws/en/dev-tools/ci-cd/github |
| 11 | OIDC for GitHub | https://docs.databricks.com/aws/en/dev-tools/auth/provider-github |
| 12 | System tables | https://docs.databricks.com/aws/en/admin/system-tables/ |
| 12 | Audit log reference | https://docs.databricks.com/aws/en/admin/account-settings/audit-logs |
| 12 | Data quality monitoring | https://docs.databricks.com/aws/en/data-quality-monitoring/ |
| 13 | Classic compute policies | https://docs.databricks.com/aws/en/admin/clusters/policies |
| 13 | Budgets | https://docs.databricks.com/aws/en/admin/account-settings/budgets |
| 13 | Cost management | https://docs.databricks.com/aws/en/admin/usage/ |
| 14 | Genie | https://docs.databricks.com/aws/en/genie/ ; https://docs.databricks.com/aws/en/genie/set-up |
| 14 | Dashboards | https://docs.databricks.com/aws/en/dashboards/ |
| 14 | Metric views | https://docs.databricks.com/aws/en/metric-views/ |
| 99 | Capstone | no single page; reuse 09-11 links |

- `https://docs.databricks.com/aws/en/dev-tools/bundles/tutorial`, `/dev-tools/bundles/targets`, `/dev-tools/ci-cd/best-practices`, `/admin/usage/budgets`, `/metric-views/requirements` and `/metric-views/yaml-reference` return 404: do not use.
- Review 2026-12-22: every URL in the table above was re-fetched and loads (HTTP 200). The page's own language selector names a different canonical path for some: `/dev-tools/bundles/ci-cd(-bundles)` -> `/dev-tools/ci-cd/`; `/dev-tools/dbt` -> `/partners/prep/dbt`; `/genie/set-up` -> `/genie-agents/set-up`; `/metric-views/` -> `/uc-semantics/metric-views/`; `/delta/clustering|history|optimize|vacuum` -> `/tables/clustering|history|operations/optimize|operations/vacuum`; `/connect/unity-catalog/volumes` -> `/volumes/`. Prefer the canonical path in new decks. Titles: `/admin/account-settings/audit-logs` "Audit log reference" (account audit logs; the system table is `/admin/system-tables/audit-logs`), `/admin/clusters/policies` "Create and manage classic compute policies", `/admin/account-settings/budgets` "Create and monitor budgets", `/data-quality-monitoring/` "Data quality monitoring".
- Azure/GCP mirrors (learn.microsoft.com) not compared, except the bundles resources page (used for the sections the AWS page truncates).
## Surprises: where docs contradict common belief

1. DABs are now "Declarative Automation Bundles"; the docs say "formerly Databricks Asset Bundles".
2. **Terraform engine is gone**: removed in CLI 1.20.0, direct engine default since 1.3.0. Old advice about Terraform state and `.databricks/bundle/.../terraform` is obsolete for current CLI.
3. CLI is 1.x (v1.32.0), not 0.x; only the docs' minimum version and Python bundles requirement still quote 0.x.
4. `presets` is not top-level; it lives inside a target.
5. Resource list is large (44), includes `genie_spaces`/`genie_agents`, `catalog`, `schema`, `volume`, `secret`, Postgres/Lakebase resources, `mcp_service`.
6. "Genie spaces" were renamed **Genie Agents**; Genie is now Genie One / Genie Agents / Genie Code; "AI/BI Genie" is not on the landing page.
7. DLT: the `dlt` module is replaced by `pyspark.pipelines` (`dp`); APPLY CHANGES is replaced by AUTO CDC.
8. `CREATE STREAMING TABLE` is the docs-recommended alternative to `COPY INTO`.
9. Free Edition: serverless only, one active pipeline per type, CDC connectors unsupported, no word on CLI/bundle support.
10. `brew trust databricks/tap` is now required with Homebrew 6.
11. The CLI can auto-install "AI tools for coding agents" on first run after consent; mention how to disable it in the setup module.
12. Workflows is now Lakeflow Jobs; Lakeflow Connect is the ingestion umbrella that also covers Auto Loader and Kafka pages.


---
# Part B: Free Edition, CI/CD, audit, Genie, ingestion

# FACTS part B: Free Edition, CI/CD, audit, Genie, ingestion

Checked: 2026-12-22. Source: live official docs (AWS docs; Azure mirror not compared). The fetch tool summarizes pages, so
re-open the URL before quoting a number in a deck. UNVERIFIED = not stated on the pages read.

## 1. Free Edition
- What: no-cost edition for learners; replaced Community Edition (retired 2025). "Serverless-only, quota-limited environment". https://docs.databricks.com/aws/en/getting-started/free-edition (2026-12-22)
- Signup: https://login.databricks.com/?dbx_source=docs&intent=CE_SIGN_UP (link on the page above, 2026-12-22)
- Limits (https://docs.databricks.com/aws/en/getting-started/free-edition-limitations, 2026-12-22):
  - serverless compute only; no custom compute; outbound internet limited to trusted domains
  - 1 SQL warehouse, 2X-Small; max 5 concurrent job tasks per account; 1 active pipeline per pipeline type
  - Apps: up to 3 per account, auto-stop 24h after start/update/redeploy (restart allowed)
  - Lakebase: 1 project; fair-usage quota: exceeding it stops compute for the rest of the day (extreme case: the month)
  - 1 workspace + 1 metastore per account; no account console / account-level APIs; sign-in via email OTP, Google, Microsoft; no SSO/SCIM
  - not supported: R and Scala, custom workspace storage, online tables, Lakeflow Connect DB connectors that use CDC, clean rooms, legacy features, Knowledge Assistant
  - non-commercial use only; no SLA; inactive accounts may be deleted

| Feature | Free Edition | Evidence |
|---|---|---|
| Serverless compute | YES (only option) | limitations page |
| Unity Catalog | IMPLIED (limitations: "One workspace and one metastore per account"; free-edition page links a "Create your first table and grant privileges" tutorial, not opened). UC is not named in the feature list nor the unsupported list | free-edition + limitations pages |
| Lakeflow pipelines (SDP) | YES, 1 active per type | limitations page |
| Lakeflow Jobs | YES, 5 concurrent tasks | limitations page |
| Apps | YES, max 3, 24h auto-stop | limitations page |
| AI/BI dashboards | YES ("build interactive dashboards with Genie") | free-edition page |
| Genie Agents/spaces (data Q&A) | UNVERIFIED (free-edition page says "Use Genie to interact with and visualize your data" under dashboards and lists Genie Code; Genie Agents not named. Genie Agents "require a pro or serverless SQL warehouse"; the Free warehouse type is not stated) | https://docs.databricks.com/aws/en/genie-agents/set-up (`/genie/set-up` serves the same page) |
| Databricks CLI + bundles, auth | UNVERIFIED (no Free Edition statement on bundle/CLI/auth pages; test in a real Free workspace before promising it) | https://docs.databricks.com/aws/en/dev-tools/bundles/ , https://docs.databricks.com/aws/en/dev-tools/cli/authentication |
| Auto Loader | UNVERIFIED (not named; runs on serverless; outbound limits apply to external sources) | limitations page silent |
| System tables | UNVERIFIED (system tables page does not mention Free Edition) | https://docs.databricks.com/aws/en/admin/system-tables/ |
| Lakeflow Connect: CDC DB connectors | NO | limitations page |
| Lakeflow Connect: SaaS/other connectors | UNVERIFIED | https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/ |

- Account-level APIs are unavailable, so the account-level OIDC federation policy step (section 2) is probably not possible on Free Edition. Inference, UNVERIFIED.

## 2. CI/CD with GitHub Actions
- Naming: "Declarative Automation Bundles" (DABs), formerly Databricks Asset Bundles; rename release note dated Mar 16, 2026. https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles (2026-12-22)
- Bundles = "recommended approach to CI/CD on Databricks"; prefer service principals over users. https://docs.databricks.com/aws/en/dev-tools/bundles/ci-cd (2026-12-22). That page has no YAML; examples are here:
- GitHub Actions guide: https://docs.databricks.com/aws/en/dev-tools/ci-cd/github (2026-12-22)
  - `databricks/setup-cli` is a composite action; step before any `databricks` command.
  - Pin: README shows `uses: databricks/setup-cli@v1.32.0` (tag) or `@main` + `with: version: 1.32.0`. `action.yml` inputs: `version` (default latest), `snapshot`, `branch` (snapshot builds). The repo has tags (latest v1.32.0, 2026-12-17) but no GitHub Release objects. README and action.yml do not mention commit-SHA pinning (UNVERIFIED whether supported by the maintainers; a SHA on `uses:` is generic GitHub behavior). https://github.com/databricks/setup-cli . The guide's JAR example says "Pin to a specific version".
  - Auth recommended: workload identity federation (OIDC). Job needs `permissions: id-token: write` (+ `contents: read`); env `DATABRICKS_AUTH_TYPE=github-oidc`, `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` (service principal application ID). No Databricks secret stored.
  - Fallback: OAuth secret of a service principal -> token stored as GitHub secret (`SP_TOKEN` mapped to `DATABRICKS_TOKEN`); the page recommends federation to avoid it.
  - Structure of the examples: `.github/workflows/*.yml`; `on: pull_request` / `push` with branch filters; `concurrency` group; steps checkout -> setup-cli -> `databricks bundle deploy` / `bundle run <job> --refresh-all`; `DATABRICKS_BUNDLE_TARGET` picks the target; `if` limits prod deploy to pushes on `main`; `working-directory` = bundle root. Separate flows: `dev` on PR, `prod` on push to main.
  - Pipeline tests example: CLI v1.27.0+, `databricks pipelines test` with `--junit-xml`, marked Beta (fails with `PIPELINE_TEST_NOT_ENABLED` otherwise).
- OIDC federation detail: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github (2026-12-22)
  - Policy fields: organization, repository, entity type (Branch default; Environment recommended, needs `environment:` in the workflow), issuer `https://token.actions.githubusercontent.com`, subject (exact match to token `sub`), audiences (recommended: Databricks account ID; default if omitted).
  - Subject, confirmed 2026-12-22 (provider-github page): older repos `repo:<org>/<repo>:environment:prod`; "Repositories created, renamed, or transferred on or after July 15, 2026 include numeric organization and repository IDs", example `repo:octo-org@123456/octo-repo@456789:environment:prod` (so `repo:<org>@<org-id>/<repo>@<repo-id>:environment:<name>`; the page does not name the placeholders or say how to find the IDs: see GitHub OIDC docs, UNVERIFIED). The CI/CD page adds that older repos keep the old form "unless they opt in to the immutable format" (how: UNVERIFIED). Subject must match the token `sub` exactly; only the environment form is documented with a string. Branch is the default entity type but its subject string is not given (UNVERIFIED). Policy JSON: `{"oidc_policy": {"issuer": "https://token.actions.githubusercontent.com", "audiences": ["<account-id>"], "subject": "..."}}`; audiences default to the account ID if omitted (the separate oauth-federation-policy page uses `https://github.com/<org>` in its example). UI path: accounts console > User management > Service principals > Credentials & secrets > Federation policies > Create policy (max 20 policies per SP; numeric SP id via `databricks account service-principals list --filter 'applicationId eq "<app-id>"'`). Workflow: `permissions: id-token: write, contents: read`; env `DATABRICKS_AUTH_TYPE: github-oidc`, `DATABRICKS_HOST`, `DATABRICKS_CLIENT_ID` (SP application UUID). The bundle/JAR examples on the GitHub page still use `DATABRICKS_TOKEN` from `SP_TOKEN` with a tip to switch to federation.
  - CLI: `databricks account service-principal-federation-policy create <SP_ID> --json '{"oidc_policy": {...}}' --profile <your-profile>` (account-level, needs account admin; not Free Edition, see above).
  - Reusable workflow: policy `subject_claim: job_workflow_ref`; `id-token: write` goes on the CALLING workflow.
- Secrets handling: with OIDC only non-secret values (host, client ID) are needed; the guide stores `DATABRICKS_HOST` as a repository variable (Git folder example) or secret (JAR example); `DATABRICKS_CLIENT_ID` as secret.
- CLI version facts (release notes URL above): bundles need CLI >= v0.218.0 (https://docs.databricks.com/aws/en/dev-tools/bundles/); Terraform engine REMOVED in CLI 1.20.0 (Oct 7, 2026; pin 1.19 to keep it); direct engine GA and default for new bundles since CLI 1.3.0 (Jun 10, 2026); bundle deployment history Public Beta, CLI 1.23.0.

## 3. Audit and observability
- System tables reference (64 tables listed): https://docs.databricks.com/aws/en/admin/system-tables/ (2026-12-22)
  - Needs Unity Catalog. Account admins see system tables by default; others need `USE CATALOG` on `system`, `USE SCHEMA`, `SELECT`. System views (`system.<schema>_by_principal`) are queryable by all users, row-filtered (need DBR 19+ compute meeting ABAC requirements).
  - Retention: free default 395 days; account admin can set 30-3,650 days (`st_retention` setting); beyond 395 days costs storage; decreases apply after 7 days. Some schemas excluded (e.g. `telemetry`, `data_quality_monitoring`).
- Audit: `system.access.audit`, Public Preview. Columns: account_id, workspace_id, version, event_time, event_date, source_ip_address, user_agent, session_id, user_identity, identity_metadata, service_name, action_name, request_id, event_id, request_params (map), response, audit_level. Filter on `event_date`. Account-level events have workspace_id 0. https://docs.databricks.com/aws/en/admin/system-tables/audit-logs . Latency not stated (UNVERIFIED beyond the global 395 days retention).
- Billing: `system.billing.usage` (GA), `list_prices` (GA per overview table; the billing page itself does not mention it), `cost` and `attributed_cost` (Beta). Key columns: record_id, workspace_id, sku_name, billing_origin_product, usage_type, usage_quantity, usage_unit, usage_date, usage_start/end_time, custom_tags, usage_metadata, identity_metadata, record_type (ORIGINAL/RETRACTION/RESTATEMENT). Records typically within 12 h. Non-admins use `system.billing_by_principal.usage`. https://docs.databricks.com/aws/en/admin/system-tables/billing
- Lineage: `system.access.table_lineage`, `system.access.column_lineage`; rolling 395 days in the tables; Catalog Explorer/lineage API keep data captured after 2024-09-01 indefinitely; only a subset of events is captured. https://docs.databricks.com/aws/en/admin/system-tables/lineage
- Compute: `system.compute.clusters`, `node_types`, `node_timeline` (minute-level), `instance_events`, `instance_pools`, plus `warehouses`, `warehouse_events`. The page says these cover all-purpose/jobs compute, NOT serverless or SQL warehouses. Per-table retention not stated (a "90 days for node_timeline" belief is UNVERIFIED). https://docs.databricks.com/aws/en/admin/system-tables/compute
- Other useful: `system.lakeflow.*` (jobs, job_run_timeline, pipelines, pipeline_events...), `system.query.history`, `system.storage.predictive_optimization_operations_history`, `system.data_quality_monitoring.table_results`.
- Enable system schemas: `PUT /api/2.1/unity-catalog/metastores/{metastore_id}/systemschemas/{schema}` (Public Preview; account admin or metastore admin). CLI: `databricks system-schemas enable METASTORE_ID SCHEMA_NAME --profile <your-profile>`; also `list`, `disable`. Enabling does not grant access. https://docs.databricks.com/api/workspace/systemschemas/enable , https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands . Whether any schemas are auto-enabled today: UNVERIFIED (overview gives no steps). Note: the CLI page's example passes `system.audit` as schema name while the API says name without catalog prefix: check before use.
- Data quality:
  - Pipeline expectations: Python `@dp.expect`, `@dp.expect_or_drop`, `@dp.expect_or_fail`, plus `expect_all*` (Python only); SQL `CONSTRAINT name EXPECT (expr) [ON VIOLATION DROP ROW | FAIL UPDATE]`. Default action warn. Metrics for warn/drop only; UI "View data quality" in the Tables tab, or the event log. No UDFs/subqueries in constraints. https://docs.databricks.com/aws/en/ldp/expectations
  - Monitoring features today: "anomaly detection" and "data profiling" (data profiling formerly Lakehouse Monitoring). Serverless, billed under `DATA_QUALITY_MONITORING`. GA/Preview status not stated. https://docs.databricks.com/aws/en/data-quality-monitoring/
  - Naming: pipelines page title "Spark Declarative Pipelines on Lakeflow", "Lakeflow pipelines" in running text (https://docs.databricks.com/aws/en/ldp/). Jobs = "Lakeflow Jobs" (https://docs.databricks.com/aws/en/jobs/).

## 4. Genie
- Genie is the umbrella: Genie One (business-user interface), Genie Agents (configured by data teams), Genie Code (coding assistant). https://docs.databricks.com/aws/en/genie/ (2026-12-22)
- "Genie Agents" were formerly called "Genie Spaces". Same feature. https://docs.databricks.com/aws/en/genie/set-up
- Create via UI: sidebar Genie Agents -> New -> pick data sources -> Create; Genie Code then suggests context. Add example SQL and instructions before sharing.
- Prerequisites: data in Unity Catalog; Databricks SQL entitlement; CAN USE on a pro or serverless SQL warehouse; SELECT on the data; CAN EDIT on the agent; partner-powered AI features enabled by an account admin. Limits: 50 tables/views/metric views per agent, 200,000 conversations per agent, 10,000 messages per conversation.
- Pricing note on the Genie page: Genie One/Agents user usage free through 2027-01-31 (service principals excluded); Genie Code pay-as-you-go from 2026-07-08. Re-check before publishing.
- Bundles: YES (reviewed 2026-12-22, resources page read verbatim). TWO resource types, both direct-engine-only, no preview label on either:
  - `genie_spaces` (section heading "genie_space"; "Added in Databricks CLI version 1.3.0"; release note 2026-06-10 "New resources for Genie Agents (formerly Genie Spaces)"). Fields: `title`, `description`, `warehouse_id`, `serialized_space` or `file_path` (to a `.geniespace.json`), `parent_path`, `permissions`, `lifecycle`.
  - `genie_agents` (section heading "genie_agent"; added 1.29.0). Fields: `display_name`, `definition`, `description`, `genie_agent_id`, `warehouse_id`, `parent_path`, `permissions`, `lifecycle`. There is no `genie_agent` YAML key; the singular is only the section heading. Why two types, and which one new work should use: UNVERIFIED (the release note for 1.3.0 points to the older one). Before a lab uses either, run `databricks bundle schema` / `validate` with the lab's CLI.
  - The page's "Added in" wording is "Added in Databricks CLI version X" (not "X or above"). Setting the minimum `databricks_cli_version` accordingly is a safe reading.
  - `databricks bundle generate genie-space [flags]`: `--existing-id` (ID of the Genie agent), `-f/--force`, `-s/--genie-space-dir` (default `src`), `--resource` (resource key to watch), `-d/--resource-dir` (default `resources`), `--watch`. No `--bind` on genie-space; no `generate genie-agent` subcommand. https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
  - https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- Dashboards: `dashboard` resource (CLI >= 0.232.0): `display_name`, `file_path` (.lvdash.json), `warehouse_id`, `dataset_catalog`, `dataset_schema`, `embed_credentials` (default false), `permissions`. Use `bundle generate` to pull UI edits back.
- Resource type list on the page (44): alert, app, catalog, cluster, cluster_policy, dashboard, data_quality_monitor, database_catalog, database_instance, experiment, external_location, feature, feature_spec, genie_agents, genie_spaces, instance_pool, job, job_run, materialization_set, mcp_service, model, model_provider_service, model_service, model_serving_endpoint, pipeline, postgres_* (branch, catalog, data_api, database, endpoint, project, role, snapshot_schedule, synced_table), quality_monitor, registered_model, schema, secret, secret_scope, sql_warehouse, synced_database_table, vector_search_endpoint, vector_search_index, volume. Resolved in review: the YAML key is `genie_agents` (plural); `genie_agent` is only the section heading.

## 5. Ingestion
- Layers (most managed first): managed connectors -> Lakeflow pipelines -> Structured Streaming; Databricks recommends starting with the most managed layer. https://docs.databricks.com/aws/en/ingestion/
- Cloud storage: Auto Loader (`cloudFiles`); in pipelines it is "the recommended approach" for incremental ingestion; file notification mode with file events recommended for most workloads (default is directory listing). https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/
- COPY INTO: still documented (retriable, idempotent) but SQL users are pointed to streaming tables (`CREATE STREAMING TABLE`). https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/
- Lakeflow Connect families: database CDC (MySQL, PostgreSQL, SQL Server; need gateway + staging storage), query-based, SaaS (Salesforce, HubSpot, Jira, Workday, and more), file sources (Google Drive, SharePoint), streaming (Kafka, RabbitMQ), community, custom. Release states vary per connector; the page gives none. Creatable via UI, Connections API, CLI, bundles, except OAuth-U2M-only ones (Confluence, Google Ads, HubSpot, Meta Ads, Slack, Slack Audit Logs, TikTok Ads, Zendesk Support). https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/
- Lakehouse Federation: query federation (JDBC pushdown: MySQL, PostgreSQL, Teradata, Oracle, Redshift, Salesforce Data 360, Snowflake, SQL Server, Synapse, BigQuery, Databricks) and catalog federation (Hive metastores, Glue, Snowflake, Palantir Foundry, Workday Data Connect, Salesforce Data 360). Read-only, via UC connection + foreign catalog. https://docs.databricks.com/aws/en/query-federation/
- SFTP: Lakeflow Connect file connector; `cloudFiles` with `sftp://` path or `read_files` in streaming tables; needs UC, CREATE CONNECTION, DBR 17.3+ (18.2+ for `databricks.connection`); auth PEM key (recommended) or password. No COPY INTO / spark.read / dbutils.ls; `cloudFiles.useNotifications` and `useManagedFileEvents` unsupported. Beta/GA not stated. https://docs.databricks.com/aws/en/ingestion/sftp
- Kafka: `spark.readStream.format("kafka")`, SQL `read_kafka` (DBR 13.3 LTS+), pipelines in Python. `kafka.bootstrap.servers` + one of `subscribe`/`subscribePattern`/`assign`. `Trigger.AvailableNow` for incremental batch. Auth: UC service credentials, SASL/SSL, MSK/Event Hubs/Managed Kafka options. Free Edition reachability: UNVERIFIED (outbound restricted). https://docs.databricks.com/aws/en/connect/streaming/kafka

## Surprises: where docs contradict common belief
- Terraform engine no longer exists (removed in CLI 1.20.0, Oct 2026); direct engine is the default. Old material saying "Terraform under the hood" is stale.
- "Genie spaces" are now "Genie Agents" (inside a Genie family: One, Agents, Code); bundles CAN define them (`genie_spaces` since CLI 1.3.0, `genie_agents` since 1.29.0).
- "DLT" is now Lakeflow pipelines / Spark Declarative Pipelines on Lakeflow; Workflows is Lakeflow Jobs; Lakehouse Monitoring is "data profiling" next to "anomaly detection".
- Free Edition is serverless only: no custom clusters, no R/Scala, no CDC DB connectors; the docs say nothing on CLI/bundles/system tables for it. Do not promise them in labs without a live test.
- COPY INTO is not marked deprecated on its page, but SQL users are told to prefer streaming tables; Auto Loader is the recommended path.
- GitHub OIDC subject format changed for repos created on/after 2026-07-15 (numeric IDs); older examples break.
- Lineage system tables keep 395 days, not 1 year; the audit table is still Public Preview; compute system tables exclude serverless and SQL warehouses.
- `setup-cli` examples mostly use `@main` (floating); tag pinning is documented as an example.

---
# Review log (independent re-check, 2026-12-22)

Method: each item below was re-read on the live official page by a reviewer who did not write it (fetch tool; where it returned only a summary of a long page this is said). Sources outside docs.databricks.com: github.com/databricks/cli and setup-cli, pypi.org/project/databricks-bundles, and the Azure mirror of the bundles resources page (learn.microsoft.com, `updated_at` 2026-12-17) for the sections the AWS page truncates.

## Changed or confirmed
1. **Genie bundle keys**: both `genie_spaces` (CLI 1.3.0) and `genie_agents` (CLI 1.29.0) are real, both direct-engine-only, no preview label. `genie_agent` is only a section heading, not a key. `bundle generate genie-space` exists with the flags listed in Part B section 4; there is no `generate genie-agent`.
2. **OIDC subject**: confirmed the cutoff wording ("created, renamed, or transferred on or after July 15, 2026") and the example `repo:octo-org@123456/octo-repo@456789:environment:prod`; required env vars and `permissions` confirmed. Added the policy JSON, UI path and audience default.
3. **Resource types**: read the whole page (AWS text for the first ~400k chars, Azure mirror for the rest). Section-level labels and "Added in" versions added; a few field-level Beta labels named as a warning.
4. **Metric views**: no overall GA label exists on the pages; DBR 16.4+ to create, 17.3+ for the documented example and materialization; YAML `version` field; Beta sub-features named. Two wrong URLs found (404).
5. **Python bundles**: **GA** (release note 2025-10-27, CLI 0.275.0). Not a top-level key on the settings page. Min CLI wording differs between the Python page (0.275.0) and PyPI (1.32.0).
6. **Auth env vars**: `DATABRICKS_HOST` and `DATABRICKS_CONFIG_PROFILE` are documented on the env-vars page (not on the CLI auth page); full list and `.databrickscfg` fields added. `DATABRICKS_BUNDLE_ENGINE` is only on the direct-engine page.
7. **Direct engine**: release notes confirm "Direct deployment engine is GA" (2026-06-10, CLI 1.3.0) and Terraform removal (2026-10-07, CLI 1.20.0).
8. **URL table**: all entries load; canonical-path notes and 404 list extended.
9. Free Edition x Unity Catalog downgraded from YES to IMPLIED (only "one metastore per account" is stated).

## Stays UNVERIFIED
- Free Edition support for CLI, bundles, service principals/OAuth, Genie Agents (warehouse type), Auto Loader, system tables: the docs are silent in both directions. Only a real Free workspace test settles it.
- Core metric views overall GA status and original announcement date; Nov 2026 "parameters GA" is from the release-notes index only.
- How to find the numeric GitHub org/repo IDs and how to opt in to the immutable subject format; subject strings for branch/tag/pull_request entities.
- Why Genie has two bundle resource types and which one new work should use.
- Legacy `model` bundle key; `catalog`-style direct-only notes for resource sections after `postgres_branch` come from the Azure mirror, not the AWS page.
- Commit-SHA pinning of `setup-cli`; Azure/GCP differences generally.
- JSON schema keys under `resources` (the file is 1.4 MB; the reviewer could read only its start and end).
- The earlier-flagged items outside the seven review points (per-connector Lakeflow Connect status, SFTP Beta/GA, Kafka on Free Edition, `system.compute` retention) were not re-checked in this pass.
