<!-- slide title | eyebrow: 09 - DABs -->
# Your first bundle, <span class="accent">before the coffee gets cold</span>

From a folder of YAML to a job running in dev and in prod, with a handful of commands.

Note: Pilot module, about 50 minutes. Cast: Sara, junior data engineer at DataDevilAngel (fictional), and Gigi, the legacy script nobody dares touch. Everything in the lab is synthetic and every CLI command carries a profile placeholder. Product name: Declarative Automation Bundles, formerly Databricks Asset Bundles. We keep saying DABs.

<!-- slide dark | eyebrow: The Return - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_II -->
<p class="canto-verse">O muse, o alto ingegno, or m’aiutate;<br>o mente che scrivesti ciò ch’io vidi,<br>qui si parrà la tua nobilitate.</p>

<small>Dante, Inferno II, 7-9</small>

**Remake:** Sei il file che ricorda ciò che a mano<br>facevo, e lo ripeti sempre uguale,<br>e prima di lanciare mostri il piano.

<small>*Gloss (ours): You are the file that remembers what I used to do by hand, you repeat it always the same, and before launching you show the plan.*</small>

Rubedo, the reddening: your first bundle, the Work written down.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Sara's mission

<p class="mission">DataDevilAngel wants the nightly orders job in a second workspace by Friday. Sara built it by clicking in the UI. Gigi, the old script, only runs on her laptop.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Today
Screenshots, hand-made copies, "who changed this job?"
</div>
<div class="card" markdown="1">
#### 🍕 Goal
Job and code in Git. One command to deploy. Same recipe in dev and prod.
</div>
</div>

<div class="joke" markdown="1">
Gigi has been "temporarily" in production since before Sara was hired.
</div>

Note: Ask who has recreated a job by hand twice. A bundle makes the project (code plus config) a folder you can review, version and deploy again. It does not fix bad code, it makes deployments repeatable.

<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## What is a bundle?

<div class="flow" markdown="1">
<span class="step">Git folder</span><span class="arrow">→</span><span class="step">databricks.yml</span><span class="arrow">→</span><span class="step gold">CLI deploy</span><span class="arrow">→</span><span class="step">Workspace</span>
</div>

- "An end-to-end definition of a project", written as YAML next to your code.
- The Databricks CLI validates, deploys and runs it.
- Formerly called Databricks Asset Bundles. CLI v0.218.0 or above is the docs minimum.

<div class="callout tip" markdown="1">
Mental model: Git holds the truth, `deploy` makes the workspace match it.
</div>

Note: The docs state v0.218.0 as the minimum. docs/FACTS.md notes the latest release seen was v1.32.0 on 2026-12-22. Tell people to install a recent one.

<!-- slide light | eyebrow: 03 - Anatomy | src: https://docs.databricks.com/aws/en/dev-tools/bundles/settings -->
## One file at the root: databricks.yml

<div class="terminal" markdown="1">
lab/

├─ databricks.yml        ← the entry point (exactly one)

├─ resources/generate_job.yml

└─ src/generate_data.py
</div>

```yaml
bundle:
  name: dabs_101_lab        # required
include:
  - resources/*.yml         # more YAML, merged in
variables:                  # change per target
  catalog: {default: workspace}
targets:                    # where it deploys
  dev: {mode: development, default: true}
```

Also top-level: `resources`, `workspace`, `permissions`, `artifacts`, `sync`, `scripts`, `run_as`.

Note: A bundle has one and only one databricks.yml at the project root. In the docs' minimal example only `bundle` with a name is needed. Walk the lab file top to bottom.

<!-- slide light | eyebrow: 04 - Anatomy | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples, https://docs.databricks.com/aws/en/jobs/run-serverless-jobs -->
## Resources: the job lives in its own file

```yaml
resources:
  jobs:
    generate_data:
      name: dabs101_generate_data
      tasks:
        - task_key: generate
          spark_python_task:
            python_file: ../src/generate_data.py
          environment_key: default
      environments:
        - environment_key: default
          spec:
            environment_version: "2"
```

<div class="callout tip" markdown="1">
Serverless Python task: it needs an `environment_key`, and the docs advise picking the environment version explicitly.
</div>

Note: `include` pulls this file in. Paths are relative to the YAML file, hence ../src. "2" is the value in the docs example; check the serverless docs for current versions before copying it into real projects.

