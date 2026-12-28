<!-- slide title | eyebrow: 11 - CI/CD -->
# Merge it, <span class="accent">let the robot serve it</span>

From a pull request to a deployed bundle, with GitHub Actions and a key that cannot open every door.

Note: About 55 minutes. Cast: Sara, junior data engineer at DataDevilAngel (fictional), and Gigi, the legacy script. Prerequisite: module 09 (bundles, targets, variables). Everything is placeholders: no real host, client id or secret appears in this module. Product name: Declarative Automation Bundles (DABs), formerly Databricks Asset Bundles. The GitHub Actions page of the docs is labelled Public Preview, say so.

<!-- slide dark | eyebrow: The Return - Canto 3 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_II -->
<p class="canto-verse">Lo giorno se n’andava, e l’aere bruno<br>toglieva li animai che sono in terra<br>da le fatiche loro; e io sol uno</p>

<small>Dante, Inferno II, 1-3</small>

**Remake:** Cala la sera: il robot non si stanca;<br>un nome tutto suo, e nessun segreto;<br>se lo spegni, a nessuno nulla manca.

<small>*Gloss (ours): Evening falls: the robot does not tire; a name all its own, and no secret to keep; switch it off, and no one is missing anything.*</small>

Rubedo, the reddening: CI/CD with GitHub Actions.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd -->
## Sara's mission

<p class="mission">Last Friday Sara ran <code>deploy</code> from her laptop and hit the wrong target. DataDevilAngel wants every change reviewed, tested and shipped by a robot, and the robot must not hold the keys to both heaven and the underworld.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Today
Manual deploys, "works on my laptop", a personal login doing production work.
</div>
<div class="card" markdown="1">
#### 🤖 Goal
PR: test and validate. Merge: deploy to dev, then prod after a human says yes.
</div>
</div>

<div class="joke" markdown="1">
Gigi has never failed a deploy. Gigi has also never been deployed.
</div>

Note: Ask who has deployed to the wrong environment at least once. The docs call bundles the recommended approach to CI/CD on Databricks; this module is the GitHub Actions flavour of that idea.

<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd, https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows -->
## The loop, in five boxes

<div class="flow" markdown="1">
<span class="step">Git</span><span class="arrow">→</span><span class="step">test</span><span class="arrow">→</span><span class="step">validate + plan</span><span class="arrow">→</span><span class="step gold">deploy</span><span class="arrow">→</span><span class="step">run</span>
</div>

- The docs' simple bundle workflow: compile and test, validate the bundle, deploy it.
- Triggered on a pull request or a commit to main.
- Databricks recommends a trunk-based branching strategy, so `main` stays deployable.

<div class="callout tip" markdown="1">
Everything in the loop is a CLI command you already know from module 09. CI just runs them for you.
</div>

Note: Source: the CI/CD workflows page lists compile and test, validate the bundle, deploy the bundle. Run and monitor come from the high-level flow on the CI/CD page. Trunk-based is the docs' recommendation, not a law.

<!-- slide light | eyebrow: 03 - Two workflows | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/github -->
## Two workflows, two jobs in life

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔍 On pull request
Unit tests, `bundle validate`, `bundle plan` against dev. Nothing is deployed. Red check means "not yet".
</div>
<div class="card" markdown="1">
#### 🚀 On push to main
`bundle deploy` to dev, a smoke run, then `bundle deploy` to prod after approval.
</div>
</div>

The Databricks docs show the same split: one workflow for pull requests against `main`, one for pushes to `main`. Files live in `.github/workflows`.

<div class="callout warn" markdown="1">
In this course the ready-to-copy files sit in `lab/ci/`, not in `.github/`. Copy them into your own repository, never into this one.
</div>

Note: The docs example triggers a dev deployment on pull_request (opened, synchronize) and a prod deployment on push to main. We deliberately do not deploy from a PR: PR gets validate and plan only. That is our design choice, not a docs rule.

