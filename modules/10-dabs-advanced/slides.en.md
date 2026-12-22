<!-- slide title | eyebrow: 10 - DABs advanced -->
# One bundle, <span class="accent">many resources</span>

Schema, volume and job in one folder, plus the tools to adopt what already exists.

Note: About 60 minutes. Cast: Sara, junior data engineer at DataDevilAngel (fictional), and Gigi, the legacy script. Builds on module 09. Everything in the lab is synthetic and every CLI command carries a profile placeholder. Product name: Declarative Automation Bundles, formerly Databricks Asset Bundles. Facts were read from the live docs on 2026-12-22; see sources.yml for anything marked UNVERIFIED.

<!-- slide dark | eyebrow: The Return - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_XXXIII -->
<p class="canto-verse">Nel suo profondo vidi che s’interna,<br>legato con amore in un volume,<br>ciò che per l’universo si squaderna:</p>

<small>Dante, Paradiso XXXIII, 85-87</small>

**Remake:** Schema e volume, un bundle li governa;<br>il job vi scrive; i nomi son rimandi,<br>e per Sara più nulla si squaderna.

<small>*Gloss (ours): One bundle governs schema and volume; the job writes there; the names are references; and for Sara nothing comes loose and scatters any more.*</small>

Rubedo, the reddening: advanced bundles, one bundle with many resources.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Sara's mission

<p class="mission">The orders project now needs a schema, a landing volume and a two-step job. Worse, Sara's old job already lives in the workspace. If she deploys carelessly she gets twins.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Today
A schema made by hand, a job made by hand, a volume nobody remembers making.
</div>
<div class="card" markdown="1">
#### 😇 Goal
All of it in one bundle, in small files, with the existing job adopted instead of copied.
</div>
</div>

<div class="joke" markdown="1">
Two identical jobs is not redundancy. It is a family argument at 3 a.m.
</div>

Note: Ask who has ever found two jobs with the same name. The module has two halves: how to describe many resources well, and how to bring existing ones under management.

<!-- slide light | eyebrow: 02 - Resource types | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Many kinds of resource, one `resources` mapping

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ⚙️ Compute and work
`jobs`, `pipelines`, `clusters`, `sql_warehouses`
</div>
<div class="card" markdown="1">
#### 🗄️ Unity Catalog
`schemas`, `volumes`, `catalogs`, `registered_models`
</div>
<div class="card" markdown="1">
#### 📊 Apps and AI/BI
`dashboards`, `apps`, `genie_spaces`
</div>
</div>

- The docs table lists 44 resource types, and the YAML keys are plural.
- Some fields carry Beta or Preview labels. Read the label of the field you use.
- `databricks bundle validate` warns about unknown resource properties.

Note: Say the number only as "the table today": it changes. Names above are YAML keys from the table (the table itself uses singular names). The docs list genie_agents next to genie_spaces: check which one before you write a Genie lab. No label claim is made here for dashboards, apps or Genie.

<!-- slide light | eyebrow: 03 - Schema, volume, job | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Resources can point at each other

```yaml
resources:
  schemas:
    orders_schema:
      name: ${var.schema_name}
      catalog_name: ${var.catalog}
  volumes:
    landing:
      name: landing
      catalog_name: ${var.catalog}
      schema_name: ${resources.schemas.orders_schema.name}
```

<div class="flow" markdown="1">
<span class="step">schema</span><span class="arrow">→</span><span class="step">volume</span><span class="arrow">→</span><span class="step gold">job writes files</span>
</div>

<div class="callout tip" markdown="1">
Form: `${resources.<type>.<key>.<field>}`. Retype a name once, and sooner or later it drifts.
</div>

Note: Property names for schema and volume are in the schema and volume sections of the resources page; which are required comes from the CLI's JSON schema (v1.14.0 here), not from that page. Both accept grants. In the lab each resource sits in its own file under resources/ and `include` pulls them in.

<!-- slide light | eyebrow: 04 - Variables | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Complex variables and lookups

```yaml
variables:
  env_spec:
    type: complex          # the only valid type value
    default: {environment_version: "2"}
  my_warehouse:
    lookup:
      warehouse: "Shared Halo Warehouse"   # name to id
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧱 Complex
A whole mapping in one variable. Use it as `${var.env_spec}`.
</div>
<div class="card" markdown="1">
#### 🔎 Lookup
Give a name, get the id at deploy time. A missing or duplicate name is an error.
</div>
</div>

Note: Lookup object types in the docs: alert, cluster_policy, cluster, dashboard, instance_pool, job, metastore, notification_destination, pipeline, query, service_principal, warehouse. Note `warehouse`, not `sql_warehouse`. Variables are deployment-time. Precedence from module 09 still holds: --var, BUNDLE_VAR_, variable-overrides.json, target variables, default. The lookup name above is invented for the slide; the lab does not use a lookup because it needs an existing object.

<!-- slide light | eyebrow: 05 - Include and overrides | src: https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Small files in, target tweaks on top

<div class="terminal" markdown="1">
lab/

├─ databricks.yml            ← include: resources/*.yml

├─ resources/schema.yml

├─ resources/volume.yml

└─ resources/job.yml
</div>

```yaml
targets:
  prod:
    resources:
      jobs:
        orders_pipeline:
          tasks:
            - task_key: generate    # same key = same task
              timeout_seconds: 900