<!-- slide light | eyebrow: 05 - Targets | src: https://docs.databricks.com/aws/en/dev-tools/bundles/settings, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Targets: same recipe, two kitchens

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧪 dev
`mode: development`, `default: true`. Sara's test kitchen.
</div>
<div class="card" markdown="1">
#### 🍕 prod
`mode: production`. Stricter checks, an identity and permissions.
</div>
</div>

- Only one target can be `default: true`. Pick one with `-t dev`; without it, `deploy` uses the default.
- `presets` are set per target (`targets.<name>.presets`). The configuration reference also lists a top-level `presets` mapping.

Note: Targets can also override variables, workspace settings and resources. The default-target rule is in the deploy section of the CLI commands page.

<!-- slide light | eyebrow: 06 - Modes | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Development vs production mode

| `development` | `production` |
|---|---|
| Prefixes names with `[dev <short_name>]`, adds a `dev` tag | Checks the Git branch matches the target |
| Pipelines get `development: true` | Pipelines must be `development: false` |
| Pauses schedules and triggers | No service principal as `run_as`? Then `run_as` and `permissions` must be specified |
| Concurrent runs on, deployment lock off | No cluster override |

Set both `mode` and `presets`? Presets win over the mode, and a single resource's own setting wins over presets.

<div class="joke" markdown="1">
Dev mode is the "taste it before you serve it" button.
</div>

Note: These are the behaviours listed on the deployment modes page. Some can be customised with presets such as name_prefix, trigger_pause_status, jobs_max_concurrent_runs. The docs recommend service principals for run_as; our lab uses your own user to keep it simple.

<!-- slide light | eyebrow: 07 - Variables | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Variables: one knob, many places

```yaml
variables:
  env_prefix: {default: dev_}
targets:
  prod:
    variables: {env_prefix: ""}   # used as ${var.env_prefix}sandbox_m09
```

Who wins, strongest first:

<div class="flow" markdown="1">
<span class="step gold">--var</span><span class="arrow">›</span><span class="step">BUNDLE_VAR_x</span><span class="arrow">›</span><span class="step">variable-overrides.json</span><span class="arrow">›</span><span class="step">target variables</span><span class="arrow">›</span><span class="step">default</span>
</div>

Note: Variables are resolved at deploy time. A job run uses job parameters instead, and the page advises using the same method for deploy and run. Lookups (resolve an object by name) exist but belong to module 10. The override file path is .databricks/bundle/<target>/variable-overrides.json.

<!-- slide light | eyebrow: 08 - Substitutions | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Substitutions and where files land

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔤 Built-in values
`${bundle.name}` `${bundle.target}` `${workspace.current_user.userName}` `${workspace.current_user.short_name}` `${workspace.file_path}` `${workspace.root_path}` `${resources.jobs.<name>.id}`
</div>
<div class="card" markdown="1">
#### 📁 Default root_path
<span class="mono">~/.bundle/${bundle.name}/${bundle.target}</span>
The docs call it the bundle's identity.
</div>
</div>

<div class="callout warn" markdown="1">
Change the bundle name or the target and you get a different deployment, not an update.
</div>

Note: In the workspace UI the tutorial shows the folder as Users > you > .bundle > project > dev > files. Source files sit in the files folder.

<!-- slide light | eyebrow: 09 - Lifecycle | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/direct -->
## The lifecycle, in one line

<div class="flow" markdown="1">
<span class="step">init</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step gold">deploy</span><span class="arrow">→</span><span class="step">run</span><span class="arrow">→</span><span class="step">summary</span><span class="arrow">→</span><span class="step">destroy</span>
</div>

- `plan`: show the deployment plan, change nothing.
- `generate`: write bundle config for an existing job, pipeline, dashboard, app or Genie space.
- `init` templates: `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs`.

Note: `plan` and `generate` are on the bundle commands page with no preview label in the part we read. `--plan` and `--select` on deploy are direct engine only. The old Terraform engine is gone from CLI 1.20.0 (per the direct engine page), so tutorials with Terraform state are stale.

<!-- slide dark | eyebrow: 10 - Watch it happen 1 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: validate first

<div class="terminal" markdown="1">
$ cd modules/09-dabs-101/lab

