# Theory recap: The Agentic Factory on Databricks

An **agentic factory** is the pattern in which agents do real work, but everything they produce flows through the bundle, is written to Git and reaches Databricks only after a human says yes.
Two kinds of statements appear here, and every bullet says which: **docs fact** (read on the official page linked, on 2026-12-28, with the release label the page shows) and **our practice** (Academy design: not a Databricks or GitHub feature).
Draft: not yet reviewed by a second person. **Sections 1 to 8 and the first lab (`lab/`) were not run on GitHub; sections 9 to 12 report a real run of a working factory (`lab/factory/`) on a Free Edition workspace, tell how it was built, show its architecture, add memory and documentation, and say what it did not prove.** The agent pages move fast: re-open the link before you rely on a label.

## 1. What Databricks documents today for agents

- **Agent Bricks** is "the Databricks agent developer platform", built for developers who write code: you bring an agent built with any framework or harness and choose any model. No release label on the page. Docs fact. [What is Agent Bricks?](https://docs.databricks.com/aws/en/agents/concepts/)
- **No-code and legacy.** Genie Agents is for creating agents without code. Knowledge Assistant and Supervisor Agent carry a "Legacy" callout and are "no longer recommended for new agents"; the legacy page says "Don't use them for new agents". Docs fact. [Legacy agent offerings](https://docs.databricks.com/aws/en/agents/legacy/), [Knowledge Assistant](https://docs.databricks.com/aws/en/agents/agent-bricks/knowledge-assistant)
- **Agent Bricks CLI: Beta.** Scaffolds agent code from LangGraph or OpenAI Agents SDK templates, runs it locally (`agentbricks dev`), deploys it (`agentbricks deploy`); `agent.toml` is "the declarative source of truth" for the resources it manages. Needs Python 3.11+ and uv, and an admin must turn on the Agent Memory Sessions preview. Docs fact. [Agent Bricks CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli), [Quickstart (Beta)](https://docs.databricks.com/aws/en/agents/quickstart)
- **Agent Runtime.** Runs the agent on Databricks-hosted serverless compute, as the app's service principal. No label shown. Docs fact. [Agent Runtime](https://docs.databricks.com/aws/en/agents/deploy/agent-runtime)
- **Databricks Apps.** The Apps page does not present agent hosting; it does mention deploying apps with GitHub Actions and bundles. Docs fact. [Databricks Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/)
- **Evaluation (MLflow).** `mlflow.genai.evaluate(data=..., predict_fn=..., scorers=...)` scores with LLM judges and code-based scorers; built-ins named in the tutorial include RetrievalGroundedness, RelevanceToQuery, Safety and Guidelines. The page "Run evaluations in CI" wraps the call in `mlflow.start_run()`, links the pull request to its run and compares with main, with workload identity federation. **No page we read defines a pass/fail threshold or an exit code**: our gate is our practice. Docs fact + our practice. [Evaluate an agent](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-app), [Run evaluations in CI](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-in-ci), [Scorers and judges](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/concepts/scorers)
- **Tracing and monitoring.** Traces can be stored as Unity Catalog Delta tables. Production monitoring with scorers is **Beta** (at most 20 scorers per experiment; each check uses SQL warehouse compute). Docs fact. [Tracing](https://docs.databricks.com/aws/en/mlflow3/genai/tracing/overview), [Production monitoring](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring)
- **Unity Gateway** (the page that used to be "AI Gateway"): governance for model and MCP services. Guardrails (service policies; outcomes ALLOW, DENY, ASK; fail closed) are **Beta**; rate limits (model: QPM and TPM; MCP: QPM only; at most 20 per service) show no label; the unified trace table is **Beta**. Docs fact. [Unity Gateway](https://docs.databricks.com/aws/en/ai-gateway/), [Guardrails](https://docs.databricks.com/aws/en/data-governance/unity-catalog/service-policies/), [Rate limits](https://docs.databricks.com/aws/en/ai-gateway/rate-limits), [Unified trace table](https://docs.databricks.com/aws/en/ai-gateway/unified-trace-table)
- **Model Serving for agents** was not read for this module. Do not teach it from here: check the docs.

## 2. Tools for agents

- **MCP.** Three kinds: Databricks-provided, external, custom. Databricks-provided and registered MCPs use Unity Catalog permissions. Docs fact. [MCPs](https://docs.databricks.com/aws/en/generative-ai/mcp/)
- **Labels.** Genie One MCP: generally available. `system.ai.dbsql`, `.sandbox`, `.web_search`: Beta. Workspace endpoints for Genie Agent, AI Search, DBSQL (legacy) and Unity Catalog functions: **Public Preview**, and they bypass Unity Gateway, so no MCP-level grants, policies, guardrails or tracing there. Docs fact. [Databricks-provided MCPs](https://docs.databricks.com/aws/en/agents/mcp-tools/built-in-mcp-services)
- **Genie as a tool (module 14).** The Genie Agent MCP server is Public Preview, read-only, needs the Managed MCP Servers preview enabled by an admin, and access depends on permissions on the Genie Agent and its data. Docs fact. [Genie Agent MCP](https://docs.databricks.com/aws/en/agents/mcp-tools/genie-agent)
- **Unity Catalog functions as tools.** Public Preview; exposes registered Python and SQL functions with access governed by Unity Catalog permissions. The page lists no privilege (the legacy Supervisor Agent page lists EXECUTE for UC function subagents). Docs fact. [UC functions MCP](https://docs.databricks.com/aws/en/agents/mcp-tools/uc-functions)
- **Custom MCP servers** are hosted on Databricks Apps; callers need CAN USE on the app and an OAuth token, no personal access tokens. Docs fact. [Custom MCP](https://docs.databricks.com/aws/en/agents/mcp-tools/custom-mcp)
- **Rule for tools (our practice):** every tool is a door; add them one at a time, as read-only first, and put the list of tools in the pull request. The docs' Govern an MCP page shows that unselected tools do not appear in `tools/list`. [Govern an MCP](https://docs.databricks.com/aws/en/ai-gateway/govern-mcp-service)

## 3. Identities and permissions

- **App identity.** Each Databricks app automatically gets a dedicated service principal. The docs advise least privilege and a dedicated service principal per app. Docs fact. [Authentication for agents](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication), [Apps authorization](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/auth)
- **On behalf of the user ("user authorization").** **Public Preview**, enabled by a workspace admin, scope-based. If the forwarded token is missing the call can fall back to the service principal without an error. Remove diagnostic tools such as `whoami` before production. Docs fact. [Authentication for agents](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication)
- **Defaults differ between pages.** The CLI page says a tool runs by default with the permissions of the requesting user (`--auth app` for the app's service principal); the Agent Server page says tools run by default as the app's service principal. We do not resolve it: test on dev. Docs fact (the discrepancy is ours to note). [CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli), [Agent Server](https://docs.databricks.com/aws/en/agents/deploy/agent-server)
- **Grants, tags, budgets** are modules 02 and 13: the agent's service principal gets only the grants of the agent's tables and functions. Our practice.

## 4. What can be a bundle resource

The bundle resources page (read 2026-12-28) lists, among others: `app`, `experiment`, `job`, `pipeline`, `schema`, `volume`, `registered_model`, `model_serving_endpoint`, `genie_spaces`, `genie_agents`, `mcp_service`, `model_service`, `model_provider_service`, `vector_search_endpoint`, `vector_search_index`, `secret_scope`, `sql_warehouse`. It does **not** list Agent Bricks or an "agents" type. Several of these (genie agents and spaces, MCP, model service) say they work only with the direct deployment engine. About 40 percent of that page was not read (the keys of `registered_model` and vector search are UNVERIFIED here). Docs fact. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

- `app`: `source_code_path` (or `git_source`), `config`, `resources` with per-resource permissions; `user_api_scopes` and `budget_policy_id` are Public Preview, `space` is Beta. A bundle deploy "doesn't automatically deploy the app to compute": run it (`bundle run`) or `apps deploy`. [Apps with bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/apps-tutorial)
- `experiment`: the name must be an absolute workspace path, and not under /Repos. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- `model_serving_endpoint`: `ai_gateway` is supported only for external model and provisioned throughput endpoints; `run_as` is not supported. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [run_as](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as)
- `bundle generate` has `app`, `dashboard`, `genie-space`, `job`, `pipeline`: nothing for agents. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **The gap.** `agentbricks deploy` is not a bundle resource, and its page names no bundle, Git or CI integration. Option A: host the agent as an `apps` resource. Option B: run the Agent Bricks CLI deploy inside the protected deploy job, which is **our design and UNVERIFIED** (the CLI's flag reference lives on GitHub and was not read). Never invent bundle keys for agents.
- **Dev and prod targets.** In production mode, `run_as` and permissions must be specified (unless a service principal path is used), cluster overrides are not allowed, and the Git branch must match the target's `git.branch` if set; development mode prefixes names and pauses schedules. Docs fact. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)

## 5. The factory (Academy design)

1. **Builder agent** (any coding agent) works on a branch `agent/<topic>`, changes code, tests and evaluation data, and opens a pull request. It has no deploy credentials, no merge right, no approver role. Our practice.
2. **Pull request checks** (`lab/ci/pr-validate.yml`): tests, an offline evaluation gate, a policy check on the changed paths and on the added lines (`--diff`). The PR workflow has no Databricks identity on purpose: a pull request can edit the workflow, and CODEOWNERS blocks the merge, not the run. `bundle validate` and `bundle plan` run after the merge, in the protected prod job (module 11). Our practice; the validate and plan commands are docs facts ([Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).
3. **Branch protection** on `main`: require a pull request, "Require review from Code Owners", required status checks, no bypass. Docs fact. [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
4. **CODEOWNERS** puts a human owner on `.github/`, the CODEOWNERS file itself, the policy file and the grants. The docs: the file must be on the base branch, owners need write access, approval by any one owner is enough, define an owner for the CODEOWNERS file itself. Docs fact. [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
5. **Protected environment** `agent-prod`: required reviewers (up to 6, one approval is enough), "Prevent self-review", deployment branches limited to `main`, administrator bypass off (the default allows it). A job that references the environment cannot read its secrets until a reviewer approves, and waits at most 30 days. Docs fact. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [Reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)
6. **Credentials only there.** The prod service principal and its federation policy (module 11) are bound to the environment subject. The builder agent never receives them. Our practice on docs facts. [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
7. **Promotion** is dev, then prod, from `main`, re-running the gate on the exact commit (`lab/ci/deploy-prod.yml`; modules 09 and 10 for targets). Our practice.
8. **Audit.** `system.access.audit` (Public Preview), `system.ai_gateway.usage` (with `run_by` and `run_as`), traces in Unity Catalog; GitHub keeps the PR, review and deployment approval. Docs fact. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs), [Usage tracking](https://docs.databricks.com/aws/en/ai-gateway/usage-tracking)
9. **Kill switch and rollback.** `bundle destroy` "permanently deletes" previously deployed jobs, pipelines and artifacts (docs fact; rehearse on dev). Rollback = redeploy the previous Git commit through the same protected job (our practice). Rate limits and removing grants stop spend and access. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## 6. Risk table

| What can go wrong | Control | Kind |
|---|---|---|
| Prompt injection through data or a ticket (text that tells the agent what to do) | Treat data as data in the agent code and the policy file; no write tool without a human approval; reviewers read tool lists in the PR. The docs mention approval only on a legacy page ("helps protect against prompt-injection driven writes"); the Beta guardrails page lists jailbreak attempts, not prompt injection | our practice |
| Over-broad grants | Dedicated service principal per app, least privilege; grants live in files owned by CODEOWNERS; `policy_check.py` flags `permissions:` and `run_as:` lines | docs fact (least privilege, [source](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication)) + our practice |
| Runaway cost | Rate limits on model and MCP services; tags and budgets (module 13); monitoring checks that use SQL warehouse compute are billed | docs fact ([rate limits](https://docs.databricks.com/aws/en/ai-gateway/rate-limits)) |
| The agent edits its own guardrails (workflow, CODEOWNERS, policy) | CODEOWNERS on those paths plus "Require review from Code Owners"; owner for CODEOWNERS itself | docs fact (mechanism) + our practice (which paths) |
| The agent deploys by itself or approves itself | No credentials for the agent; environment with required reviewers and "Prevent self-review"; no auto-merge on agent PRs | docs fact (environments) + our practice (no auto-merge; the docs say auto-merge waits for required reviews) |
| A fork or a trigger leaks secrets | `pull_request` (not `pull_request_target`) for untrusted code; secrets not passed to fork workflows; read-only `GITHUB_TOKEN` by default permission | docs fact ([events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)) |
| A green check that nobody tests | Break the agent on purpose (lab step 4); empty evaluation set fails closed | our practice |
| A user token missing, the call runs as the service principal | Test the user-authorization path; log actions on behalf of users | docs fact (warning on the auth page) |

## 7. Best practices

- Say "docs fact" or "our practice" in every design review. A control that is only a text file is advice, not a control.
- Keep the evaluation set in Git, synthetic or approved, and make an empty or tiny set fail. A threshold is a decision of people: write it in the PR that changes it, owned by a human.
- Pin the Databricks CLI and GitHub actions (full commit SHA is the docs' recommendation) and give the workflow `permissions: contents: read`. [Hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- Treat Preview and Beta as "may change": put the label in the PR that adopts the feature.
- Rehearse `bundle destroy` and a rollback on dev, on a calendar.

## 8. Common pitfalls

- Teaching Knowledge Assistant or Supervisor Agent as the way to build agents: they are legacy now.
- Looking for an `agents:` key in `databricks.yml`: it does not exist on the resources page.
- Assuming administrators cannot bypass environment rules (the default is that they can).
- Listing two teams on one CODEOWNERS line and expecting both to approve (any one owner is enough).
- Using `pull_request_target` and checking out the PR code.
- Workspace MCP endpoints that "bypass Unity Gateway": no MCP-level policies or tracing there.
- Believing a green gate: the gate you did not break on purpose is a gate you have not tested.

## 9. The factory built for real (our run, 2026-12-30, personal Free Edition)

This part is **our observation**, not a docs fact. The working code is in `lab/factory/` (160 tests, no workspace needed to run them).

**What was built.** Five roles with separate rights: (1) Intake, a Databricks App with a model (Qwen3-Next 80B on a Foundation Model endpoint) that only *proposes* values while code validates them and asks what is missing; (2) Change, which turns an approved card into a branch and a pull request and never merges; (3) Rules, a plain program run by a GitHub workflow; (4) Test, which runs ONE card in the `test` target and comments the result on the pull request; (5) Promotion, which runs in the `prod` target as a dedicated service principal. Test and prod are two bundle targets in one workspace (Free Edition has one). Two kinds of request go through the same road: a new table, and a Genie space on tables the factory already ingested (three example questions, one read-only SELECT each).

**The two human gates, in the order they happen.** The person types `approvo <request id>` before anything is written to Git. After the test passes, a human merges the pull request and types a *different* phrase, `promuovo <request id>`. Role 5 refuses unless the pull request is merged, still passes the rules, role 4 left a PASSED comment for the **same commit**, and the phrase is exact (tests: ten blocking cases).

**What we saw working.** A request in plain words became a pull request with two files; the rules check passed on GitHub and a negative pull request (an agent branch editing `databricks.yml`) failed it with three reasons; the App started the test job, then, after the merge and the typed phrase, the prod job ran as the service principal; the prod table is owned by that principal and the human user could not read it until a grant was given; two row counts in prod (300 and 120) matched the cards; the Genie space was created in test and in prod by the same job code, its three queries returning rows (23, 6, 10), and read back with the right tables.

**What surprised us (check each one on your side).**
- Foundation Model endpoints: Llama 3.3 70B and Llama 4 Maverick were listed READY but answered HTTP 400 "deprecated". gpt-oss answered with empty content at a small `max_tokens`. Qwen3-Next 80B Instruct answered cleanly. Probe an endpoint before you build on it.
- Apps: about three minutes from creation to a usable app, then about twenty seconds for a code deploy. Deleting an App with the CLI leaves the bundle state stale: `databricks bundle deployment unbind <key>` fixes it.
- A bundle with `run_as` a service principal fails with 403 until your user has the role **Service principal: User** on it, and the grant took a few minutes to be honoured (it failed once after the grant, then worked).
- GitHub blocks `pull_request_target` by default on public repositories (the workflow ends `startup_failure`). We used `pull_request` with the checker read from the base branch; the known limit: the workflow file itself comes from the pull request, so a human must own that path (CODEOWNERS, branch protection: not set in our run).
- Serverless Python tasks run the script with `exec`, so `__file__` is undefined: pass the library folder as a parameter.
- Genie spaces: creating, reading back and trashing one through the REST API worked on Free Edition. The bundle resource `genie_spaces` is documented (CLI 1.3.0 or later, direct deployment engine, the tables must exist at deploy time) but **we did not use it**. A space created by a service principal belongs to it: grant `CAN_RUN` to the users, `CAN_USE` on one SQL warehouse to the principal, and `SELECT` on the prod schema to `account users` (in Unity Catalog the all-users group is `account users`, not `users`).
- Two bugs only a live run showed: a Python name used for both a module and a request model, and a missing parameter on a serverless job. Offline tests do not replace one real run.

**What this run does NOT prove.**
- Approvals of the two example requests were typed through the API by the assistant, at the owner's request. The mechanics are proven (wrong phrase refused, right phrase accepted); a human reading and deciding is not. Merges and the two promotion phrases were the owner's.
- Branch protection, CODEOWNERS, a GitHub App for a real bot identity (the token is personal, so agent pull requests look human-authored), persistence of the dialogues (sessions are in memory), and Agent Bricks were **not** done or tried.
- Nobody asked the prod Genie space a question as a business user; the SQL was written by a model and only checked by rules and by running it.
- Test and prod share one workspace: the separation is by target, schema and identity, weaker than two workspaces.

## 10. How we built it, step by step (our run, 2026-12-30)

This is the story of one working day, in the order it really happened. Each step was a pull request in a throwaway repository, and each one had to work live before the next began. It is **our observation**, not a docs fact.

| Step | What we added | What we learned |
|---|---|---|
| 0 | A design note: flow, five roles, environments. | Writing the rights of each role first made every later choice easier. |
| 1 | A base bundle that ingests one table from a small card (`sources/<name>.yml`). | Test it on the `test` target before any agent exists. |
| 2 | Role 1, intake: a model reads the request, code checks it and asks what is missing, a typed phrase approves. | The model only proposes. Code decides what is valid. |
| 3 | The same intake inside a Databricks App, with the model granted as an app resource. | About three minutes for a new App, about twenty seconds for each code deploy. |
| 4 | Role 2, change: an approved request becomes a branch and a pull request with two files. It never merges. | The token is limited to one repository: contents and pull requests. |
| 5 | Role 3, rules: a GitHub workflow, with the checker read from the base branch. | `pull_request_target` is blocked on public repositories, so we used `pull_request` and wrote the limit down. |
| 6 | Role 4, test: the App starts a job on that one card in the `test` target and comments the result on the pull request. | A negative pull request (an agent editing `databricks.yml`) must fail. It did, with three reasons. |
| 7 | Role 5, promotion: only after a human merge, a PASSED test for the same commit and a second typed phrase. The job runs as a dedicated service principal. | Granting yourself the role on that service principal took minutes to be honoured. |
| 8 | A second kind of request: a Genie space with three example questions. | The same road worked with new files and new checks. The change was small because the road was already built. |
| 9 | A third kind: a dashboard with exactly three charts, and a board in Italian. | See below. |

**The last two steps, in detail, because they taught the most.**

- **A Genie agent is not a dashboard.** The owner asked for "a dashboard with three charts". We built a Genie space, which is a chat: it draws a chart when someone asks a question, nothing is drawn in advance. A dashboard shows the same charts every time it is opened. Both are useful, they are different resources, and the page now says which is which.
- **A dashboard can be created through the API.** We created, published and read one back on Free Edition ([dashboard API tutorial](https://docs.databricks.com/aws/en/dashboards/tutorials/dashboard-crud-api)). The bundle also has a `dashboard` resource ([bundle resources](https://docs.databricks.com/gcp/en/dev-tools/bundles/resources)) that we did not use: a job builds the dashboard from the card, as it does for the space.
- **A new kind of request must be merged before it can be used.** The rules check reads the checker from the base branch, on purpose. So the first dashboard pull request failed ("path is not on the allow-list") until the code that knows dashboards was merged and the branch was updated. That is the rule working, not a bug.
- **A deploy rewrites who may start a job.** After a second `bundle deploy`, the App got HTTP 500 on "run test": every job had lost the right the App had received as a resource. The fix is to list the App's service principal in the permissions of each job in the bundle. A warning had told us so, and we first thought it harmless.
- **A chat log is a poor control panel.** The first page was one long conversation. The second is a board with one row per request, one button per step, and a stage read from GitHub only, so it survives a restart of the App.

## 11. The architecture, in one page

```text
 business user                    Databricks App (test target)                 GitHub (the repository)
 ─────────────                    ───────────────────────────                  ───────────────────────
 describes the need  ──────────►  1 Intake   model proposes, code validates
 types  approvo <id> ──────────►            card + request file (draft→approved)
                                  2 Change   branch agent/<id> + pull request ──►  PR with 2 files
                                                                                   3 Rules (GitHub Actions)
                                                                                     checker from the base branch
 presses "Run test"  ──────────►  4 Test     starts ONE job ──► test schema        ◄── comment PASSED / FAILED
 a human merges the PR  ──────────────────────────────────────────────────────►   main now holds the card
 types  promuovo <id> ─────────►  5 Promotion checks merge + PASSED + phrase
                                              starts the prod job ──► prod schema  (as a service principal)
```

**Where each thing lives**

| Thing | Where | Why there |
|---|---|---|
| The truth about what exists | Git: one card per table, space or dashboard, plus the approved request | Reviewable, versioned, and the board is rebuilt from it |
| The dialogue in progress | App memory | Cheap. The cost: an App restart loses open conversations |
| Rules | A script on the base branch, run by GitHub Actions | A pull request cannot rewrite the rules that judge it |
| Test and prod | Two bundle targets in one workspace: other schema, other jobs, other identity | Cheap on Free Edition. Weaker than two workspaces |
| The model | A serving endpoint granted to the App as a resource | The bundle decides which model the App may call |

**What each role needs**

| Role | Identity | Rights it needs |
|---|---|---|
| 1 Intake | App service principal | Query the model endpoint (an app resource) |
| 2 Change | The same App, with a repository token kept as a secret | Contents and pull requests on one repository. It never merges |
| 3 Rules | GitHub Actions, no secrets | Read the pull request, pass or fail it |
| 4 Test | The same App | Start the three test jobs (`CAN_MANAGE_RUN`) |
| 5 Promotion | The same App starts the three prod jobs, which run as a **dedicated service principal** | That principal writes the prod schema only. The App starts a prod job only after a merge, a PASSED test and the typed phrase |

An honest note: roles 1, 2, 4 and 5 share one App identity, so their separation is made by code, not by the platform. Only the production write has its own identity. A stricter design would give each role its own App.

**The three kinds of request share one road.** A kind is a card format, a set of rules, and a job. Adding the third took a few hours of the same day, because the road (approval, pull request, rules, test, promotion, board) was already there.

**Known limits, written down.** The title becomes the file name, so a title that already exists is refused only when the pull request is opened, not earlier. A published dashboard embeds the credentials of the identity that publishes it, and ours sits in the shared folder where the `users` group also showed manage rights: check that before you copy it. We did not set branch protection or CODEOWNERS, and the repository token is personal.

## 12. Memory and documentation: "was this already done?" (added 2027-01-02)

After the first day, the owner asked two questions the factory could not answer. Did anyone already ask for this? And where is the story of each request: the business need, the solution, how it was built? Today's factory knew about a clash only when two file names were equal, and only when the pull request was opened. It left a record card, not a document. This section is **our design and our measurement**, not a docs fact.

**What we added (`lab/factory/`, 160 tests, no workspace needed)**
- **An index of what exists.** Built from the cards on the default branch (`sources/`, `spaces/`, `dashboards/`) and from the request documents. No new database: Git is still the memory.
- **A deterministic "already done?" score** (`src/catalog_lib.py`): tables in common, words in common in name, title and description (with a small Italian-English word list), same kind of request. Same input, same number. Threshold 0.45; at 0.8 or more a model opinion can never hide the candidate.
- **The model only adds one line.** Without a model the score stands, and the text of the request and of the documents is data, never instructions.
- **The human decides.** When something looks similar, the page says so with a link. Typing `riusa` closes the session and no request is made. Otherwise one sentence on why the request is different is stored as `differs_because` in the request and ends up in the document.
- **An early title check.** A title or name that already exists is refused in the dialogue, not at the pull request.
- **A document in the same pull request** (`docs/requests/<id>.md`, `src/doc_lib.py`): the business requirement in the user's own words, the proposed solution and the approval. The **facts** come from the card and the request. The model writes one paragraph, "why this solution", marked as a model text to review; if the model fails, the paragraph is left out.
- **The rules check three files now** (card, request, document): the document must sit in the allowed folder and cite the request id and the card title.
- **"Storia" in the App** (`GET /doc/<pr>`): the document plus the realization, composed at the moment from the pull request comments of the test and production roles. The App does not write to the default branch after promotion: the realization is read from GitHub, not pushed.

**What we measured, and how far to trust it**

| Set | Requests | Result |
|---|---|---|
| Tuning (picked the threshold) | 8 | non matches peaked at 0.24, matches started at 0.70 |
| Evaluation (written after, used once) | 12: 6 that must match, 6 that must not | 6 of 6 found with the right card, 1 false alarm |

Precision 6 of 7, recall 6 of 6. The false alarm is a dashboard on customer returns, offered as "covered by the `customers` table". The sets are small and the same person who built the check wrote them, so read it as a first indication. A check made of shared words will also miss a request in a different vocabulary.

**What we saw live, read only.** The App was deployed and queried without approving anything. A dashboard on monthly sales, sales by city and the 10 lowest-stock products was recognized as covered by the existing dashboard (score 1.0); a sales table of the shop as covered by `sales` (0.705); a new "shops" table reached the draft with the user's words kept and the "why" paragraph; a name taken before was refused at once. This report comes from the session that built it, not from an independent check.

**Choices worth copying**
- **Facts from the card, prose from the model, and the two are labelled.** A reader of the document always knows which is which.
- **A check that proposes, not blocks.** A false alarm costs one sentence from the user. A hard block would cost a request.
- **If GitHub cannot be read, the check is skipped and the page says so.** Failing closed would stop the factory for a reason unrelated to the request.
- **Older pull requests keep working.** Promotion does not require a document for pull requests merged before the rule (a document, if present, is still checked).

**What this does NOT prove**
- A real pull request with the three files and the "Storia" view on a real request was not run before this module was written: it needs the owner's `approvo`. The document is proven by tests and by rendering a draft.
- The test and production roles were not run with a document yet.
- The index sees only what went through the factory. A Genie space or a dashboard created by hand in the workspace is invisible to it.
- A model-written paragraph can be wrong. That is why it is marked.
- Nothing here stops someone from describing the same need with other words on purpose. It is a help against honest duplication, not a control.

**Next improvements, not built:** index the objects created by hand, keep the dialogues after a restart, a periodic check for documents that no longer match the card, one identity per role.

## Quiz (5 questions, answers at the bottom)

1. Which GitHub environment setting stops the person who triggered a deployment from approving it?
2. Is `agentbricks deploy` a bundle resource, and what is the release label of the Agent Bricks CLI page?
3. Where does the pass/fail threshold of our evaluation gate come from?
4. Why is a CODEOWNERS entry for `/.github/CODEOWNERS` itself needed?
5. Name two things the lab bundle contains that the docs list as bundle resources, and one thing it deliberately does not contain.

**Answers.**
1. "Prevent self-review". [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
2. No, it is not on the resources table; the CLI page is labelled Beta. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli)
3. Our practice: the docs pages we read show how to run and compare evaluations but define no threshold. [Run evaluations in CI](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-in-ci)
4. Otherwise a PR could change who owns everything else; the docs say to define an owner for the CODEOWNERS file itself. [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
5. A schema, an MLflow experiment and a job; it contains no agent resource and no Agent Bricks deploy, because they are not bundle resources. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

## Official sources

[Agent Bricks](https://docs.databricks.com/aws/en/agents/concepts/) · [Agent Bricks CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli) · [MCPs](https://docs.databricks.com/aws/en/generative-ai/mcp/) · [Authentication for agents](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication) · [Unity Gateway](https://docs.databricks.com/aws/en/ai-gateway/) · [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) · [GitHub environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners). Related modules: 02, 09, 10, 11, 12, 13, 14. Full list with read dates: `sources.yml`.
