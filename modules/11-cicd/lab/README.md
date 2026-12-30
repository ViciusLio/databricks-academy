# Lab: CI/CD for a bundle with GitHub Actions

You will take a tiny bundle (a job that writes **synthetic** orders), run its tests, then wire two GitHub Actions workflows around it:
one that checks every pull request, and one that deploys from `main` to `dev` and then to `prod` after an approval.
Nothing here uses real data. Local commands carry `--profile <your-profile>` (create the profile yourself, see module 00).
**No host, client id, secret or token goes into any file in this folder.** The workflows read them from GitHub environment settings.

> The two workflow files are in `ci/`, **not** in a `.github/` folder. This repository does not run them. Copy them to **your own** repository.

## What you need
- Module 09 done (you can validate, deploy and destroy a bundle).
- Python 3.10+ and `pytest` for the local test (`pip install -r requirements-dev.txt`).
- Databricks CLI, a recent release (`databricks -v`). Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- For the CI part: a GitHub repository you own, and in Databricks an account admin who can create service principals and a federation policy (account console). Two workspaces (dev, prod) are the docs' advice; the lab also works with one workspace used for both, if you accept the risk.
- Free Edition: the docs list "No access to the account console or account-level APIs" and say nothing about the CLI, bundles or service principals, so the OIDC part probably cannot be done there (not tested). Observed 2026-12-30 on a personal Free Edition workspace (docs/LAB_TEST_LOG.md, rows 45 and 50): steps 1 to 4 work, and so do `deploy -t dev`, `run orders_report` and `destroy` (the job writes 500 rows into `cicd_dev.orders`); a service principal can be created in the workspace and used with an OAuth secret, for dev and prod (step A2). Steps 5 to 15 that need GitHub, the account console or a federation policy were not run.
- Plan note: GitHub environment protection rules and secrets for private repositories need a paid plan (check https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).

## Steps

### A. Locally
1. `cd modules/11-cicd/lab`
2. Read `src/orders_report.py` (pure functions first, Spark only in `main()`), `tests/test_orders_report.py` and `databricks.yml`.
3. Run the unit tests, no workspace needed:
   ```
   pip install -r requirements-dev.txt
   python -m pytest -q
   ```
   Expected: `4 passed`.
4. Validate and plan against your dev workspace (prod needs a service principal id, so use dev):
   ```
   databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   databricks bundle plan -t dev --profile <your-profile> --var="catalog=<your-catalog>"
   ```
   Expected: `Validation OK!` and the job `orders_report` listed as a resource to create. (Wording varies by CLI version.)
   Note: the bundle-commands page says that to run with different authentication from inside the bundle folder you use `--profile` and do not specify `--target`. Our bundle has no host in `databricks.yml`, so we keep `-t dev` next to `--profile`; this combination was not tested. If the CLI complains, drop `-t dev` (dev is the default target) and read the page: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands

### A2. Locally, as a service principal (OAuth secret, no GitHub needed)
This runs the same commands with the identity CI would use. Observed on a personal Free Edition workspace (docs/LAB_TEST_LOG.md, row 50). Nothing here goes into a file: the secret lives only in the environment variables of one terminal tab.
- Create the service principal in the workspace (Settings, Identity and access, Service principals) and generate an OAuth secret there. On Free Edition this worked without the account console.
- Scopes of the secret: leave the list empty (or `all-apis`). The CLI asks for `all-apis`; a secret limited to other scopes failed with `access_denied: Scopes 'all-apis' are not assigned to the client`. Scopes cannot be changed after the secret is created: generate a new one. Docs: [OAuth for service principals](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m).
- Give it the rights the job needs, with your own user, in the SQL editor: ``GRANT USE CATALOG, CREATE SCHEMA ON CATALOG <your-catalog> TO `<application-id>` `` (the job runs `CREATE SCHEMA IF NOT EXISTS`). The service principal becomes the owner of the schema it creates.
- In a fresh terminal tab set the variables. The client id is the **application id** (a UUID with dashes); do not mix it up with the secret. Read the secret without echo:
  ```
  $env:DATABRICKS_HOST = 'https://<your-workspace-host>'
  $env:DATABRICKS_CLIENT_ID = '<application-id>'
  $s = Read-Host 'Secret' -AsSecureString; $env:DATABRICKS_CLIENT_SECRET = [System.Net.NetworkCredential]::new('', $s).Password
  $env:DATABRICKS_AUTH_TYPE = 'oauth-m2m'
  ```
  If your `.databrickscfg` has a profile for the same host, the CLI used that profile's user login and ignored the secret (`auth_type: databricks-cli`). Point `DATABRICKS_CONFIG_FILE` at a file that does not exist for this tab, so no profile is read.
- Check: `databricks auth describe` must print `Authenticated with: oauth-m2m` and the application id as user.
- Then, from `modules/11-cicd/lab`: `databricks bundle validate -t dev`, `plan`, `deploy`, `run orders_report`, `destroy` (no `--profile`: the variables are the identity). For prod, the job runs as the same service principal: `$env:BUNDLE_VAR_run_as_sp = $env:DATABRICKS_CLIENT_ID`, then the same commands with `-t prod`.
- Cleanup: `destroy` leaves the schema the job created (`cicd_dev`, `cicd_prod`): a workspace admin can `DROP SCHEMA ... CASCADE`, even though the service principal owns it. Revoke the grant when you finish: ``REVOKE USE CATALOG, CREATE SCHEMA ON CATALOG <your-catalog> FROM `<application-id>` ``.
- Not tested here: the federation policy (GitHub or Azure DevOps OIDC), the workflows, one service principal per environment.

