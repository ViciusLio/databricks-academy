<!-- slide title | eyebrow: 00 - Welcome -->
# Your first bundle, before the <span class="accent">coffee gets cold</span>

Sign up, install the CLI, log in with OAuth, deploy a hello job. About 45 minutes.

Note: Who it is for: data and AI engineers going from zero to deploying real pipelines, and data and AI products, with bundles. Today is setup day.

<!-- slide dark | eyebrow: Prologue - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_I -->
<p class="canto-verse">Nel mezzo del cammin di nostra vita<br>mi ritrovai per una selva oscura,<br>ché la diritta via era smarrita.</p>

<small>Dante, Inferno I, 1-3</small>

**Remake:** Tra login e profili, selva oscura;<br>poi validate, deploy: il job di prova;<br>e con destroy, pulita è la radura.

<small>*Gloss (ours): Among logins and profiles, a dark wood; then validate, deploy, the test job; and with destroy, the clearing is clean.*</small>

Prima materia: setup, workspace, CLI and profiles.

<!-- slide light | eyebrow: 01 - How it works | src: https://docs.databricks.com/aws/en/getting-started/, https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## How the Academy works

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Slides
One idea per slide, real scenarios.
</div>
<div class="card" markdown="1">
#### Theory
Best practices, pitfalls, a 5-question quiz.
</div>
<div class="card" markdown="1">
#### Lab
A small bundle you deploy yourself. Synthetic data only.
</div>
</div>

- Modules are independent pieces. Pick a path or jump in.
- Every fact links to the official docs. When the docs are silent, we say so.

Note: Other people's content, including AI-written notebooks, is a hypothesis. The docs, read live, are the reference.

<!-- slide dark | eyebrow: 02 - Mission | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Sara's mission

<p class="mission">Sara is the new junior data engineer at DataDevilAngel. Her lead says: "Deploy a job so I can see your setup works." By lunch. Without clicking through the UI.</p>

<div class="flow" markdown="1">
<span class="step">Workspace</span><span class="arrow">→</span><span class="step">CLI</span><span class="arrow">→</span><span class="step">Login</span><span class="arrow">→</span><span class="step gold">Hello job</span>
</div>

<div class="joke" markdown="1">
Day one goal: ship something small. Even angels start with a hello world.
</div>

Note: Hook. Ask: who has recreated a job by hand in two environments? A bundle is a folder of files that describes the job, so the same files give the same result in dev and prod.

<!-- slide light | eyebrow: 03 - Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Databricks Free Edition

- A no-cost version of Databricks for students, educators and hobbyists.
- It replaced Community Edition, retired in 2025.
- Serverless compute only. Custom compute configurations are not supported.
- Good for learning. Not for client work.

<div class="callout tip" markdown="1">
You can also use a workspace your company gives you. The CLI steps are in the install and authentication docs.
</div>

Note: Free Edition is the default path for learners without a company workspace.

<!-- slide light | eyebrow: 04 - Free Edition limits | src: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations, https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition -->
## Read the small print once

| Topic | What the docs say |
|---|---|
| Use | Non-commercial only |
| Data | "Databricks reserves the right to train on your data" |
| Jobs | Max 5 concurrent job tasks per account |
| SQL | One SQL warehouse, 2X-Small |
| Quota | Over quota: compute off for the rest of the day, data kept |
| Inactivity | Inactive accounts may be deleted |

<div class="callout warn" markdown="1">
That is why this Academy uses synthetic data only. Never load anything real.
</div>

Note: The docs give no number for the daily quota. Do not invent one.

<!-- slide light | eyebrow: 05 - Sign up | src: https://docs.databricks.com/aws/en/getting-started/free-edition, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Sign up in three steps

1. Open the Free Edition signup page linked from the docs page.
2. Choose a sign-in method: email one-time code, Google or Microsoft.
3. Databricks creates a new workspace for you.

Then open the workspace in the browser and copy its **URL** (host). You need it for the CLI.

<div class="callout tip" markdown="1">
Do the signup from the docs page, not from a search ad. Check the address bar says databricks.com.
</div>

Note: The signup URL changes over time, so we link the docs page, which links the form.

<!-- slide light | eyebrow: 06 - Install the CLI | src: https://docs.databricks.com/aws/en/dev-tools/cli/install, https://docs.databricks.com/aws/en/dev-tools/bundles/, https://github.com/databricks/cli/releases -->
## Install the Databricks CLI

| System | Command |
|---|---|
| Windows | `winget install Databricks.DatabricksCLI` |
| macOS | `brew tap databricks/tap`, `brew trust databricks/tap`, then `brew install databricks` |
| Linux / WSL | `curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh \| sh` |

Restart the terminal, then check:

```
databricks -v
```


<div class="callout warn" markdown="1">
Docs: install "version 0.205 or above", bundles "v0.218.0 or above". The CLI is on the 1.x line and releases are frequent, so never hard-code a version. Some pages show old numbers: if a command is missing, upgrade.
</div>

Note: Homebrew 6.0.0 and later also needs `brew trust databricks/tap` per the docs. Chocolatey exists but is marked Experimental. The install page says the first login may offer to install AI tools for coding agents; it can be disabled, see the page.

