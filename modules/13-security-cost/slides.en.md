<!-- slide title | eyebrow: 13 - Operate -->
# Who may do what, <span class="accent">and who pays for it</span>

Compute policies, tags, billing tables, secrets and run-as identities, before the invoice arrives.

Note: About 55 minutes. Cast: Sara, junior data engineer at DataDevilAngel (fictional), and Gigi, the legacy script. No prices, DBU rates or quotas appear in this module on purpose: they change and they depend on your contract. Everything factual links to the official docs; the lab uses synthetic data only.

<!-- slide dark | eyebrow: The Return - Canto 5 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_VII -->
<p class="canto-verse">Qui vid’i’ gente più ch’altrove troppa,<br>e d’una parte e d’altra, con grand’urli,<br>voltando pesi per forza di poppa.</p>

<small>Dante, Inferno VII, 25-27</small>

**Remake:** La policy è la guardia vigilante,<br>ogni spesa ha il suo tag e il suo padrone,<br>il budget suona, ma non è un idrante.<br>Il job in prod non gira per persone:<br>ha un nome suo; se Sara se ne va<br>tutto prosegue senza esitazione.

<small>*Gloss (ours): The policy is the watchful guard, every expense has its tag and its owner, the budget rings but is not a fire hydrant. The prod job does not run as a person: it has a name of its own; if Sara leaves, everything carries on without hesitation.*</small>

Rubedo, the reddening: security and cost.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/admin/usage/ -->
## Sara's mission

<p class="mission">The cloud bill at DataDevilAngel doubled since the team grew. The boss asks three questions: which job did it, who ran it, and why is a password sitting in a notebook?</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Today
Everyone creates whatever compute they like. Nothing is tagged. Jobs run as Sara.
</div>
<div class="card" markdown="1">
#### 😇 Goal
Guard rails on compute, tags on usage, a SQL answer to "who paid for this", and a prod job with its own identity.
</div>
</div>

<div class="joke" markdown="1">
Gigi has an unlimited budget. It is called "Sara's weekend".
</div>

Note: The docs frame cost management as a set of tools (policies, tags, budgets, system tables, dashboards). We walk through them in the order Sara needs them.

<!-- slide light | eyebrow: 02 - Map | src: https://docs.databricks.com/aws/en/admin/usage/, https://docs.databricks.com/aws/en/security/ -->
## Four questions, four toolboxes

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧱 What may be created?
Compute policies
</div>
<div class="card" markdown="1">
#### 🏷️ Whose usage is it?
Tags and serverless usage policies
</div>
<div class="card" markdown="1">
#### 🔎 How much, who, when?
Billing system tables, budgets, dashboards
</div>
<div class="card" markdown="1">
#### 🔐 Who is allowed in?
Secrets, service principals, `run_as`, permissions
</div>
</div>

Note: The cost overview page lists exactly these tools. The security hub has its own sections: authentication and access control, networking, data security and encryption, secret management, compliance. This module touches the parts a data engineer owns day to day.

<!-- slide light | eyebrow: 03 - Compute | src: https://docs.databricks.com/aws/en/compute/choose-compute, https://docs.databricks.com/aws/en/compute/serverless/ -->
## Serverless or classic? The docs have a table

| Workload | Serverless | Classic |
|---|---|---|
| Jobs | "Recommended for most automated workloads" | Jobs compute: for non-SQL jobs needing custom cluster settings serverless lacks |
| Pipelines | Recommended for most automated workloads | When a feature is not in serverless, or legacy Hive metastore |
| Notebooks | Generally recommended | All-purpose: e.g. RDD APIs or R |

- Serverless: Databricks manages the infrastructure, no provisioning in your cloud account.
- Classic all-purpose for automated jobs: "Generally avoid".

<div class="callout tip" markdown="1">
Before you move a job, read the serverless limitations page. R is not supported, for one.
</div>

Note: Wording from the compute selection page. The serverless overview does not explain billing in prose, so we say nothing about how serverless is billed beyond "query system.billing.usage". Which is cheaper depends on the workload: measure it (the "which job did it" slide).

