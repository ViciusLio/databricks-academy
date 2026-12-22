# Theory recap: DABs 101

Declarative Automation Bundles (DABs, formerly Databricks Asset Bundles) describe a project as files and let the Databricks CLI deploy it.
Every claim below links to the official page it comes from. Checked 2026-12-22. Independently reviewed on 2026-12-22 (see REVIEW.md); the lab was not executed against a workspace.

## Key concepts

- **Bundle.** "An end-to-end definition of a project"; metadata is YAML and the CLI validates, deploys and runs it. CLI v0.218.0 or above is the documented minimum. [Bundles intro](https://docs.databricks.com/aws/en/dev-tools/bundles/)
- **databricks.yml.** One and only one per bundle, at the project root. The `bundle` mapping with a `name` is required. Top-level keys include `include`, `variables`, `workspace`, `permissions`, `resources`, `targets`, `artifacts`, `sync`, `scripts`. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- **include.** A list of paths or globs of more YAML files to merge in. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- **Targets.** Named deployment contexts (for example dev and prod); only one may be `default: true`; `mode` and `presets` are set per target. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- **Deployment modes.** `development` prefixes resource names with `[dev ${workspace.current_user.short_name}]`, tags jobs and pipelines, pauses schedules and triggers, enables concurrent runs and disables the deployment lock. `production` validates pipelines are `development: false`, checks the Git branch if the target sets one, forbids cluster overrides and, unless `run_as` is a service principal, validates that `run_as` and `permissions` are specified. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Presets.** Set under a target (`targets.<name>.presets`; the [configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference) also lists a top-level `presets` mapping), for example `name_prefix`, `pipelines_development`, `trigger_pause_status`, `jobs_max_concurrent_runs`, `tags`. The page does not give the full list. Presets override mode defaults; settings on a single resource override presets. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Variables.** Defined under `variables` (`description`, `default`, `type`, `lookup`), used as `${var.<name>}`; a variable is a string unless declared `complex`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Precedence** (highest first): `--var`, `BUNDLE_VAR_<name>` env var, `.databricks/bundle/<target>/variable-overrides.json`, target-level `variables`, top-level `default`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Substitutions** such as `${bundle.name}`, `${bundle.target}`, `${workspace.current_user.userName}`, `${workspace.file_path}`, `${workspace.root_path}`, `${resources.jobs.<name>.id}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Where files land.** `root_path` identifies a bundle and defaults to `~/.bundle/${bundle.name}/${bundle.target}`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) The tutorial shows source files in a `files` folder under that path in the workspace UI. [Jobs tutorial](https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial)
- **Commands.** `init`, `validate`, `plan`, `deploy`, `run`, `summary`, `destroy`, `generate` (app, dashboard, genie-space, job, pipeline), `open`, `sync`, `schema`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Templates for `init`:** `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs`. [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)
- **Serverless Python task.** The docs example uses a task-level `environment_key` and a job-level `environments` list with `spec.environment_version: '2'`; `environment_key` is required for Python script tasks on serverless. [Resource examples](https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples) The serverless page recommends choosing an environment version explicitly. [Serverless jobs](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)

## Best practices

- Pass the target every time (`-t dev`). If you omit it, `deploy` uses the default target. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Run `validate` before `deploy`, and `plan` to preview (Academy advice; the page only describes what each command does). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Keep one set of resources and move differences into target `variables`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- In production prefer a service principal for `run_as`; the production-mode checks expect `run_as` and `permissions`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- Use the same method (`--var`, env var, file) for `deploy` and `run`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- No host, token or profile inside YAML in a public repo: pass `--profile <your-profile>` on the CLI. (Academy rule, see `docs/VERIFICATION.md` in this repo.)
- Use `--auto-approve` only in scripts you trust; by default `destroy` asks for confirmation. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Prefer current CLI releases: the docs say the Terraform engine is gone from CLI 1.20.0 and the direct engine is the default. [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)

## Common pitfalls

- **Name or target change = new deployment**, because `root_path` (built from both) is the bundle's identity. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Production mode validates before it deploys:** the Git branch must match the target's `git: branch` if one is set (override with `--force`), and, unless `run_as` is a service principal, `run_as` and `permissions` must be specified. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Dev mode pauses schedules.** A job that "never runs" in dev may simply be paused. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Passing job parameters wrongly to `run`** causes an error when the job has none, or when it uses task parameters. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **`destroy` and data.** The docs say destroy permanently deletes previously deployed jobs, pipelines, other resources and artifacts and cannot be undone; they do not say what happens to tables the job created (UNVERIFIED), so clean those yourself. [Work tasks](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks)
- **Free Edition.** The docs are silent on CLI and bundles there (UNVERIFIED). [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- **Stale tutorials** still say Databricks Asset Bundles and Terraform state. [Bundles intro](https://docs.databricks.com/aws/en/dev-tools/bundles/)

## Quiz (5 questions, answers at the bottom)

1. You set `schema` to `a` in the top-level `default`, `b` in the target `variables`, and run with `BUNDLE_VAR_schema=c`. No `--var`. Which value is used?
2. Name two things `development` mode does to a deployed job.
3. Where can `presets` be set in `databricks.yml`?
4. You rename the bundle `name` and deploy again to the same target. What happens?
5. Which command shows what a deploy would do without changing anything?

**Answers.**
1. `c`: the environment variable beats target variables and the default. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
2. Any two of: prefix the name with `[dev <short_name>]`, add a `dev` tag, pause schedules and triggers, enable concurrent runs. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
3. Per target (`targets.<name>.presets`), as in the labs; the configuration reference also lists a top-level `presets` mapping. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings) [Configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
4. It deploys to a different `root_path`, so it is a new deployment next to the old one. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
5. `databricks bundle plan`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Official sources

- https://docs.databricks.com/aws/en/dev-tools/bundles/
- https://docs.databricks.com/aws/en/dev-tools/bundles/settings
- https://docs.databricks.com/aws/en/dev-tools/bundles/reference
- https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes
- https://docs.databricks.com/aws/en/dev-tools/bundles/variables
- https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples
- https://docs.databricks.com/aws/en/dev-tools/bundles/templates
- https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial
- https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks
- https://docs.databricks.com/aws/en/dev-tools/bundles/direct
- https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
- https://docs.databricks.com/aws/en/jobs/run-serverless-jobs
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
