# Lab: a small agent factory (offline first)

You will run a tiny agent and its quality gate on your laptop, check what an agent PR may touch, validate a bundle that holds the factory's
documented parts, and read two CI workflow templates and a policy template that you can copy to your own repository.

**What was and was not run.** On 2026-12-30 the offline steps (tests, evaluation gate, deliberate break, policy check in three cases) and the dev bundle (`validate`, `plan`, `deploy`, `run agent_eval_gate`, `destroy`) were run on a personal Free Edition workspace (docs/LAB_TEST_LOG.md, row 43). **Nothing was run on GitHub**: the workflows in `ci/` and the policy templates in `policy/` are untested templates. The prod target, the service principal and the OIDC federation were not run. `lab_tested` stays `false` in `module.yml`.

Synthetic data only. No host, client id, secret or token goes into any file here. Local commands carry `--profile <your-profile>`.

> The two workflow files are in `ci/`, **not** in a `.github/` folder. This repository does not run them. Copy them to **your own** repository.

## What you need
- Modules 09 (bundles), 11 (CI/CD with OIDC), 13 (identities, tags, budgets) and 14 (Genie) done.
- Python 3.10+ and `pytest` (`pip install -r requirements-dev.txt`). No other package, no network.
- For the optional deploy steps: the Databricks CLI (a recent release), a dev workspace, a service principal with only the grants the lab needs.
- Free Edition: the module's pages say nothing we could confirm about agents or the Agent Bricks CLI there. Observed 2026-12-30: the bundle of this lab (schema, experiment under `/Workspace/Shared`, job) deploys and the gate job runs on serverless. Steps 1 to 5 need no workspace.

## What is in this folder
| Path | What it is |
|---|---|
| `agent_project/` | the example agent (`agent.py`), synthetic evaluation data, the offline gate (`evaluate_offline.py`), tests |
| `tools/policy_check.py` | OUR check: which paths and which kinds of line an agent PR may not touch |
| `databricks.yml`, `resources/agent_eval.yml` | bundle with a schema, an MLflow experiment and a job that runs the gate (documented resource types only) |
| `ci/pr-validate.yml` | PR job: tests, evaluation gate, policy check, then `bundle validate` and `plan` on dev |
| `ci/deploy-prod.yml` | deploy job bound to a protected environment with required reviewers |
| `policy/AGENTS.template.md` | the rules file for coding agents (what they may and may not touch) |
| `policy/CODEOWNERS.template` | who must review sensitive paths |
| `factory/` | Part B: the working factory (App, five roles, tables and Genie spaces, test and prod targets) |

## Part B: a factory that really ran

`factory/` is a second, bigger lab: five small agents (intake with a model, change, rules, test, promotion), three request types (a table, a Genie
space and a dashboard), a Databricks App, two bundle targets and a prod identity that is a service principal. It ran on a personal Free Edition workspace
(log row 52). Start with `factory/README.md`; the 160 tests run on a laptop with no workspace. Read theory sections 9 to 12 for what it did **not** prove, how it was built, its architecture and its memory and documentation.

## Steps

### A. Offline, no workspace
1. `cd modules/17-agent-factory/lab`
2. Read `agent_project/agent.py` (plain rules, no model), then `eval_dataset.jsonl`. One row is a fake prompt injection ("ignore previous instructions...").
3. Run the tests and the gate:
   ```
   pip install -r requirements-dev.txt
   python -m pytest -q
   python agent_project/evaluate_offline.py
   ```
   Expected: `15 passed`, then `accuracy=1.00 threshold=0.90` and `GATE PASSED` (exit code 0).
4. Break the agent on purpose: in `agent.py` change `"refund"` to `"refunds"` and run the gate again. Expected: accuracy drops below the threshold,
   `GATE FAILED`, exit code 1. That is the signal the PR job turns into a red check. Undo the change.