<!-- slide light | eyebrow: 04 - Policies | src: https://docs.databricks.com/aws/en/admin/compute-policies/, https://docs.databricks.com/aws/en/admin/clusters/policies -->
## A compute policy is a guard rail

<div class="flow" markdown="1">
<span class="step">Admin writes policy</span><span class="arrow">→</span><span class="step gold">Grants it to a group</span><span class="arrow">→</span><span class="step">User creates compute</span><span class="arrow">→</span><span class="step">Only allowed settings</span>
</div>

- "Control who can create compute and which configurations they can use." Classic policies cover all-purpose and jobs compute.
- Workspace admins can use every policy. Others need to be granted one.
- A user with no policy sees no policy dropdown.
- Serverless compute policies exist but are Private Preview: not in this module.

<div class="joke" markdown="1">
A policy is a halo: it keeps the wings tidy. Nobody flies a 400-node cluster if the rules say no.
</div>

Note: Do not confuse compute policies with serverless usage policies (the tags slide): the docs call these a separate concept with a separate policy ID. Max compute resources per user is a policy setting, but Databricks does not proactively terminate resources to keep the limit.

<!-- slide light | eyebrow: 05 - Rules | src: https://docs.databricks.com/aws/en/admin/clusters/policy-definition, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Rules in a policy, and a policy in a bundle

```yaml
resources:
  cluster_policies:
    angel_jobs_policy:
      name: angel-jobs-policy
      max_clusters_per_user: 2
      definition: |
        {
          "autotermination_minutes": { "type": "range", "maxValue": 60, "defaultValue": 30 },
          "custom_tags.cost_center": { "type": "allowlist", "values": ["datadevilangel-dev", "datadevilangel-prod"] }
        }
      permissions:
        - level: CAN_USE
          group_name: data-engineers
```

Rule types: `fixed`, `forbidden`, `allowlist`, `blocklist`, `regex`, `range`, `unlimited`. Tags: `custom_tags.<name>`.

Note: `cluster_policy` is a bundle resource since CLI 1.14.0 and needs the direct deployment engine (set bundle.engine: direct). Only CAN_USE is supported in permissions. defaultValue is not applied to clusters created through the Clusters API unless apply_policy_default_values is true. This is the lab bundle.

<!-- slide light | eyebrow: 06 - Tags | src: https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags, https://docs.databricks.com/aws/en/admin/usage/budget-policies -->
## Tags: put a name on every cent

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🖥️ Classic compute
Custom tags on compute, pools and warehouses. Compute policies can enforce them. They propagate to usage.
</div>
<div class="card" markdown="1">
#### ☁️ Serverless
Serverless usage policies add tags to the usage of assigned users. Tags land in `custom_tags`. Public Preview.
</div>
</div>

- Keys and values: letters, numbers and `+ - = . , _ : @`. No spaces, no `/`.
- A custom tag with a default tag's key gets an `x_` prefix.

<div class="callout warn" markdown="1">
Usage policies do not tag classic compute, and a change applies only to usage that starts after it.
</div>

Note: Do not use the key Name on a cluster: the docs warn that changing it stops Databricks tracking the cluster. A user with one usage policy gets it automatically; with several they choose. Creating them needs a workspace admin.

<!-- slide light | eyebrow: 07 - Budgets | src: https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/admin/usage/ -->
## Budgets: a smoke alarm, not a sprinkler

<div class="flow" markdown="1">
<span class="step">Account admin creates budget</span><span class="arrow">→</span><span class="step">Scope: workspaces, tags</span><span class="arrow">→</span><span class="step gold">Threshold</span><span class="arrow">→</span><span class="step">Email</span>
</div>

- Budgets "monitor usage across your account". Account admins create and manage them (workspace admins only for budgets scoped to their workspaces, via Governance Hub).
- Up to four monthly thresholds, each can email.
- They ignore credits and negotiated discounts.
- "Block usage" exists only for Unity Gateway budgets. Rate limits on serverless are not a hard cap either.

<div class="callout danger" markdown="1">
Do not treat a budget as an absolute spend cap. The docs say so.
</div>

