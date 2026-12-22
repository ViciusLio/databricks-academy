# Theory recap: Security and cost

Cost and security share one idea: decide in advance who may create what, label it, and keep receipts. Every claim links to the official page it comes from. Checked 2026-12-22. Independently reviewed on 2026-12-22; the lab was not executed. No prices, DBU rates or quotas appear here: look them up in the docs and in your own contract.

## Key concepts

- **Cost tools.** The docs list: Governance Hub cost page (Beta), system tables, tags, serverless usage policies (Preview), serverless rate limits (Beta, "do not impose a hard cap"), budgets, usage dashboards, compute policies. [Cost management tools](https://docs.databricks.com/aws/en/admin/usage/)
- **Serverless vs classic.** Serverless is Databricks-managed, available by default in most workspaces. For jobs and pipelines the docs recommend it for most automated workloads; classic jobs compute is for non-SQL jobs that need cluster settings serverless lacks; all-purpose compute for automated jobs: "Generally avoid". [Serverless](https://docs.databricks.com/aws/en/compute/serverless/) · [Compute selection](https://docs.databricks.com/aws/en/compute/choose-compute) · [Limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Compute policies.** Let workspace admins control who can create compute and which configurations they can use. Classic policies cover all-purpose and jobs compute; serverless compute policies are Private Preview. Non-admins must be granted a policy; "Max compute resources per user" does not proactively terminate resources. [Compute policies](https://docs.databricks.com/aws/en/admin/compute-policies/) · [Create and manage](https://docs.databricks.com/aws/en/admin/clusters/policies)
- **Policy rules.** Types: `fixed` (optionally `hidden`), `forbidden`, `allowlist`, `blocklist`, `regex`, `range`, `unlimited`; `defaultValue` for limiting types; tag rules use `custom_tags.<tag-name>`. [Policy reference](https://docs.databricks.com/aws/en/admin/clusters/policy-definition)
- **Policy as a bundle resource.** `cluster_policies` (CLI 1.14.0+, direct deployment engine only) with `definition`, `name`, `max_clusters_per_user`, `permissions` (`CAN_USE`), `policy_family_id` and more. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Tags.** Default and custom tags; custom tags propagate to usage; allowed characters are letters, numbers and `+ - = . , _ : @`; compute policies enforce them on classic compute. [Tags](https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags)
- **Serverless usage policies** (Public Preview). Tags applied to serverless usage of assigned users; propagate to `custom_tags` in `system.billing.usage`; do not tag classic compute. [Usage policies](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
- **Budgets.** Monitor usage; account admins create them; up to four monthly thresholds with email; ignore credits and discounts; "Block usage" only for Unity Gateway budgets. [Budgets](https://docs.databricks.com/aws/en/admin/account-settings/budgets)
- **Billing system tables.** `system.billing.usage` has `custom_tags`, `usage_quantity`, `usage_metadata` (job, pipeline, warehouse, cluster ids), `identity_metadata`, `record_type`. Typically available within 12 hours. Corrections add RETRACTION and RESTATEMENT rows. [Billing table](https://docs.databricks.com/aws/en/admin/system-tables/billing) · [System tables](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Secrets.** Workspace secret scopes or Unity Catalog secrets. Permissions are per scope; scope names are visible to all workspace users; redaction is attempted and not a full prevention. [Secrets](https://docs.databricks.com/aws/en/security/secrets/) · [Workspace scopes](https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes)
- **Service principals and run_as.** A service principal is an identity for automation. `run_as` separates the deploy identity from the run identity. [Service principals](https://docs.databricks.com/aws/en/admin/users-groups/service-principals) · [Run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as)
- **Permissions in bundles.** Top level `CAN_VIEW`, `CAN_MANAGE`, `CAN_RUN`; resource-level overrides top level. [Permissions](https://docs.databricks.com/aws/en/dev-tools/bundles/permissions)

## Best practices

- **Policy first, then policy per team.** Give each team a group and a policy; make the cost tag a policy rule so it cannot be forgotten. [Tags](https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags)
- **Prefer serverless for automated jobs unless a documented limitation blocks you.** Check the limitations page before moving. [Compute selection](https://docs.databricks.com/aws/en/compute/choose-compute)
- **Tag everything that spends.** Classic compute: custom tags. Serverless: usage policies (Preview). [Usage policies](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
- **Query receipts, not guesses.** Use `SUM(usage_quantity)` with `HAVING SUM(usage_quantity) != 0` so correction rows cancel out. [Billing table](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- **Run prod as a service principal.** The docs call it the most secure way for production workflows and say setting run identities for staging and production is best practice. [Run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as)
- **Credentials live in secrets, never in YAML or notebooks.** And use OAuth rather than personal access tokens, as the docs recommend. [Authentication](https://docs.databricks.com/aws/en/security/auth/)
- **Least privilege (our advice, not a docs quote).** Grant to groups, scope grants to the catalog and schema a job needs. The docs examples grant to groups. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)

## Pitfalls

- A budget is not a cap; serverless rate limits are not a hard cap either. [Budgets](https://docs.databricks.com/aws/en/admin/account-settings/budgets) · [Cost tools](https://docs.databricks.com/aws/en/admin/usage/)
- Summing `usage_quantity` without the zero filter double counts corrections. [Billing table](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- Usage policy changes only affect usage that starts after the update, and existing assets are not assigned automatically. [Usage policies](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
- A custom tag with a default tag's key gets an `x_` prefix; a conflicting tag added through a policy makes the cluster or pool fail. [Tags](https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags)
- Secret permissions are per scope, and values returned by the REST API and CLI are not redacted. [Secrets](https://docs.databricks.com/aws/en/security/secrets/)
- Secrets in Spark config or env vars (Public Preview) are not redacted from driver stdout and stderr. [Spark config secrets](https://docs.databricks.com/aws/en/security/secrets/secrets-spark-conf-env-var)
- Top-level and target `run_as` do not accept groups (a job's own `run_as` can take `group_name`); to run as a service principal your user needs the Service Principal User role, and the manager role does not inherit it. [Run identity](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as) · [Service principals](https://docs.databricks.com/aws/en/admin/users-groups/service-principals)
- Free Edition: the docs do not mention policies, budgets, usage policies, system tables, service principals or secrets, and there is no account console (UNVERIFIED for this lab). [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 questions, answers at the bottom)

1. Which workload type does the docs advise against running on all-purpose compute?
2. Name two things a compute policy rule can do to an attribute.
3. You summed `usage_quantity` and the total looks doubled after a correction. What did you forget?
4. Which tags does a serverless usage policy NOT apply to?
5. What are two limits of redaction for secrets?

**Answers.**
1. Automated jobs: "Generally avoid". [Compute selection](https://docs.databricks.com/aws/en/compute/choose-compute)
2. Any two of: fix a value, forbid it, allow or block a list, match a regex, limit a range, leave it unlimited. [Policy reference](https://docs.databricks.com/aws/en/admin/clusters/policy-definition)
3. The filter `HAVING SUM(usage_quantity) != 0`: retraction and restatement rows must be netted. [Billing table](https://docs.databricks.com/aws/en/admin/system-tables/billing)
4. Classic compute. [Usage policies](https://docs.databricks.com/aws/en/admin/usage/budget-policies)
5. Any two of: only literal values are redacted, it is attempted not guaranteed, values from the REST API and CLI are not redacted, users with access can still work around it. [Workspace scopes](https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes) · [Secrets](https://docs.databricks.com/aws/en/security/secrets/)

## Official sources

- https://docs.databricks.com/aws/en/admin/usage/
- https://docs.databricks.com/aws/en/admin/usage/budget-policies
- https://docs.databricks.com/aws/en/admin/account-settings/budgets
- https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags
- https://docs.databricks.com/aws/en/admin/account-settings/usage
- https://docs.databricks.com/aws/en/admin/compute-policies/
- https://docs.databricks.com/aws/en/admin/clusters/policies
- https://docs.databricks.com/aws/en/admin/clusters/policy-definition
- https://docs.databricks.com/aws/en/admin/system-tables/
- https://docs.databricks.com/aws/en/admin/system-tables/billing
- https://docs.databricks.com/aws/en/compute/serverless/
- https://docs.databricks.com/aws/en/compute/choose-compute
- https://docs.databricks.com/aws/en/security/
- https://docs.databricks.com/aws/en/security/secrets/
- https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes
- https://docs.databricks.com/aws/en/admin/users-groups/service-principals
- https://docs.databricks.com/aws/en/dev-tools/bundles/run-as
- https://docs.databricks.com/aws/en/dev-tools/bundles/permissions
- https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/
