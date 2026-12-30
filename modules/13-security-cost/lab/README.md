# Lab: a policy, a tag and a cost question (module 13)

You will deploy a **compute policy** (a bundle resource) and a tiny serverless job, then answer cost questions with SQL on `system.billing.usage`.
Synthetic only. Every command carries `--profile <your-profile>`: use a profile you created yourself (module 00). Never put a host, token or secret in this folder.

## Prerequisites
- Databricks CLI **1.14.0 or newer** (`cluster_policy` was added in 1.14.0 and needs the direct deployment engine, already set in `databricks.yml`). Check `databricks -v`.
- Permission to create compute policies (the docs say workspace admins manage policies) and a group for `CAN_USE`. The default group name is `data-engineers`; use `--var="team_group=<your-group>"` on every command if yours differs.
- For the SQL part: `SELECT` on `system.billing.usage` (account admins have it by default; others must be granted `USE CATALOG` on `system`, `USE SCHEMA` and `SELECT`). To enable the billing schema an account admin or metastore admin runs `databricks system-schemas enable <metastore-id> <schema-name> --profile <your-profile>`, with the schema name copied from `databricks system-schemas list <metastore-id> --profile <your-profile>` (the CLI page does not say where to read the metastore id).
- Free Edition: the docs do not mention policies, budgets, system tables or service principals, and there is no account console. Observed 2026-12-29 on a personal workspace (docs/LAB_TEST_LOG.md, row 41): the policy and the job deploy and the job runs; the group `data-engineers` does not exist there (only `admins` and `users` did), so the deploy fails on the policy permission unless you pass `--var="team_group=users"`; `system.billing.usage` is readable. Steps 8 to 12 (waiting for billing rows, prod service principal, secrets) were not run.
- No prices, DBU rates or quotas are used. Look them up in the docs and your contract if you need them.

## Steps

1. `cd modules/13-security-cost/lab`
2. Read `databricks.yml`, `resources/policy.yml`, `resources/job.yml`. Find: the policy rules, the `CAN_USE` group, the `cost_center` variable, the two targets.
3. Validate:
   ```
   databricks bundle validate -t dev --profile <your-profile>
   ```
   Expected: a short summary and `Validation OK!` (wording varies by CLI version).
4. See what would happen:
   ```
   databricks bundle plan -t dev --profile <your-profile>
   ```
   Expected: the policy and the job are listed as resources to create.
5. Deploy:
   ```
   databricks bundle deploy -t dev --profile <your-profile>
   ```
   Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test). In the workspace, under Compute > Policies, you find `angel-jobs-policy` (development mode may add a `[dev <you>]` prefix to names).
6. Open the policy and check the two rules: auto-termination is limited to a maximum of 60 minutes, and the `cost_center` tag only accepts the two allowed values. Try to create classic compute with the policy and a different tag value: the UI should not allow it. (If you have no permission to create compute, skip the try.)
7. Run the job to produce a little usage:
   ```
   databricks bundle run tagged_job -t dev --profile <your-profile>
   ```
   Expected: a run URL and a finished run; the log prints one line.
8. Wait. Billing records typically appear within 12 hours.
9. In a SQL editor open `sql/cost_questions.sql` and run Q1 (usage per SKU), Q3 (usage per `job_id`). Find the job id of `sc13_tagged_job` in its URL or via `databricks bundle summary -t dev --profile <your-profile>`.
10. Run Q2 (by `cost_center`). It returns rows only where the tag reaches billing: custom tags on classic compute, or the tags of a serverless usage policy (Public Preview, created by a workspace admin). Whether the job-level `tags` key reaches `custom_tags` is NOT confirmed in the docs, so treat an empty result as a finding, not a bug.
11. Production target (optional, needs admin rights and a service principal):
    - Create a service principal (docs: https://docs.databricks.com/aws/en/admin/users-groups/manage-service-principals; CLI: `databricks account service-principals create --display-name "<sp-name>" --profile <your-account-admin-profile>`) and give your user the Service Principal User role.
    - In `databricks.yml` replace the prod `run_as` with `service_principal_name: "<application-id>"`.
    - `databricks bundle validate -t prod --profile <your-profile>` then deploy and run.
    Expected: the job runs as the service principal, and `identity_metadata.run_as` in the billing table shows it on later usage.
12. Secrets (optional): create a scope and a secret in the UI or with the CLI (`databricks secrets create-scope <scope> --profile <your-profile>`, `databricks secrets put-secret <scope> <key> --profile <your-profile>`), grant `READ` to your group (`databricks secrets put-acl <scope> <your-group> READ --profile <your-profile>`), and read it in a notebook with `dbutils.secrets.get`. Print it and look at the output: then read the docs on why redaction is not a security boundary.
13. Clean up:
    ```
    databricks bundle destroy -t dev --profile <your-profile>
    ```
    Expected: a confirmation prompt, then the policy and the job are removed. Delete any secret scope (`databricks secrets delete-scope <scope> --profile <your-profile>`) or service principal you created.

## Check yourself
- Which rule stops someone from running a cluster that never terminates?
- Why do you sum and filter with `HAVING ... != 0` in the billing queries?
- Which identity does the prod job run as, and who can change it?

Docs: [policy reference](https://docs.databricks.com/aws/en/admin/clusters/policy-definition), [bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [billing table](https://docs.databricks.com/aws/en/admin/system-tables/billing), [run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as).