### B. The identity (needs an account admin)
5. In Databricks, create two service principals, one for dev and one for prod, and give each only the permissions it needs on its workspace.
   Write down each **application ID** (the "client id") and each **numeric id**. Docs: https://docs.databricks.com/aws/en/admin/users-groups/manage-service-principals (account console: User management, Service principals tab, Add service principal). With the CLI: `databricks account service-principals create --display-name "<sp-name>" --profile <your-account-admin-profile>` ([reference](https://docs.databricks.com/aws/en/dev-tools/cli/reference/account-service-principals-commands))
6. Find your repository's real token subject. Repositories created, renamed or transferred from 15 July 2026 use numeric owner and repo IDs (the Databricks page says "on or after" 15 July 2026, the GitHub page says "after": do not rely on the date, read the real `sub`; the GitHub page recommends the `github/actions-oidc-debugger` action to print the claims).
   Read both pages and write down the exact string for each environment:
   - https://docs.databricks.com/aws/en/dev-tools/auth/provider-github
   - https://docs.github.com/en/actions/reference/security/oidc

   | Repository created | Subject for the `dev` environment |
   |---|---|
   | before 2026-07-15 (not opted in) | `repo:<org>/<repo>:environment:dev` |
   | from 2026-07-15, or opted in | `repo:<org>@<org-id>/<repo>@<repo-id>:environment:dev` |
7. Create one federation policy per service principal (account level). Issuer `https://token.actions.githubusercontent.com`, audience your account ID
   (Databricks' recommendation), subject from step 6 (`...:environment:dev` for the dev service principal, `...:environment:prod` for the prod one):
   ```
   databricks account service-principal-federation-policy create <sp-numeric-id> --profile <your-account-admin-profile> --json '{
     "oidc_policy": {
       "issuer": "https://token.actions.githubusercontent.com",
       "audiences": ["<your-account-id>"],
       "subject": "<exact-subject-from-step-6>"
     }
   }'
   ```
   The JSON shape comes from the docs page above; the command was not executed by the module author.

### C. The repository
8. Create a repository of your own and copy the lab into its root (`databricks.yml`, `resources/`, `src/`, `tests/`, `requirements-dev.txt`).
   Copy `ci/pr-validate.yml` and `ci/deploy-main.yml` into `.github/workflows/` of **that** repository.
9. In the repository, Settings > Environments, create `dev` and `prod`. In each:
   - variable `DATABRICKS_HOST` = that workspace URL; secret `DATABRICKS_CLIENT_ID` = that environment's service principal application ID.
   - `prod` only: variable `PROD_RUN_AS_SP` = the prod service principal application ID, and turn on **Required reviewers** (add yourself, and leave "Prevent self-review" off if you are alone).
10. Make sure the workspace catalog exists and the service principals can create a schema in it, or change the `catalog` default in `databricks.yml`.

### D. Watch it work
11. Create a branch, change something small (for example the `--rows` default in `src/orders_report.py`), push, open a pull request to `main`.
    Expected: the `pr-validate` workflow runs `test`, then `validate`. In the validate job log you see the CLI version, `Validation OK!` and the plan.
12. Break something on purpose (rename `environment: dev` to `environment: devv` in the workflow) and look at the failure: a new empty environment is created and the federated login fails because the subject no longer matches. Revert it.
13. Merge the pull request. Expected: `deploy-main` runs `deploy-dev` (deploy plus a smoke run of `orders_report`), then `deploy-prod` waits for your approval. Approve it, and check the prod job in the workspace.
14. Pin check: open `ci/*.yml` and confirm the `databricks/setup-cli@<tag>` line uses a release you looked up on https://github.com/databricks/setup-cli/releases (the file ships with an example tag).
15. Clean up, locally, with your own profile:
    ```
    databricks bundle destroy -t prod --profile <your-profile> --var="catalog=<your-catalog>" --var="run_as_sp=<sp-application-id>"
    databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
    ```
    Then drop the lab schemas in SQL (`DROP SCHEMA <catalog>.cicd_dev CASCADE;` and `DROP SCHEMA <catalog>.cicd_prod CASCADE;`: they hold the `orders` table, and `DROP SCHEMA` is `RESTRICT` by default, which refuses a non-empty schema) and delete the two service principals and the GitHub environments if you no longer need them.

## Notes
- "Expected" outputs are written from the docs and the bundle config, not pasted from a real run.
- `python scripts/validate_bundles.py` (in this Academy repo) checks `databricks.yml` against the CLI JSON schema. The lab's `run_as: service_principal_name: ${var.run_as_sp}` passed that schema check with CLI v1.14.0; a real deploy of it was not tested.
- The docs examples authenticate with a service principal token (`DATABRICKS_TOKEN` from a GitHub secret) or with OIDC. This lab uses OIDC because Databricks recommends it; if you cannot create a federation policy, OAuth M2M (client id and secret as environment secrets, `DATABRICKS_CLIENT_SECRET`) is the documented alternative: https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m
- The workflows are not tested in a live GitHub repository by the author. Read them before you trust them.