```

Joined by key: tasks by `task_key`, job clusters by `job_cluster_key`, pipeline clusters by `label`. On a clash the target wins.

Note: include globs are relative to the file that declares them, and everything except databricks.yml must be listed in include. The docs do not state a merge order between several included files, so we do not teach one: keep each resource in exactly one file. Other lists (libraries, permissions) have no documented merge rule on the override page.

<!-- slide light | eyebrow: 06 - Modes and presets | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Presets: fine-tune the mode

```yaml
targets:
  dev:
    mode: development
    presets:
      jobs_max_concurrent_runs: 1
      tags: {team: datadevilangel}
```

| Preset | What it sets |
|---|---|
| `name_prefix` | prefix for resource names |
| `jobs_max_concurrent_runs` | max concurrent job runs |
| `trigger_pause_status` | `PAUSED` or `UNPAUSED` |
| `pipelines_development` | pipeline development flag |
| `tags` | tags (jobs, experiments; not schemas) |

<div class="callout tip" markdown="1">
Order of power: resource setting, then preset, then mode default.
</div>

Note: Also in the reference: artifacts_dynamic_version, and source_linked_deployment (deprecated, use workspace.sync_mode). In development mode trigger_pause_status is always PAUSED. In dev mode the name prefix also lands on Unity Catalog schema names; experimental.skip_name_prefix_for_schema (CLI 0.255.0) skips that. The examples here set presets under a target; the reference also lists a top-level `presets`. The resources page says volumes are not prefixed in dev mode.

<!-- slide light | eyebrow: 07 - Adopt what exists | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Adopt, do not duplicate: generate, then bind

<div class="flow" markdown="1">
<span class="step">generate job</span><span class="arrow">→</span><span class="step">review YAML</span><span class="arrow">→</span><span class="step gold">deployment bind</span><span class="arrow">→</span><span class="step">deploy</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle generate job --existing-job-id 123456 --profile <your-profile>

$ databricks bundle deployment bind orders_pipeline 123456 -t dev --profile <your-profile>
</div>

- `generate` writes the YAML (and notebooks) for an existing job. Only notebook-task jobs are supported. It also exists for pipelines, dashboards, apps and Genie spaces.
- Config for an existing resource, deployed without bind, creates a new resource.

Note: `generate job --bind` does both in one step. Bind IDs: job numeric, pipeline UUID, schema catalog.schema, volume catalog.schema.volume. The docs say bind is supported for all resource types. `unbind KEY` undoes it. The docs say to use bind with the target flag. 123456 is a made-up id. Not executed in the lab (needs a hand-made job).

<!-- slide light | eyebrow: 08 - Templates | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
## Your own template for the next bundle

<div class="terminal" markdown="1">
my_template/

├─ databricks_template_schema.json   ← questions

└─ template/

&nbsp;&nbsp;&nbsp;└─ {{.project_name}}/databricks.yml.tmpl
</div>

```json
{"properties": {"project_name": {"type": "string",
   "default": "angel_bundle", "order": 1}}}
```

- Files use Go `text/template` syntax, such as `{{.project_name}}`.
- Use it: `databricks bundle init <path-or-git-url>`; `--template-dir` if the schema file is not at the repo root.

<div class="joke" markdown="1">
A template is a sacred scroll. Someone still has to read it aloud.
</div>

Note: Built-in templates: default-minimal, default-python (needs uv), default-scala, default-sql, dbt-sql, mlops-stacks, pydabs. The schema file also supports welcome_message, success_message, enum, pattern, min_databricks_cli_version and helpers like {{user_name}}. In our author environment `bundle init` asked for workspace authentication, so the lab template is not executed here.

<!-- slide light | eyebrow: 09 - Python bundles | src: https://docs.databricks.com/aws/en/dev-tools/bundles/python/ -->
## Python bundles: resources as code

```yaml
python:
  venv_path: .venv
  resources:
    - 'resources:load_resources'
```

```python
def load_resources(bundle: Bundle) -> Resources:
    return load_resources_from_current_package_module()
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📦 Needs
Package `databricks-bundles` and CLI 0.275.0 or above.
</div>
<div class="card" markdown="1">
#### 🧪 Start
`databricks bundle init pydabs`
</div>
</div>

Note: The page shows no Beta, Preview or GA label, so we do not state one. Use cases on the page: build resources in a loop, and mutators that change resources before deploy (an error in a mutator aborts the deployment). Reference docs are linked from that page. Not executed in the lab.