<!-- slide light | eyebrow: 04 - Environments | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments -->
## Same names on both sides: dev and prod

| Bundle target | GitHub environment | Holds |
|---|---|---|
| `dev` | `dev` | host variable, client id secret, no approval |
| `prod` | `prod` | its own host and client id, required reviewers |

- A job that names an environment must pass that environment's protection rules before it runs or reads its secrets.
- Databricks advises separate workspaces for dev, staging and prod.

<div class="joke" markdown="1">
Two gates, two keys, one very bored angel with a clipboard.
</div>

Note: GitHub docs: required reviewers (up to 6, one approval is enough), optional prevent self-review, deployment branch rules, environment secrets and variables. Plan caveat: protection rules and secrets on private repos need a paid plan, check GitHub's page for your plan.

<!-- slide light | eyebrow: 05 - Install the CLI | src: https://github.com/databricks/setup-cli, https://docs.databricks.com/aws/en/dev-tools/ci-cd/github -->
## Get the CLI, and pin it

```yaml
steps:
  - uses: actions/checkout@v4
  # example tag: pick the release you tested
  - uses: databricks/setup-cli@v1.32.0
  - run: databricks -v
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏷️ `@main`
Always the latest CLI. Handy, but the same workflow can behave differently next week.
</div>
<div class="card" markdown="1">
#### 📌 `@<tag>` or `version:`
A fixed release. Same recipe every time; you bump it on purpose.
</div>
</div>

Note: The README shows three forms: @main, a release tag such as @v1.32.0, or @main with `with: version: 1.32.0`. v1.32.0 is the tag used in the README examples; we did not confirm it is the latest release, it is only an example tag. The docs pages themselves mostly show @main; pinning is our recommendation (the docs JAR example pins a tag with the comment "Pin to a specific version").

<!-- slide light | eyebrow: 06 - Identity | src: https://docs.databricks.com/aws/en/dev-tools/auth/service-principals, https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m -->
## Who is the robot? A service principal

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔑 Personal token
Tied to a person. Leaves with them.
</div>
<div class="card" markdown="1">
#### 🤝 OAuth M2M
Service principal + OAuth secret in GitHub. Works, but you must store and rotate a secret.
</div>
<div class="card" markdown="1">
#### 🎟️ OIDC federation
Service principal + trust in GitHub's token. **No Databricks secret stored.** The docs' recommendation.
</div>
</div>

- A service principal has its own permissions and can be disabled without touching any user.
- A service principal can have up to five OAuth secrets. Secret lifetime limits change on dated rules in 2027: check the page.

Note: Docs: Databricks recommends OAuth M2M over PATs for CI/CD, and recommends workload identity federation for CI/CD authentication because it removes the need for Databricks secrets. Secret lifetimes have dated changes in 2027, so the slide only says "check the page".

<!-- slide light | eyebrow: 07 - OIDC step 1 | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github -->
## OIDC, step 1: a federation policy

<div class="terminal" markdown="1">
$ databricks account service-principal-federation-policy create &lt;sp-numeric-id&gt; --json '{

&nbsp;&nbsp;"oidc_policy": {

&nbsp;&nbsp;&nbsp;&nbsp;"issuer": "https://token.actions.githubusercontent.com",

&nbsp;&nbsp;&nbsp;&nbsp;"audiences": ["&lt;your-account-id&gt;"],

&nbsp;&nbsp;&nbsp;&nbsp;"subject": "repo:&lt;org&gt;/&lt;repo&gt;:environment:prod" } }'
</div>

- Issuer: GitHub's token service. Audience: Databricks recommends your account ID.
- Entity type: Databricks recommends **Environment**.
- It is an account-level command: you need the account console.

<div class="callout tip" markdown="1">
That `subject` is the old format. The next slide is about the new one.
</div>

Note: Command and fields from the provider-github page, with placeholders. No profile shown because this is an account-level admin step; run it with your own account admin profile and add --profile <your-profile> as always. Free Edition has no account console, so this step cannot be done there (docs: "No access to the account console or account-level APIs").

<!-- slide dark | eyebrow: 08 - The subject trap | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.github.com/en/actions/reference/security/oidc -->
## The subject must match, character for character

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕰️ Older repositories
`repo:<org>/<repo>:environment:prod`
</div>
<div class="card" markdown="1">
#### 🆕 From 15 July 2026
`repo:<org>@<org-id>/<repo>@<repo-id>:environment:prod`
</div>
</div>

- Databricks compares the subject with the token's `sub` **exactly**.
- New, renamed or transferred repositories get numeric IDs in the subject. Older ones can opt in.
- Not available on GitHub Enterprise Server.

<div class="callout danger" markdown="1">
Old blog posts show only the first form. Copy the format from the live docs, then compare with your repo.
</div>

Note: Databricks: "created, renamed, or transferred on or after July 15, 2026"; GitHub: "created after July 15, 2026". We say "from 15 July 2026" and tell people to confirm on their repo. Opt-in to the immutable format is in the org or repo OIDC settings. The IDs in the examples (123456, 456789) are the docs' sample values.

<!-- slide light | eyebrow: 09 - OIDC step 2 | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github -->
## OIDC, step 2: the workflow

```yaml
permissions:
  id-token: write      # lets the job ask GitHub for a token
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: prod  # becomes ...:environment:prod in the subject
    env:
      DATABRICKS_AUTH_TYPE: github-oidc
      DATABRICKS_HOST: ${{ vars.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
```

After that, the CLI fetches the GitHub token and exchanges it for a Databricks OAuth token by itself.

<div class="joke" markdown="1">
No password to rotate, no password to leak. Sara misses her sacred scrolls a little.
</div>

Note: Exactly the three variables and the permission from the docs. The docs example stores the client id as a secret and the host as a variable; we copy that. The client id is the service principal application ID. Nothing here is a real value.

<!-- slide light | eyebrow: 10 - Secrets and gates | src: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments, https://docs.databricks.com/aws/en/dev-tools/auth/service-principals -->
## Keys and gates

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔒 Secrets stay in GitHub
Never in the YAML body. Environment secrets are only readable by jobs that use that environment.
</div>
<div class="card" markdown="1">
#### 🧑‍⚖️ Approval for prod
Required reviewers (and optionally "prevent self-review") on the `prod` environment.
</div>
<div class="card" markdown="1">
#### 🌿 Branch rule
Limit which branches may deploy to `prod`.
</div>
<div class="card" markdown="1">
#### 🪪 One identity per target
Dev robot cannot touch prod, because it has its own service principal and policy. (Our design.)
</div>
</div>

<div class="callout warn" markdown="1">
A workflow that names a missing environment creates it with no rules. Anyone who can edit workflows can do that. Only admins configure the rules.
</div>

Note: All three first cards are from the GitHub environments page and the Databricks service principal page ("do not enter a token in the body of the file, use GitHub encrypted secrets"). The fourth card is our recommendation, labelled as such.

<!-- slide light | eyebrow: 11 - Test before deploy | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Cheapest check first

<div class="flow" markdown="1">
<span class="step">pytest</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step">plan</span><span class="arrow">→</span><span class="step gold">deploy dev</span><span class="arrow">→</span><span class="step">smoke run</span>
</div>

- `pytest`: pure Python logic, no workspace, seconds.
- `bundle validate`: configuration is correct, warns on unknown properties.
- `bundle plan`: what would change, nothing changes.
- Smoke run: the job really starts, in dev, before prod sees it.

Note: Docs list automated tests with pytest and bundle validate as CI principles. The ordering by cost is our teaching choice. The docs example comment says bundle validation also happens as part of deploy; a separate validate gives an earlier, cheaper failure. There is also a Beta command for pipeline unit tests (databricks pipelines test) described on the GitHub Actions page; not used here.

<!-- slide dark | eyebrow: 12 - Watch it happen 1 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## A pull request, from the robot's seat

<div class="terminal" markdown="1">
$ python -m pytest -q

....  4 passed
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev

*Validation OK!*   (illustrative)
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle plan -t dev

create jobs.orders_report   (illustrative)
</div>
{: .fragment }

<div class="joke" markdown="1">
A green check is a halo: it only says the choir showed up.
</div>
{: .fragment }

Note: Outputs are illustrative, shaped like the docs' samples, not captured from a run. In CI there is no --profile: the job gets its identity from the DATABRICKS_* variables. On your laptop always add --profile <your-profile>.

<!-- slide dark | eyebrow: 13 - Watch it happen 2 | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/github, https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments -->
## A merge to main

<div class="flow" markdown="1">
<span class="step">push to main</span><span class="arrow">→</span><span class="step">deploy dev</span><span class="arrow">→</span><span class="step">smoke run</span><span class="arrow">→</span><span class="step gold">⏸ approval</span><span class="arrow">→</span><span class="step">deploy prod</span>
</div>

<div class="terminal" markdown="1">
deploy-prod   Waiting for review from required reviewers
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle plan -t prod

$ databricks bundle deploy -t prod
</div>
{: .fragment }

- `needs:` makes prod wait for dev. A `concurrency` group keeps deployments one at a time.
{: .fragment }

Note: The "waiting for review" wording is paraphrased: GitHub says a job must follow the protection rules before running. Show the real UI of your own repo live if you can. The docs examples also use a concurrency group.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.github.com/en/actions/reference/security/oidc -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧩 Subject mismatch
Copied an old-format subject for a new repo. Auth failed until she read the real token's `sub`.
</div>
<div class="card" markdown="1">
#### 🎲 `@main` everywhere
CLI changed under her feet between two runs. Now the tag is pinned.
</div>
<div class="card" markdown="1">
#### 🚦 PR with no environment
The token subject mentions `pull_request`, not the environment. Her policy no longer matched.
</div>
<div class="card" markdown="1">
#### ⌨️ Prompt in a robot
Some steps may ask for approval and nobody is there. `--auto-approve` exists, but only after a reviewed plan.
</div>
</div>

<div class="joke" markdown="1">
Moral: a robot with one key is a colleague. A robot with every key is a plot twist.
</div>

Note: Card 3: GitHub docs say the subject contains pull_request only when the job does not reference an environment. Card 4: --auto-approve skips interactive approvals; whether a given deploy prompts depends on what changes (docs: some deploys may require approvals). Keep this slide a conversation, ask which one they have seen.

<!-- slide dark | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://github.com/databricks/setup-cli -->
## Mini quiz

1. Which workflow environment variable switches the CLI to GitHub OIDC login?
2. A repo was created in August 2026. What is different in its federation policy subject?
3. Which command shows what a deploy would do without changing anything?

Note: Answers on the next slide. Let people answer in pairs for a minute.

<!-- slide light | eyebrow: 16 - Answers | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Answers

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`DATABRICKS_AUTH_TYPE: github-oidc`, with `id-token: write` in the permissions.
</div>
<div class="card" markdown="1">
#### 2
The subject includes numeric org and repo IDs, e.g. `repo:<org>@<org-id>/<repo>@<repo-id>:environment:prod`.
</div>
<div class="card" markdown="1">
#### 3
`databricks bundle plan`.
</div>
</div>

Five more questions are on the theory page.

Note: The theory page has the full 5-question quiz with answers.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Pipeline Pilot
- You can build a workflow that tests, validates and plans a bundle on every pull request.
- You can deploy a bundle to dev and prod from main with a pinned CLI.
- You can set up a service principal with OIDC and write the subject that matches your repository.
- You can keep secrets and approvals apart per target with GitHub environments.
- Next: the lab in `lab/`, the theory page, then module 12. Gigi asks to be deployed too.
</div>

Note: Same outcomes as module.yml. Point people to lab/README.md and the copy-ready workflows in lab/ci/.