<!-- slide light | eyebrow: 07 - Authentication | src: https://docs.databricks.com/aws/en/dev-tools/auth/, https://docs.databricks.com/aws/en/dev-tools/cli/authentication -->
## Log in with OAuth, not tokens

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### OAuth U2M
You, in the browser. This is what we use today.
</div>
<div class="card" markdown="1">
#### OAuth M2M
Service principals. Module 11.
</div>
<div class="card" markdown="1">
#### PAT (legacy)
Docs recommend OAuth instead.
</div>
</div>

Note: Free Edition has no account console, so service principal setup is not something we promise there.

<!-- slide light | eyebrow: 08 - First login | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles -->
## Your first login, with a named profile

```
databricks auth login --host <workspace-url> --profile <your-profile>
```

- The CLI guides you through a browser login.
- It saves a **profile** in `.databrickscfg` in your home folder: host and name only. By default (CLI 1.0.0 and later) the token goes to the OS secure storage.
- OAuth tokens expire after one hour. Run the login again when asked.

<div class="callout warn" markdown="1">
Never open, paste or commit that file. This course never reads it.
</div>

Note: The docs say you can accept the suggested profile name or type your own.

<!-- slide light | eyebrow: 09 - Profiles | src: https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles, https://docs.databricks.com/aws/en/dev-tools/auth/env-vars -->
## Profiles: one name per workspace

<div class="terminal" markdown="1">
$ databricks auth profiles

$ databricks bundle validate --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏷️ No profile
The CLI uses `DEFAULT`.
</div>
<div class="card" markdown="1">
#### 🎯 Pick one
`--profile` per command, or `DATABRICKS_CONFIG_PROFILE`.
</div>
</div>

<div class="joke" markdown="1">
Habit: always type `--profile`. Your future self will thank you.
</div>

Note: The docs do not state precedence between --profile and the env var. Do not teach one.

<!-- slide light | eyebrow: 10 - Bundles in 60 seconds | src: https://docs.databricks.com/aws/en/dev-tools/bundles/, https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks -->
## A bundle in 60 seconds

<div class="flow" markdown="1">
<span class="step">init</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step gold">deploy</span><span class="arrow">→</span><span class="step">run</span><span class="arrow">→</span><span class="step">destroy</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📄 One file
One `databricks.yml` at the root, more YAML via `include`.
</div>
<div class="card" markdown="1">
#### 🧱 Templates
`databricks bundle init` shows the default templates.
</div>
</div>

Note: Module 09 goes deep. Today we only need the verbs.

<!-- slide light | eyebrow: 11 - Templates | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
## Templates for `bundle init`

| Template | What you get |
|---|---|
| `default-minimal` | Empty bundle, no sample code |
| `default-python` | Job and ETL pipeline, needs uv |
| `default-sql` | Job that runs SQL on a warehouse |
| `pydabs` | default-python, configured in Python |

The docs do not list the prompts of these templates. Read them on screen and answer.

Note: Others exist (default-scala, dbt-sql, mlops-stacks). Try default-minimal in a scratch folder, then switch to the lab folder.

<!-- slide dark | eyebrow: 12 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/settings, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Live: the hello bundle

```yaml
bundle:
  name: hello_academy
include:
  - resources/*.yml
variables:
  greeting:
    default: Hello from the Academy
targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
```

A job in `resources/hello_job.yml` runs `src/hello.py`. Catalog and schema are variables, targets are dev and prod.

Note: Open the lab folder and walk through the three files. Highlight the ${var.greeting} reference.

<!-- slide dark | eyebrow: 13 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: validate, deploy, run, destroy

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev --profile &lt;your-profile&gt;

$ databricks bundle deploy   -t dev --profile &lt;your-profile&gt;

$ databricks bundle run hello_job -t dev --profile &lt;your-profile&gt;

$ databricks bundle destroy  -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }


- Default root path in the workspace: `~/.bundle/<bundle name>/<target>`.
- `destroy` permanently deletes the deployed jobs, pipelines and artifacts.

Note: Free Edition and bundles: the docs are silent, so we test it live and say the result out loud.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ⏰ Expired login
OAuth tokens expire after one hour. Log in again.
</div>
<div class="card" markdown="1">
#### 🎯 No `--profile`
She hit `DEFAULT`, maybe the wrong workspace.
</div>
<div class="card" markdown="1">
#### 🚧 Quota
Over quota, compute stops for the day. Data stays.
</div>
</div>

<div class="callout warn" markdown="1">
Old tutorials say "Databricks Asset Bundles" or 0.2xx versions: names and versions moved on. And no real data in Free Edition.
</div>

<div class="joke" markdown="1">
Moral: the underworld is hot, the profile name is not optional.
</div>

Note: Ask which one the room has already hit.

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Mini quiz

1. Which auth method do the docs recommend over personal access tokens?
2. What does the CLI use when you pass no profile?
3. Can you run custom clusters on Free Edition?

Note: Answers on the next slide.

<!-- slide light | eyebrow: 16 - Quiz answers | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Quiz: answers

1. **OAuth** (PATs are legacy in the docs).
2. The **DEFAULT** profile.
3. **No.** Serverless only; custom compute configurations are not supported.

Note: Link each answer back to the slide.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/, https://docs.databricks.com/aws/en/dev-tools/cli/authentication -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Day-One Deployer
- You can sign up for Free Edition and name its limits.
- You can install the CLI and log in with OAuth under a named profile.
- You can validate, deploy, run and destroy a hello job from a bundle.
- Next: the lab, the theory page, then module 01 or 09.
</div>