<!-- slide light | eyebrow: 10 - Direct engine | src: https://docs.databricks.com/aws/en/dev-tools/bundles/direct -->
## The direct deployment engine

<div class="flow" markdown="1">
<span class="step">0.279.0+</span><span class="arrow">→</span><span class="step">1.3.0+ new bundles</span><span class="arrow">→</span><span class="step">1.14+ auto-migrate</span><span class="arrow">→</span><span class="step gold">1.20.0 no Terraform</span>
</div>

- Docs claim "up to 40% faster", and add `bundle plan -o json` with `bundle deploy --plan`.
- Select: `bundle.engine: direct` or `DATABRICKS_BUNDLE_ENGINE`. The config wins over the env var.
- Moving an old bundle: `databricks bundle deployment migrate` (optional on 1.14+, deploy migrates automatically), then check with `bundle plan`.

<div class="callout warn" markdown="1">
Old tutorials mention Terraform state. On current CLIs it is gone.
</div>

Note: Under direct, removed fields revert to the resource default, while Terraform kept the old value. Pin CLI 1.19 only if you must keep Terraform. Whether the docs call direct GA or Preview: not stated on the page, so we do not say.

<!-- slide dark | eyebrow: 11 - Watch it happen 1 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: validate, plan, deploy

<div class="terminal" markdown="1">
$ cd modules/10-dabs-advanced/lab

$ databricks bundle validate -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle plan -t dev --profile <your-profile>

create jobs.orders_pipeline  (and schemas, volumes)
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>
</div>
{: .fragment }

Note: Plan output format in the docs is `create jobs.my_bundle_job`; the exact lines for schema and volume may differ by CLI version. Illustrative output, not captured from a real run. Add --var="catalog=<your-catalog>" if your catalog is not main.

<!-- slide dark | eyebrow: 12 - Watch it happen 2 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: run, look, clean up

<div class="terminal" markdown="1">
$ databricks bundle run orders_pipeline -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle summary -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle destroy -t dev --profile <your-profile>
</div>
{: .fragment }

- Two tasks run in order: generate (CSV into the volume and a table), then summarise.
- Check in Catalog Explorer which schema name was really created.
{: .fragment }

Note: The prefix rule in dev mode touches schema names, so look at the real name before you query. The destroy docs say jobs, pipelines, other resources and artifacts are deleted; they do not name schemas or volumes or say what happens to tables the job wrote: check Catalog Explorer and drop the lab schema yourself if it remains (lab README).

<!-- slide light | eyebrow: 13 - Pitfalls | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/reference, https://docs.databricks.com/aws/en/dev-tools/bundles/direct -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 👯 Twin job
Deployed config for an existing job without bind. A new job appeared next to the old one.
</div>
<div class="card" markdown="1">
#### 🏷️ Prefixed schema
Dev mode prefixes schema names too. A hard-coded name pointed at nothing.
</div>
<div class="card" markdown="1">
#### 🗂️ Two files, one job
Same resource in two included files. Which wins is not documented, so keep one home per resource.
</div>
<div class="card" markdown="1">
#### 📜 Old tutorial
It said Terraform. The CLI is past that.
</div>
</div>

<div class="callout danger" markdown="1">
Before `destroy`: run `summary` and read the target name aloud. (Our habit, not a documented rule.)
</div>

<div class="joke" markdown="1">
Moral: bind first, deploy second, apologise never.
</div>

Note: Map to docs: the twin-resource warning is on the bundle commands page; the schema prefix is the skip_name_prefix_for_schema entry; the engine facts are on the direct page. The merge-order point is a gap in the docs, not a documented behaviour.

<!-- slide dark | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Mini quiz

1. What is the only valid value of a variable's `type`?
2. Which command links a bundle resource to an existing workspace resource?
3. Two tasks, one top-level and one in a target, share a `task_key`. What happens on a clash?

Note: Answers on the next slide. Five more questions are on the theory page.

<!-- slide light | eyebrow: 15 - Answers | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override -->
## Answers

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`complex`.
</div>
<div class="card" markdown="1">
#### 2
`databricks bundle deployment bind KEY RESOURCE_ID`.
</div>
<div class="card" markdown="1">
#### 3
They are joined into one task, and the target's value wins.
</div>
</div>

Note: Full quiz with answers is on the theory page.

<!-- slide dark | eyebrow: 16 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Bundle Architect
- You can declare a schema, a volume and a job in separate files and link them by reference.
- You can adopt an existing job with generate and bind, and say which value wins.
- You can explain templates, Python bundles and the direct engine, with their documented requirements.
- Next: lab README and the theory page, then module 11 (CI/CD). Gigi has been bound, willingly.
</div>

Note: Same outcomes as module.yml. Point people to the lab folder and the theory page.
