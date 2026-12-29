# Theory recap: Welcome & setup

Checked against the live docs on 2026-12-22. Docs change: re-open the link before you rely on a detail.

## Key concepts
- **Free Edition** is a no-cost version of Databricks for students, educators and hobbyists; it replaced Community Edition, retired in 2025 ([docs](https://docs.databricks.com/aws/en/getting-started/free-edition)).
- It offers serverless compute only, and custom compute configurations are not supported ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
- The **Databricks CLI** is the tool that talks to your workspace from the terminal. Installation commands per OS are on the [install page](https://docs.databricks.com/aws/en/dev-tools/cli/install).
- **OAuth U2M** logs you in through the browser; the command is `databricks auth login --host <workspace-url>` ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
- A **profile** is a named set of connection settings in `.databrickscfg`; without a profile name the tools use `DEFAULT` ([profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
- A **bundle** has exactly one `databricks.yml` at its root, and the lifecycle is validate, deploy, run, destroy ([settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings), [lifecycle](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks)).

## Setup, step by step
1. Sign up from the Free Edition docs page. Sign-in is limited to email one-time code, Google or Microsoft ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Install the CLI: `winget install Databricks.DatabricksCLI` on Windows; `brew tap databricks/tap` and `brew install databricks` on macOS (Homebrew 6.0.0+ also needs `brew trust databricks/tap`); the curl script on Linux or WSL ([install](https://docs.databricks.com/aws/en/dev-tools/cli/install)).
3. Check with `databricks -v` ([install](https://docs.databricks.com/aws/en/dev-tools/cli/install)).
4. Log in: `databricks auth login --host <workspace-url> --profile <your-profile>` (`--profile` on `auth login` is described on the [auth-commands](https://docs.databricks.com/aws/en/dev-tools/cli/reference/auth-commands) page). You can accept the suggested profile name or type your own ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
5. List profiles with `databricks auth profiles` ([profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
6. Create a bundle with `databricks bundle init`. Default templates: `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs` ([templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)).
7. Run the four verbs: `validate`, `deploy`, `run`, `destroy` ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Best practices
- Prefer OAuth. The docs call personal access tokens legacy and recommend OAuth for user authentication ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
- Always write `--profile <your-profile>`. With no profile the tools use `DEFAULT` ([profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
- Secrets stay out of the repo. The docs say the profile file holds only non-secret configuration and the OAuth token goes by default to OS-native secure storage since CLI 1.0.0 ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
- Do not hard-code a CLI version in notes. The docs say bundles need v0.218.0 or above ([bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/)), the CLI releases are frequent and on the 1.x line ([releases](https://github.com/databricks/cli/releases)).
- Keep names and catalogs as bundle variables, set per target or with `--var` ([variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)).
- Use synthetic data in Free Edition: the docs say Databricks reserves the right to train on your data ([sign-up comparison](https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition)).

## Common pitfalls
- **Expired login.** OAuth tokens expire after one hour ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)). Log in again.
- **Wrong workspace.** No `--profile` means `DEFAULT` ([profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
- **Quota.** Over quota, compute is shut down for the rest of the day, sometimes the month; data and settings are kept ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). The docs give no quota number.
- **Job concurrency.** Max 5 concurrent job tasks per account, and one 2X-Small SQL warehouse ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
- **Commercial use and inactivity.** Free Edition is for non-commercial use, and inactive accounts may be deleted ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
- **Stale tutorials.** The bundle feature is now called Declarative Automation Bundles ([release note](https://docs.databricks.com/aws/en/release-notes/product/2026/march#databricks-asset-bundles-is-now-declarative-automation-bundles)); some docs pages still show old CLI numbers.
- **Destroy is permanent.** `bundle destroy` permanently deletes the deployed jobs, pipelines and artifacts ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## What the docs do not say (UNVERIFIED, test it)
- Whether the CLI and bundles work on Free Edition: the Free Edition pages do not mention them ([free edition](https://docs.databricks.com/aws/en/getting-started/free-edition), [limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). Unity Catalog is not named on those pages; the limits page only says one metastore per account.
- The interactive prompts and generated files of the default templates are not documented on the templates page ([templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)).
- Which wins between `--profile` and `DATABRICKS_CONFIG_PROFILE` is not stated on the pages we read ([profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).

## Quiz (5 questions, answers at the bottom)
1. Which compute type does Free Edition offer?
2. Name two things the docs say about using Free Edition data and use.
3. What does the CLI use if you pass no profile?
4. Which command logs you in with OAuth in the browser?
5. What does `databricks bundle destroy` remove?

**Answers.**
1. Serverless only ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Non-commercial use only; Databricks reserves the right to train on your data ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations), [comparison](https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition)).
3. The `DEFAULT` profile ([profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
4. `databricks auth login --host <workspace-url>` ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
5. Previously deployed jobs, pipelines and artifacts, permanently ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Official sources
- [Sign up for Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) and [limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- [Install the CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install), [CLI authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication), [config profiles](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)
- [Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/), [templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates), [lifecycle](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks), [bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