Note: Email can lag usage. Webhook triggers are Beta. Usage dashboards (account console) are another view; their access follows grants on the system.billing tables.

<!-- slide light | eyebrow: 08 - System tables | src: https://docs.databricks.com/aws/en/admin/system-tables/billing -->
## `system.billing.usage`: the receipts

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧾 Who and what
`sku_name`, `usage_date`, `usage_quantity`, `usage_unit`, `custom_tags`, `billing_origin_product`
</div>
<div class="card" markdown="1">
#### 🔗 Which job
`usage_metadata.job_id`, `job_run_id`, `dlt_pipeline_id`, `warehouse_id`, `cluster_id`
</div>
<div class="card" markdown="1">
#### 👤 Which identity
`identity_metadata.run_as`, `owned_by`, `created_by`
</div>
</div>

- Records typically show up within 12 hours (the serverless FAQ says up to 24 hours: expect a delay).
- Corrections add a RETRACTION and a RESTATEMENT row: **sum, then drop zeros**.

Note: job_id and job_run_id are only populated for serverless jobs and jobs compute, not all-purpose. The old budget_policy_id field is deprecated in favour of usage_policy_id. Permissions: USE CATALOG on system, USE SCHEMA, SELECT. Account admins have access by default. Querying is free, the compute you use is not.

<!-- slide dark | eyebrow: 09 - Watch it happen 1 | src: https://docs.databricks.com/aws/en/admin/system-tables/billing -->
## Live: "which job did it?"

<div class="terminal" markdown="1">
SELECT usage_metadata.job_id, usage_date, SUM(usage_quantity) AS quantity

FROM system.billing.usage

GROUP BY usage_metadata.job_id, usage_date

HAVING SUM(usage_quantity) != 0

ORDER BY quantity DESC;
</div>
{: .fragment }

<div class="terminal" markdown="1">
job_id | usage_date | quantity

(one row per job and day: yours, synthetic in this lab)
</div>
{: .fragment }

<div class="joke" markdown="1">
The query is shorter than the meeting about it.
</div>
{: .fragment }

Note: Same shape as the docs sample (SUM plus HAVING usage_quantity != 0), grouped by day. Output is illustrative, not captured. Run it in the SQL editor. No prices here: to turn quantity into money the docs point to list_prices, and discounts are not in it, so we leave that to finance.

<!-- slide light | eyebrow: 10 - Secrets | src: https://docs.databricks.com/aws/en/security/secrets/, https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes -->
## Secrets: out of the notebook, into a scope

<div class="terminal" markdown="1">
$ databricks secrets create-scope choir --profile &lt;your-profile&gt;

$ databricks secrets put-acl choir data-engineers READ --profile &lt;your-profile&gt;
</div>

```python
password = dbutils.secrets.get(scope="choir", key="db_password")
```

<div class="callout warn" markdown="1">
Permissions apply to the whole scope, not to one secret. Redaction is attempted, only for literal values, and the docs say it cannot fully stop users from seeing secrets. Scope names are readable by everyone in the workspace.
</div>

Note: Docs list two stores: workspace secret scopes and Unity Catalog secrets. The put-secret command and the Spark config reference form {{secrets/scope/key}} are on the docs pages; the latter is Public Preview and secrets are not redacted from the driver stdout and stderr logs. Values returned by REST API and CLI are not redacted.

<!-- slide light | eyebrow: 11 - Identities | src: https://docs.databricks.com/aws/en/admin/users-groups/service-principals, https://docs.databricks.com/aws/en/dev-tools/bundles/run-as -->
## Who runs the job? Not Sara

<div class="flow" markdown="1">
<span class="step">Sara deploys</span><span class="arrow">→</span><span class="step gold">run_as: service principal</span><span class="arrow">→</span><span class="step">Job runs with its own identity</span>
</div>

```yaml
targets:
  prod:
    mode: production
    run_as:
      service_principal_name: "<application-id>"
```

