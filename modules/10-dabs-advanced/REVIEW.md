# Review: 10-dabs-advanced

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Method: every URL in `sources.yml`, in slide `src:` and in theory links was re-read live from its official `.md` source on docs.databricks.com, including the full resources page (schema, volume, job environments, lifecycle sections), the configuration reference, the direct engine, templates, Python, overrides, permissions and bundle commands pages; plus local CLI v1.14.0 (`databricks bundle schema`, help, `python scripts/validate_bundles.py`, which passes for this lab). Nothing was run against a workspace.
- **Lab not executed.** No profile or workspace was available. The custom template and `generate`/`bind` steps were read, not run.
- Result: status `verified`, `lab_tested: false`. Read the UNVERIFIED list: step 8 of the lab depends on one of them.

## Counts

| | |
|---|---|
| Claims checked (31 `sources.yml` entries, including 5 added, plus slide/theory/lab statements without an entry) | 44 |
| Confirmed unchanged | 34 |
| Corrected | 9 |
| Removed | 1 |

## Corrections (before -> after)

1. **"Presets live inside a target" (wrong)**, slide 6 note, EN and IT. The reference has a top-level `presets` mapping. After: examples set presets under a target; the reference also lists a top-level `presets`.
2. **Schema and volume keys "UNVERIFIED in prose".** The sections can be read on the resources page. Names confirmed; the page does not mark required keys, so "required" is attributed to the CLI JSON schema (schema: `name`, `catalog_name`; volume: `name`, `catalog_name`, `schema_name`). Slide 3 note, theory, README note. Source link changed from the reference to the resources page.
3. **Omission: volumes are NOT prefixed in dev mode** (resources page, volume section). Only schemas were mentioned. Added to slide 6 note, theory (two bullets), lab README step 6. The page also says the schema owner is always the deployment user and `run_as` is ignored for schemas (theory).
4. **`bind` without a target.** Slide 7, README step 12 and theory showed `bundle deployment bind <key> <id> --profile ...`. The docs: "The bind command should be used with the --target flag". Added `-t dev`.
5. **destroy scope.** Slide 12 note, theory cleanup bullet, README step 14: the docs say jobs, pipelines, other resources and artifacts are permanently deleted; schemas, volumes and tables are not named. Previously "docs do not say what destroy does to schemas, volumes". Still UNVERIFIED for those three, now stated precisely.
6. **Production mode** README step 11: the `run_as`/`permissions` check applies when `run_as` is not a service principal.
7. **Literal `Deployment complete!`** (README step 6) was not found on any page read: replaced with "the CLI reports that the deployment finished".
8. **`lifecycle.prevent_destroy`** was marked `removed` ("CLI schema only"). The resources page documents it; `sources.yml` entry now `confirmed` and mentioned once in the cleanup bullet.
9. **`bundle deployment migrate`** (slide 10): added "optional on 1.14+, deploy migrates automatically" (migrate section). `bundle plan` advice labelled "Academy advice".

Removed: the literal `Deployment complete!` (item 7).

Added to lab README notes: `--profile` without `--target` note from the commands page (the lab passes both); `environment_version: "2"` is the docs example, with a link to the Environment versions page (the page marks `environment_version` as Required).

## Checked and confirmed (no change)

44 resource types in the table (counted: 44) and plural YAML keys; Beta/Public Preview labels exist on some fields; lookup types, error on missing or duplicate name, `type: complex` the only valid value; precedence order; resource reference form `${resources.<type>.<key>.<field>}`; `include` globs relative to the declaring file, everything except databricks.yml must be listed; override joins (task_key, job_cluster_key, label, artifacts) and "target wins"; presets list, `trigger_pause_status` always PAUSED in dev, tags not for schemas; `skip_name_prefix_for_schema` (0.255.0); `generate` subcommands and job flags, only notebook tasks; twin-resource warning; bind ID formats and "all resource types"; `plan -o json` and `deploy --plan` (direct only); init templates incl. `default-python` needs uv; custom template layout (matches the docs tree), schema fields, helpers, `--template-dir`; Python bundles (package, CLI 0.275.0, `python:` section, `pydabs`, no status label on the page); direct engine (0.279.0, 1.3.0 default for new bundles, 1.14 auto-migrate, 1.20.0 removal, config beats env var, "up to 40% faster", removed fields revert to default, pin 1.19 for Terraform). `bundle plan` minimum version is not on the page (README says recent release). Jokes and story lines carry no technical claim. IT matches EN line for line.

## Remaining UNVERIFIED (taught as "check the docs", not as fact)

- **Lab step 7 to 8 risk:** whether `${resources.schemas.orders_schema.name}` resolves to the dev-prefixed schema name. The direct engine page says references to fields present in the local config are resolved from the local config; whether the dev prefix is already applied to that field at resolution time is not stated. If it is not, the job parameters point at a schema that does not exist. The README already says to check and report.
- What `destroy` does to schemas, volumes and tables (docs silent on these three).
- The format of the dev prefix for schemas (volume note writes `dev_${workspace.current_user.short_name}`; not stated for schemas).
- Merge order when the same resource is defined in two included files (docs silent; module says keep one home per resource).
- GA/Preview status of Python bundles and of the direct engine (pages show no label; module says so).
- Whether top-level `permissions` (CAN_VIEW) is harmless for schema and volume resources (docs: "supported resources").
- Whether a complex variable is accepted for `environments[].spec` at deploy time (CLI schema accepts it; not run).
- Whether the serverless job can write `/Volumes/...` with plain `open()` as the script does (not run).
- `bundle init` on the custom template (author reported an authentication prompt; not run here).
- Free Edition; passing both `-t` and `--profile`; exact output wording.
