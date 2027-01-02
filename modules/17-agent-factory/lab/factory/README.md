# Agent factory (a working reference)

Five small agents with separate roles change a Databricks ingestion bundle safely, with a human in charge. It ran for real on a Free Edition
workspace (see `docs/LAB_TEST_LOG.md` of the Academy for what was and was not run). Synthetic data only. No workspace address, token or
secret is written in any file here.

A person says what they need ("a table of sales", then "a Genie space on sales and stock", then "a dashboard with 3 charts"). The App asks the follow-up
questions, asks for a typed approval, and opens a pull request. Rules check the pull request, a test run happens in the **test** target, a
human merges, and a second typed phrase sends it to **prod**, which runs as a different identity.

Read [docs/DESIGN.md](docs/DESIGN.md) first. The code is small on purpose: every rule that matters is a pure function with tests.

## The five roles

| # | Role | Where it lives | Model? |
|---|---|---|---|
| 1 | Intake: dialogue, writes the request card, waits for `approvo <id>` | `src/intake_*.py`, `src/space_flow.py`, `app/main.py` | proposes only |
| 2 | Change: approved card to branch and pull request, never merges | `src/change_lib.py` | no |
| 3 | Rules: what a pull request from an agent may contain | `tools/policy_check.py`, `ci/pr-rules.yml` | no |
| 4 | Test: runs one card in the test target, comments the result on the PR | `src/trial_lib.py`, `targets/test.yml` | no |
| 5 | Promotion: runs in prod as a service principal, only after merge, test and `promuovo <id>` | `src/promote_lib.py`, `targets/prod.yml` | no |

## Three kinds of request

- A table: `sources/<name>.yml` (columns, rows, key). The job writes a synthetic Delta table.
- A Genie space: `spaces/<name>.yml` (tables that already have a source card, 3 example questions with one read-only SELECT each, written
  as `{schema}.<table>` so the same card works in test and prod). The job runs the 3 queries, then creates or updates the space. A Genie
  space is a chat: nothing is drawn until someone asks.
- A dashboard: `dashboards/<name>.yml` (tables that already have a source card, exactly 3 charts, each a title, a kind `bar`, `line` or
  `table`, one read-only SELECT, and for bar and line the two columns to draw). The job runs the 3 queries, checks the columns exist,
  then creates or updates and publishes the dashboard through the Lakeview API. A dashboard shows the same charts every time.

## Memory and documentation

Before a card is written, the intake looks at what exists (`src/catalog_lib.py`, `src/dedupe_flow.py`): a deterministic score on tables and
words in common, threshold 0.45. If something looks similar the person types `riusa` (no request is made) or says why it is different
(`differs_because` in the request). An existing title is refused at once. Every request brings `docs/requests/<id>.md` in the same pull
request (`src/doc_lib.py`): facts from the card, one model paragraph marked as such. The rules check three files. The page has "Documento"
and "Storia" (`GET /doc/<pr>`), which adds the test and production comments read live from GitHub. The App never writes to the default
branch. Read [docs/DEMO.md](docs/DEMO.md) for a three minute demo.

A new kind needs three things: a card format with its check (`src/*_lib.py`), a rule in `tools/policy_check.py` and a job. The rules run
from the base branch, so the code that knows a new kind must be **merged before** the first pull request of that kind can pass.

## The page

The App page is in Italian: three request buttons, a short conversation panel that closes when the pull request is open, and a board with
one row per agent pull request. The stage of each row is read from GitHub only (`src/status_lib.py`), so it survives an App restart.

## Run the tests (no workspace needed)

```powershell
pip install -r requirements-dev.txt
python -m pytest -q tests
```

## Deploy (needs a workspace you own; `<your-profile>` is yours)

1. Create a service principal for prod, give your user the role **Service principal: User** on it, give it `USE CATALOG` on the catalog,
   `USE SCHEMA, CREATE TABLE, MODIFY, SELECT` on the prod schema, and `CAN_USE` on one SQL warehouse (for Genie spaces).
2. Put a fine-grained GitHub token (this repository only: Contents and Pull requests, read and write) in a secret scope `agent-factory`,
   key `github_token`, with a hidden prompt. Never paste it in a chat or a file.
3. `BUNDLE_VAR_run_as_sp=<application id>` and `BUNDLE_VAR_app_sp=<application id of the App service principal>`, then `databricks bundle deploy -t prod --profile <your-profile>`. Read the ids of the two prod jobs
   with `databricks bundle summary -t prod -o json --profile <your-profile>`.
4. `BUNDLE_VAR_promote_job_id=<id> BUNDLE_VAR_promote_space_job_id=<id> BUNDLE_VAR_promote_dashboard_job_id=<id>`, then `bundle deploy -t test` and `bundle run factory_app -t test`.
5. Copy `ci/pr-rules.yml` to `.github/workflows/` of your sandbox repository, and set `GITHUB_REPO` in `app.yaml`.

Order on a fresh workspace: **not tested**. The prod jobs list the App service principal (`app_sp`), which exists only after the App is
created, and the App needs the prod job ids. We ran prod and test in this order with an App that already existed. Work out the first
deployment yourself, and write down what you find.

Every `bundle deploy` rewrites the access list of the jobs. That is why each job lists the App service principal with `CAN_MANAGE_RUN`
in the bundle itself (we first relied on the app resource, and a second deploy removed it: HTTP 500 on "run test").

Clean up when done: `bundle destroy` for both targets (an App deleted with the CLI needs `bundle deployment unbind` first), drop the two
schemas, delete the Genie spaces, the secret scope and the GitHub token.
