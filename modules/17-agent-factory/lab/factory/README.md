# Agent factory (a working reference)

Five small agents with separate roles change a Databricks ingestion bundle safely, with a human in charge. It ran for real on a Free Edition
workspace (see `docs/LAB_TEST_LOG.md` of the Academy for what was and was not run). Synthetic data only. No workspace address, token or
secret is written in any file here.

A person says what they need ("a table of sales", then "a Genie space on sales and stock with 3 charts"). The App asks the follow-up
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

## Two kinds of request

- A table: `sources/<name>.yml` (columns, rows, key). The job writes a synthetic Delta table.
- A Genie space: `spaces/<name>.yml` (tables that already have a source card, 3 example questions with one read-only SELECT each, written
  as `{schema}.<table>` so the same card works in test and prod). The job runs the 3 queries, then creates or updates the space.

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
3. `BUNDLE_VAR_run_as_sp=<application id>`, then `databricks bundle deploy -t prod --profile <your-profile>`. Read the ids of the two prod jobs
   with `databricks bundle summary -t prod -o json --profile <your-profile>`.
4. `BUNDLE_VAR_promote_job_id=<id> BUNDLE_VAR_promote_space_job_id=<id>`, then `bundle deploy -t test` and `bundle run factory_app -t test`.
5. Copy `ci/pr-rules.yml` to `.github/workflows/` of your sandbox repository, and set `GITHUB_REPO` in `app.yaml`.

Clean up when done: `bundle destroy` for both targets (an App deleted with the CLI needs `bundle deployment unbind` first), drop the two
schemas, delete the Genie spaces, the secret scope and the GitHub token.
