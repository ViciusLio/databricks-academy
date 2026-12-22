# Theory recap: DABs advanced

Declarative Automation Bundles (DABs, formerly Databricks Asset Bundles) can manage many resource types from one folder. This page covers the advanced half: resources, references, variables, overrides, presets, adopting existing resources, templates, Python bundles and the direct engine.
Every claim links to the official page it comes from. Checked 2026-12-22. Independently reviewed on 2026-12-22 (see REVIEW.md); the lab was not executed against a workspace. Items marked UNVERIFIED were not confirmed and must be checked before you rely on them.

## Key concepts

- **Resources.** Declared under the `resources` mapping; `databricks bundle validate` warns about unknown resource properties. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Types.** The docs table lists 44 types, among them job, pipeline, schema, volume, dashboard, app, catalog, sql_warehouse, registered_model, genie_agents and genie_spaces. YAML keys are plural (`schemas`, `volumes`, `pipelines`). Some fields carry Beta or Preview labels, so read the label of what you use. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Schema and volume keys.** A schema takes `name` and `catalog_name` (both required), plus `comment`, `properties`, `storage_root`, `grants`. A volume takes `name`, `catalog_name`, `schema_name`, plus `comment`, `volume_type`, `storage_location`, `grants`. The keys are listed on the resources page; which ones are required comes from the JSON schema of the CLI (`databricks bundle schema`, v1.14.0 here), not from that page. The page adds that the owner of a schema is always the deployment user (`run_as` is ignored for schemas). [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **References between resources.** `${resources.<type>.<key>.<field>}`, for example `${resources.jobs.<job-name>.id}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Complex variables.** A variable is a string unless declared `type: complex`, the only valid value for `type`; use it as `${var.my_cluster}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Lookups.** `lookup: { <object-type>: '<name>' }` resolves a name to an id. Types: alert, cluster_policy, cluster, dashboard, instance_pool, job, metastore, notification_destination, pipeline, query, service_principal, warehouse. A missing or duplicate name is an error. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Precedence** (highest first): `--var`, `BUNDLE_VAR_<name>`, `variable-overrides.json`, target `variables`, top-level `default`. Variables are deployment-time. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Substitutions.** `${bundle.name}`, `${bundle.target}`, `${workspace.host}`, `${workspace.current_user.userName}`, `${workspace.current_user.short_name}`, `${workspace.file_path}`, `${workspace.root_path}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **include.** Globs relative to the declaring file; everything except `databricks.yml` must be listed. The docs do not state a merge order across included files (UNVERIFIED). [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- **Target overrides.** Tasks are joined on `task_key`, job clusters on `job_cluster_key`, pipeline clusters on `label`, artifacts by identifier; on a conflict the target wins and non-conflicting fields from both are kept. [Override with target settings](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override)
- **Modes and presets.** Development and production behaviours are in module 09. Presets: `artifacts_dynamic_version`, `jobs_max_concurrent_runs`, `name_prefix`, `pipelines_development`, `source_linked_deployment` (deprecated), `tags`, `trigger_pause_status`; in development mode `trigger_pause_status` is always `PAUSED`. Presets override the mode, and a single resource's setting overrides presets. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- **Schemas in dev mode.** The prefix from `presets.name_prefix` or dev mode is added to Unity Catalog schema names; `experimental.skip_name_prefix_for_schema` (CLI 0.255.0) skips it. Tags are not supported for schemas. Volumes are not given the dev prefix in development mode. [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference) [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **generate.** `databricks bundle generate` has subcommands app, dashboard, genie-space, job, pipeline. For a job: `--existing-job-id`, `--bind`, `-d/--config-dir`, `-s/--source-dir`, `-f/--force`; only notebook-task jobs are supported. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **bind.** `databricks bundle deployment bind KEY RESOURCE_ID` (`--auto-approve`, `--force-lock`), `unbind KEY`, `migrate`. Bind is supported for all resource types; ID formats: job numeric, pipeline UUID, schema `catalog.schema`, volume `catalog.schema.volume`. Deploying config for an existing resource without binding creates a new resource. Use bind with `--target`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Custom templates.** A `databricks_template_schema.json` plus a `template` folder, Go `text/template` syntax, `.tmpl` files. Schema fields include `properties` (`default`, `description`, `enum`, `order`, `pattern`), `welcome_message`, `success_message`, `min_databricks_cli_version`. Run with `databricks bundle init <path-or-url>`; `--template-dir` when the schema file is not at the repo root. [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)
- **Python bundles.** Package `databricks-bundles`, CLI 0.275.0 or above, a `python:` section with `venv_path` and `resources: ['resources:load_resources']`, optional mutators, and `databricks bundle init pydabs`. The page shows no Beta, Preview or GA label (status UNVERIFIED). [Python bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python/)
- **Direct engine.** CLI 0.279.0+ supports `terraform` and `direct`; new bundles from 1.3.0 default to direct; 1.14+ auto-migrates; 1.20.0 removed Terraform. Select with `bundle.engine` or `DATABRICKS_BUNDLE_ENGINE` (config wins). "Up to 40% faster", `bundle plan -o json` and `bundle deploy --plan`. Removed fields revert to the resource default. GA/Preview label: UNVERIFIED. [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)

## Best practices

- One resource, one file, one home: split by resource type or domain and list the folder in `include`. (Our advice, because the docs state no merge order.) [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- Link resources with references instead of retyping names. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- Keep per-target differences in target `variables`, `presets` and small `resources` overrides. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) [Override with target settings](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override)
- Before adopting a resource, run `generate` and review the YAML, then `bind`, then `plan`, then `deploy`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Use `bundle plan` before every deploy to see the actions (Academy advice; the page only describes the command). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Use a recent CLI: Python bundles need 0.275.0, direct 0.279.0, and Terraform is gone from 1.20.0. [Python bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python/) [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)
- Put a `min_databricks_cli_version` in custom templates so users see a clear message. [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)

## Common pitfalls

- **Twin resources.** Config for an existing resource, deployed without bind, creates a new one. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Dev prefix on schemas.** In dev mode schema names get the prefix (volumes do not); check the real name in Catalog Explorer before querying. [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- **Lookup of a name that is missing or duplicated** is an error. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Wrong lookup type name.** The type is `warehouse`, not `sql_warehouse`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Unreviewed generate output.** Only notebook-task jobs are supported by `generate job`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Terraform tutorials.** The engine was removed in 1.20.0; pin CLI 1.19 only if you must keep it. [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)
- **Cleanup.** The destroy section says it permanently deletes previously deployed jobs, pipelines, other resources and artifacts. It does not name schemas or volumes, and does not say what happens to tables the job wrote (UNVERIFIED): check Catalog Explorer and clean up yourself. `lifecycle.prevent_destroy` can protect a resource ([Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Free Edition.** The docs are silent on CLI and bundles there (UNVERIFIED). [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 questions, answers at the bottom)

1. What is the only valid value of a variable's `type`?
2. A job already exists in the workspace and you deploy bundle config for it without binding. What happens?
3. Name three presets from the reference.
4. From which CLI version do Python bundles work, and which package do you install?
5. Which CLI release removed the Terraform engine, and which setting selects the engine on older CLIs?

**Answers.**
1. `complex`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
2. A new resource is created instead of updating the existing one. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
3. Any three of: `artifacts_dynamic_version`, `jobs_max_concurrent_runs`, `name_prefix`, `pipelines_development`, `tags`, `trigger_pause_status` (`source_linked_deployment` is the deprecated one). [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
4. 0.275.0 or above; package `databricks-bundles`. [Python bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python/)
5. 1.20.0; `bundle.engine` (or `DATABRICKS_BUNDLE_ENGINE`, config wins). [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)

## Official sources

- https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- https://docs.databricks.com/aws/en/dev-tools/bundles/reference
- https://docs.databricks.com/aws/en/dev-tools/bundles/variables
- https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes
- https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override
- https://docs.databricks.com/aws/en/dev-tools/bundles/templates
- https://docs.databricks.com/aws/en/dev-tools/bundles/python/
- https://docs.databricks.com/aws/en/dev-tools/bundles/direct
- https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