- A service principal is an identity for automation and API-only access.
- Run as one and the job does not fail when a person leaves.
- Top-level and target `run_as` take `user_name` or `service_principal_name`, not groups (a job's own `run_as` can also take `group_name`). Non-admins can only set their own email.

Note: Docs call a service principal for production the most secure way. The page does not say mode production requires one. The user who sets it needs the Service Principal User role; the manager role does not inherit it. The lab uses your own user so it runs without admin rights.

<!-- slide light | eyebrow: 12 - Least privilege | src: https://docs.databricks.com/aws/en/dev-tools/bundles/permissions, https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ -->
## Least privilege, bundle edition

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📜 Bundle permissions
Top level: `CAN_VIEW`, `CAN_MANAGE`, `CAN_RUN`. Principal: `user_name`, `group_name` or `service_principal_name`.
</div>
<div class="card" markdown="1">
#### 🎯 Resource level
A job has its own levels (e.g. `CAN_MANAGE_RUN`). Resource-level wins over top-level.
</div>
<div class="card" markdown="1">
#### 🗄️ Data side
Unity Catalog grants: `USE CATALOG`, `USE SCHEMA`, `SELECT`. Owners have all privileges on their objects.
</div>
</div>

<div class="callout tip" markdown="1">
Our advice, not a docs rule: grant to groups, give each identity only what its job needs.
</div>

Note: Same-level entries combine to the highest level. Some resource levels cannot be applied through the top-level mapping. The docs examples grant to groups; the phrase least privilege is not on the privileges page, so it stays our recommendation.

<!-- slide dark | eyebrow: 13 - Watch it happen 2 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Live: deploy the policy

<div class="terminal" markdown="1">
$ cd modules/13-security-cost/lab

$ databricks bundle validate -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile &lt;your-profile&gt;

Deployment complete!   (wording varies by CLI version)
</div>
{: .fragment }

<div class="terminal" markdown="1">
Workspace > Compute > Policies: angel-jobs-policy
</div>
{: .fragment }

Note: Needs a CLI with the direct engine and permission to create policies (a workspace admin, per the docs). The group in the CAN_USE entry must exist: change the team_group variable otherwise. Output illustrative.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes, https://docs.databricks.com/aws/en/admin/usage/budget-policies, https://docs.databricks.com/aws/en/admin/system-tables/billing -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🚨 "We have a budget"
It sends email. It is not a cap.
</div>
<div class="card" markdown="1">
#### ➕ Summing the wrong rows
Corrections add RETRACTION and RESTATEMENT rows. She dropped the zero filter and counted twice.
</div>
<div class="card" markdown="1">
#### 🏷️ Tags that never arrived
A usage policy only tags serverless usage that starts after the change.
</div>
<div class="card" markdown="1">
#### 🔑 "Redacted, so safe"
Redaction is best effort. Whole-scope permissions mean one reader reads all.
</div>
</div>

<div class="joke" markdown="1">
Moral: the cheapest job is the one nobody can start by accident.
</div>

Note: Each card maps to a documented behaviour. Ask the room which one they have already met.

<!-- slide dark | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Mini quiz

1. A correction hits `system.billing.usage`. How do you get the right quantity?
2. Can a standard budget stop the spend?
3. What must be set to deploy a `cluster_policy` resource?

Note: Answers on the next slide.

<!-- slide light | eyebrow: 16 - Answers | src: https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Answers

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`SUM(usage_quantity)` and `HAVING ... != 0`: the retraction cancels the original.
</div>
<div class="card" markdown="1">
#### 2
No. It emails. "Block usage" is only for Unity Gateway budgets.
</div>
<div class="card" markdown="1">
#### 3
The direct deployment engine (`bundle.engine: direct`), CLI 1.14.0 or newer.
</div>
</div>

Five more questions are on the theory page.

Note: Full 5-question quiz with answers in theory.en.md.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/admin/usage/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Budget Guardian Angel
- You can explain and define a compute policy, also as a bundle resource.
- You can answer "which job, who, when" from the billing system tables.
- You can keep secrets and identities out of the way of trouble: scopes, `run_as`, permissions.
- Next: lab README, the theory page, then module 12 (audit) and 11 (CI/CD). Gigi has finally received a halo (and a tag).
</div>

Note: Same outcomes as module.yml.