$ databricks bundle validate -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
Name: dabs_101_lab · Target: dev · ...

*Validation OK!*   (wording varies by CLI version)
</div>
{: .fragment }

<div class="joke" markdown="1">
Better a red check at 3 p.m. than a red alert at 3 a.m.
</div>
{: .fragment }

Note: validate checks that the configuration is syntactically correct and warns about properties not found in the schema. Run `bundle init` once live to show the template prompts, then switch to the lab folder. Click through the fragments.

<!-- slide dark | eyebrow: 11 - Watch it happen 2 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial -->
## Live: deploy and run in dev

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run generate_data -t dev --profile <your-profile>

Run URL: https://&lt;workspace&gt;/...   (the job is named [dev &lt;you&gt;] dabs101_generate_data)
</div>
{: .fragment }

<div class="terminal" markdown="1">
task log: Wrote 1000 synthetic rows to &lt;catalog&gt;.dev_sandbox_m09.orders
</div>
{: .fragment }

Note: The tutorial says to copy the Run URL printed by the CLI; we do not claim the CLI streams task output, so open the run in the workspace for the log. Catalog not main? Add --var="catalog=<your-catalog>" to each command. Output shown is illustrative, not captured from a real run.

<!-- slide dark | eyebrow: 12 - Watch it happen 3 | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: prod, then clean up

<div class="terminal" markdown="1">
$ databricks bundle deploy -t prod --profile <your-profile>

$ databricks bundle run generate_data -t prod --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle destroy -t prod --profile <your-profile>

(asks for confirmation; --auto-approve skips it)
</div>
{: .fragment }

- Prod: no `[dev ...]` prefix, schema `sandbox_m09`, 5000 rows.
- `destroy` permanently deletes previously deployed jobs, pipelines, other resources and artifacts. Tables are your cleanup (the docs do not say).
{: .fragment }

Note: Without a service principal, production mode validates run_as and permissions, which is why the lab declares them. Run destroy for dev as well. Drop the two schemas by hand in SQL (README step 12).

<!-- slide light | eyebrow: 13 - Pitfalls | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🎯 Wrong target
Forgot `-t`, deployed to the default. Now she checks `summary` before `destroy`.
</div>
<div class="card" markdown="1">
#### 🔀 Variables differ
Deploy and run used different methods. Use the same for both.
</div>
<div class="card" markdown="1">
#### 🏷️ Renamed bundle
New name or target means a new deployment under a new path.
</div>
<div class="card" markdown="1">
#### 🔑 Secrets in YAML
Hosts and tokens stay out of Git: use `--profile`.
</div>
</div>

<div class="callout danger" markdown="1">
Hand edits in the UI are a habit to avoid: the YAML is the source of truth, so change it there. (Our advice, not a documented guarantee.)
</div>

<div class="joke" markdown="1">
Moral: the underworld is hot, the prod target is hotter.
</div>

Note: Three cards map to documented behaviour: the default target rule, variable handling, root_path identity. The secrets card is an Academy rule, not a docs rule (the settings page recommends the `host` mapping for portability). Old tutorials also still say Databricks Asset Bundles and Terraform.

<!-- slide dark | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Mini quiz

1. A `--var` flag and a target-level `variables` value disagree. Who wins?
2. Which mode pauses schedules and triggers?
3. Where can `presets` be set?

Note: Answers on the next slide. Let people argue for a minute first.

<!-- slide light | eyebrow: 15 - Answers | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/settings, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Answers

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
The `--var` flag: it is first in the precedence list.
</div>
<div class="card" markdown="1">
#### 2
`development`.
</div>
<div class="card" markdown="1">
#### 3
Per target (`targets.<name>.presets`); the reference also lists a top-level `presets`.
</div>
</div>

Five more questions are on the theory page.

Note: The theory page has the full 5-question quiz with answers.

<!-- slide dark | eyebrow: 16 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Bundle Builder
- You can read a `databricks.yml` and name its main parts.
- You can deploy, run and destroy a small job on a dev and a prod target.
- You can drive differences between targets with variables.
- Next: lab README, the theory page, then module 10 (resources, presets) and 11 (CI/CD). Gigi sends his regards.
</div>

Note: Same outcomes as module.yml. Point people to the lab folder and the theory page.
