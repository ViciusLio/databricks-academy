# Theory recap: CI/CD with GitHub Actions

Declarative Automation Bundles (DABs, formerly Databricks Asset Bundles) are, in the docs' words, the recommended approach to CI/CD on Databricks. This page covers running them from GitHub Actions.
Every claim links to the official page it comes from. Checked 2026-12-22. Draft: not yet reviewed by a second person. The GitHub Actions page of the Databricks docs is labelled **Public Preview**.

## Key concepts

- **The flow.** Version code in Git, develop and test, build, deploy with bundles using a tool such as GitHub Actions, test, run with `databricks bundle run`, monitor. [CI/CD on Databricks](https://docs.databricks.com/aws/en/dev-tools/ci-cd)
- **Core principles.** Version control everything, automate testing (unit tests, `bundle validate`), define infrastructure as code, parameterize instead of hardcoding, isolate environments with separate workspaces. [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **The simple bundle workflow.** Compile and test on a pull request or a commit to main, run `databricks bundle validate`, then `databricks bundle deploy`. Databricks recommends a trunk-based branching strategy and versioned artifacts such as Git commit hashes. [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **The action.** `databricks/setup-cli` is a composite action that sets up the CLI; the workflow files go in `.github/workflows`. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Versions.** `@main` is the latest CLI, `@<release tag>` (for example `@v1.32.0`) or `with: version:` fixes one. [setup-cli README](https://github.com/databricks/setup-cli)
- **Commands in CI.**
  - `bundle validate` checks the configuration is syntactically correct and warns about properties not in the schema. The sample output includes the workspace host and user, so we assume the job needs an identity (our reading of the sample, not a stated requirement). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
  - `bundle plan` shows the actions a deploy would perform and changes nothing. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
  - `bundle deploy -t <target>` deploys; without `-t` the default target is used. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Which target?** The docs examples also show the `DATABRICKS_BUNDLE_TARGET` environment variable, which the CLI uses when you do not pass `-t`. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Service principals.** A service principal is an identity for automated tools. It has its own permissions, can be disabled or deleted without affecting users, and keeps working when a person leaves. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
- **Authentication options.** Databricks recommends OAuth M2M over personal access tokens for CI/CD, and recommends workload identity federation because it removes the need for Databricks secrets. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals), [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **OAuth M2M secrets.** Up to five OAuth secrets per service principal, unused ones deleted after 90 days. The maximum lifetime (365 days) and a 14-day default lifetime apply on dated rules, and until 15 March 2027 the maximum for existing accounts is longer: read the page. [OAuth M2M](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m)
- **OIDC federation, the policy.** Issuer `https://token.actions.githubusercontent.com`; audience: Databricks recommends your account ID; entity type: Databricks recommends Environment; subject: matched exactly against the token's `sub`. Created at account level with `databricks account service-principal-federation-policy create`. [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
- **OIDC federation, the workflow.** `permissions: id-token: write`, plus `DATABRICKS_AUTH_TYPE: github-oidc`, `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID` (the service principal application ID). [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
- **The subject format changed.** Repositories created, renamed or transferred on or after 15 July 2026 include numeric organization and repository IDs, for example `repo:octo-org@123456/octo-repo@456789:environment:prod`. Earlier repositories use `repo:<org>/<repo>:environment:prod` unless they opt in. The immutable format is not available on GitHub Enterprise Server. [Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github), [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
- **Pull requests and the subject.** The `sub` contains `pull_request` only when the job does not reference an environment. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
- **GitHub environments.** A job that references an environment must pass its protection rules before it runs or reads its secrets. Rules include required reviewers (up to 6, one approval is enough), prevent self-review and deployment branch rules. Environment secrets and variables are only available to jobs using the environment. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Pipeline tests (Beta).** `databricks pipelines test` can gate a pull request on pipeline unit tests; it needs CLI v1.27.0 or above and the Beta enabled by your account team. Not used in this module. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)

## Best practices

- **One workflow per job in life.** Pull request: tests, `validate`, `plan`. Push to main: deploy. (Our design; the docs show the same split.) [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Federation first, secret second.** Use OIDC if you can; fall back to OAuth M2M with the secret in GitHub encrypted secrets, never in the file body. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
- **Name the environment on every job that talks to Databricks.** The subject becomes `...:environment:<name>`, one stable value per target, and protection rules apply. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc), [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **One service principal per target** so the dev robot cannot touch prod. (Our recommendation.) [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
- **Pin the CLI** with a release tag or `version:` and bump it on purpose. (The docs' JAR example pins a tag with the comment "Pin to a specific version".) [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github), [setup-cli README](https://github.com/databricks/setup-cli)
- **Cheapest check first:** unit tests, then `validate`, then `plan`, then a dev deploy and a smoke run. [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **Put host and identity outside the YAML.** Host as an environment variable, client id as an environment secret, as in the docs example. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Require a reviewer on `prod`** and restrict which branches may deploy to it. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Serialize deployments** with a `concurrency` group; the docs examples use one. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Locally keep `--profile <your-profile>`**; in CI the identity comes from `DATABRICKS_*` variables, not from a profile file. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Common pitfalls

- **Wrong subject.** Databricks compares the subject exactly. A repo created or renamed after 15 July 2026 needs the ID form; old blog posts show the name-only form. Read the real token's `sub` if in doubt. [Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github), [GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **Boundary day.** Databricks says "on or after July 15, 2026", GitHub says "after July 15, 2026" for new repositories. UNVERIFIED which is exact for a repo created that very day: check its token. [Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github), [GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **PR job without an environment.** Its `sub` mentions `pull_request`, so a policy written for `environment:dev` does not match. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
- **Missing `id-token: write`.** The job cannot request the OIDC token. [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
- **Environment typos create new, empty environments** with no protection rules; anyone who can edit workflows can create one, only admins configure it. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Plan limits.** Environment protection rules and secrets in private repositories need a paid GitHub plan; check the page for yours. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **`@main` drift.** The same workflow can run a different CLI next week. [setup-cli README](https://github.com/databricks/setup-cli)
- **No keyboard in CI.** `--auto-approve` skips interactive approvals; `--force` overrides validations such as the Git branch check; `--force-lock` is only for a stale lock after a crash. Use them knowingly, after reading the plan. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Renaming a bundle or changing the target** in CI creates a new deployment, not an update (`root_path` is the identity). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Free Edition.** The docs say it has no access to the account console or account-level APIs, and do not mention the CLI, bundles or service principals. The federation policy is an account-level command, so we expect it cannot be created there (UNVERIFIED, not tested). [Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- **Preview label.** The GitHub Actions page is Public Preview. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)

## Quiz (5 questions, answers at the bottom)

1. Name the three environment variables the Databricks docs set for GitHub OIDC login.
2. A job references `environment: prod`. What does the token's `sub` look like for a repository created before 15 July 2026?
3. Why does a pull request job that has no `environment:` break a policy written for `environment:dev`?
4. Name two reasons to use a service principal instead of your own user in CI.
5. What does `databricks bundle plan` do, and what does it change?

**Answers.**
1. `DATABRICKS_AUTH_TYPE` (`github-oidc`), `DATABRICKS_HOST` and `DATABRICKS_CLIENT_ID`. [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
2. `repo:<org>/<repo>:environment:prod`. [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
3. Without an environment the `sub` contains `pull_request`, not `environment:dev`, and the match is exact. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
4. Any two of: own permissions independent of users, can be disabled or deleted without affecting users, keeps working when a person leaves, users keep their own tokens away from the CI platform. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
5. It builds the bundle and shows the actions a deploy would perform; it changes nothing. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Official sources

- https://docs.databricks.com/aws/en/dev-tools/ci-cd
- https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows
- https://docs.databricks.com/aws/en/dev-tools/ci-cd/github
- https://docs.databricks.com/aws/en/dev-tools/auth/provider-github
- https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m
- https://docs.databricks.com/aws/en/dev-tools/auth/service-principals
- https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
- https://github.com/databricks/setup-cli
- https://docs.github.com/en/actions/reference/security/oidc
- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