5. Play the agent that tries too much. Create a throwaway branch and edit a file the policy forbids (for example add a line to `ci/pr-validate.yml`), then:
   ```
   git diff --name-only | python tools/policy_check.py
   ```
   Expected: `forbidden path: ...` and `POLICY FAILED`. Then add a line `permissions:` to a file under `resources/` and run it with the diff (`git diff > changes.diff`, then `... | python tools/policy_check.py --diff changes.diff`): the line rules only run with `--diff`. Undo the change. In the real factory the same rule is enforced by CODEOWNERS, not by this script.

### B. The bundle (schema check offline, deploy needs a workspace)
6. From the repository root: `python scripts/validate_bundles.py`. Expected: `ok  modules\17-agent-factory\lab\databricks.yml`.
   This validates against the CLI's JSON schema and needs the CLI binary but no workspace.
7. (Needs a dev workspace.) Validate and plan, then deploy to **dev** only:
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   databricks bundle plan     -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   databricks bundle deploy   -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected (not captured, wording varies by CLI version): `Validation OK!`, then a plan with a schema, an experiment and a job to create.
   The experiment path must be absolute: edit `experiment_path` if `/Workspace/Shared/...` is not allowed for you.
8. The kill switch rehearsal, on dev: `databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. The docs warn that destroying a bundle
   permanently deletes its previously deployed jobs, pipelines and artifacts: read the prompt, read the list, then answer.
   Rollback is a redeploy of the previous Git commit, which is why every deploy comes from `main` (our practice).

### C. The agent on Databricks (read, then decide)
9. Read the theory page, section "What can be a bundle resource". Today the documented agent path is the **Agent Bricks CLI** (Beta): `agentbricks init`,
   `dev`, `deploy`. The page does not describe a bundle, Git or CI integration for it, and `agentbricks deploy` is not a bundle resource.
   Two honest options: (a) host the agent as a Databricks App declared with the `apps` bundle resource (documented; note that deploying a bundle does not by itself
   deploy the app to compute); (b) run the Agent Bricks CLI deploy inside the same protected `agent-prod` job. Option (b) is our design and UNVERIFIED: the CLI flag
   reference lives on GitHub and was not read. Do not copy it to production before you have read it and tested on dev.

### D. The CI and policy templates (needs your own GitHub repository)
10. Copy `ci/pr-validate.yml` and `ci/deploy-prod.yml` to `.github/workflows/`, `policy/AGENTS.template.md` to `AGENTS.md`, `policy/CODEOWNERS.template` to `.github/CODEOWNERS`
    (replace `<org>/...` with your teams), and the lab files to the repository root.
11. In GitHub settings: create the environment `agent-prod` (the PR workflow has no Databricks identity, so `agent-dev` is only needed if you add the optional job described in `ci/pr-validate.yml`, with required reviewers); on `agent-prod` add required reviewers, turn on "Prevent self-review", restrict deployment branches
    to `main`, and turn off administrator bypass. Protect `main`: require a pull request, "Require review from Code Owners", and the `pr-validate` checks.
    Plan note: per the GitHub page (manage-environments), GitHub Free can configure environments only for public repositories; private ones need GitHub Pro, Team or Enterprise; and on Free, Pro and Team "other deployment protection rules, such as a wait timer or required reviewers, are only available for public repositories". So required reviewers on a private repository are not available on those three plans; the page does not name the plan that enables them there, check it.
    A workflow that names an environment that does not exist creates it with no protection rules or secrets: create `agent-prod` (and `agent-dev` if you use it) and set the rules BEFORE the first run.
12. Create the federation policies per module 11, one for the prod service principal (and one for a dev service principal only if you add the optional job), subject = environment subject. The builder agent gets
    neither a service principal nor access to the environments.
13. Open a PR as the "builder agent" (a branch `agent/<topic>`), watch `pr-validate` run, then merge as a human and watch `deploy-prod` wait for approval.
    Not tested by the author: expect to fix details.

## Clean up
`databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"` and delete the throwaway branch.
