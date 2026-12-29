# Lab: setup and your first hello bundle

You will install the Databricks CLI, log in with OAuth under a profile name you choose, and deploy a tiny **hello job** with a bundle.
No data is read or written. Every command carries `--profile <your-profile>`: replace the placeholder with the profile name you create in step 3.
Never paste a host, token or secret into a file in this folder, and never open `.databrickscfg`.

## Prerequisites
- A browser and a terminal.
- A workspace. For learners: Databricks Free Edition (sign up from https://docs.databricks.com/aws/en/getting-started/free-edition).
- Free Edition and the CLI/bundles: the docs do not mention them (UNVERIFIED). The documented limits (serverless only, 5 concurrent job tasks)
  fit this lab, but your own run is the test. Note the result and tell the maintainers.
- **Standalone: no base bundle needed.** This lab uses no layer schema (`landing`, `bronze`, ...). It writes only to its own schema `<env_prefix>sandbox_m00` (dev: `dev_sandbox_m00`, prod: `sandbox_m00`; see [the naming standard](../../../docs/NAMING_STANDARD.md)). The job only prints `catalog` and `schema`; it creates nothing in Unity Catalog.
- Optional: fill your `academy.config.yml` once and run `python scripts/academy_config.py --apply` (repo root): it writes `catalog` and `env_prefix` for this lab, so you do not type `--var`. With the defaults (`workspace`, `dev_`) you need neither.

## Steps

1. Sign up for Free Edition (or get a workspace URL from your admin). Open the workspace and copy the address, which is `<workspace-url>`.
   Read the limits page once: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
2. Install the CLI (https://docs.databricks.com/aws/en/dev-tools/cli/install):
   - Windows: `winget install Databricks.DatabricksCLI`
   - macOS: `brew tap databricks/tap`, `brew trust databricks/tap` (Homebrew 6.0.0+), `brew install databricks`
   - Linux / WSL: `curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh`

   Open a new terminal and run `databricks -v`. Expected: a version number. Bundles need v0.218.0 or above.
3. Log in with OAuth and a profile name of your choice:
   ```
   databricks auth login --host <workspace-url> --profile <your-profile>
   ```
   Expected: the browser opens, you sign in, the terminal confirms the login. You may be offered a suggested profile name: accept it or type your own.
4. List your profiles: `databricks auth profiles`. Expected: your profile name appears.
5. Optional, in a scratch folder outside this repo: `databricks bundle init default-minimal`. Read the prompts, answer them, open the generated
   `databricks.yml`. The docs do not list the prompts, so what you see is the reference.
6. Go to the lab folder: `cd modules/00-welcome/lab`. Read `databricks.yml`, then `resources/hello_job.yml`, then `src/hello.py`.
   Find: the variables, the two targets, the job.
7. Validate (no deployment):
   ```
   databricks bundle validate -t dev --profile <your-profile>
   ```
   Expected: a short summary (name, target, workspace, user, path) and `Validation OK!`.
8. Deploy to dev:
   ```
   databricks bundle deploy -t dev --profile <your-profile>
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test). The job is named `[dev <your-short-name>] academy_hello_job` (development mode adds the prefix).
   The default workspace path is `~/.bundle/hello_academy/dev`.
9. Run it:
   ```
   databricks bundle run hello_job -t dev --profile <your-profile>
   ```
   Expected: a run URL, then success. The task log shows `Hello from the Academy! target=dev ...` and the user who ran it.
10. Change a variable on the fly: redeploy with the new value, then rerun (the job reads the variable at deploy time):
    ```
    databricks bundle deploy -t dev --profile <your-profile> --var="greeting=Ciao"
    databricks bundle run hello_job -t dev --profile <your-profile>
    ```
    Expected: the log shows `Ciao!`.
11. Clean up. `destroy` asks for confirmation and permanently deletes the deployed jobs, pipelines and artifacts of that target:
    ```
    databricks bundle destroy -t dev --profile <your-profile>
    ```
    That removes everything this lab created (the job and its files in the workspace). The job creates no schema and no table, so there is nothing else to drop.
12. Check yourself: what happens if you leave out `--profile`? (See the quiz in the theory page.)

## Notes
- "Expected" outputs are written from the docs and the bundle config, not pasted from a real run: wording may differ by CLI version.
- Prod target: production mode validates that `run_as` and `permissions` are set. The lab uses your own user to stay simple; module 11 covers service principals.
- `python scripts/validate_bundles.py` checks `databricks.yml` against the CLI JSON schema. `resources/*.yml` is merged at `bundle validate` time.
- Schema check done with CLI v1.14.0 (older than the docs' latest 1.x). No keys were dropped.
