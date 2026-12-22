# Theory recap: Sharing

Recap page for module 15. Every factual claim is followed by a link to the official docs, read on 2026-12-22. What is **our** opinion is marked as such. Names move fast: this is a snapshot, re-open the pages before you teach it.

## Key concepts

**The name.** The docs pages at `/delta-sharing/` are titled OpenSharing, described as "the secure data sharing platform in Databricks". The pages we read do not describe a rename; audit event names still start with `deltaSharing`. ([Overview](https://docs.databricks.com/aws/en/opensharing/), [Audit](https://docs.databricks.com/aws/en/opensharing/audit-logs))

**Provider, share, recipient.** A provider shares; a share is a named set of assets; a recipient is the object that represents who receives. ([Overview](https://docs.databricks.com/aws/en/delta-sharing/))

**Two recipient types.** Databricks-to-Databricks: the recipient has a workspace on a Unity Catalog metastore and needs no token; the data appears in their workspace. Open: a bearer token (credential file plus activation link) or OIDC federation. The FAQ says you do not need Unity Catalog to share or consume, but you need a UC workspace to manage shares via UC. ([Overview](https://docs.databricks.com/aws/en/delta-sharing/), [Databricks-to-Databricks](https://docs.databricks.com/aws/en/delta-sharing/share-data-databricks), [Open sharing](https://docs.databricks.com/aws/en/delta-sharing/share-data-open))

**What can be shared.** Tables and partitions, streaming tables, views, materialized views, metric views, volumes, notebooks, Python UDFs, AI models, Genie Agents, whole schemas, and more per the page. A share holds assets of one metastore only. Notebooks, volumes and AI models are Databricks-to-Databricks only. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Overview](https://docs.databricks.com/aws/en/delta-sharing/))

**The SQL.** `CREATE SHARE [IF NOT EXISTS] <share> [COMMENT "..."]`; `ALTER SHARE <share> ADD TABLE <c>.<s>.<t> [WITH HISTORY | WITHOUT HISTORY]`; `CREATE RECIPIENT [IF NOT EXISTS] <r> USING ID '<sharing-identifier>'`; `GRANT SELECT ON SHARE <share> TO RECIPIENT <r>`; `REVOKE SELECT ON SHARE <share> FROM RECIPIENT <r>`. On the recipient side: `CREATE CATALOG [IF NOT EXISTS] <c> USING SHARE <provider>.<share>`. SELECT is the only privilege on a share. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Create a recipient](https://docs.databricks.com/aws/en/delta-sharing/create-recipient), [Grant access](https://docs.databricks.com/aws/en/delta-sharing/grant-access), [Read shared data](https://docs.databricks.com/aws/en/opensharing/read-data-databricks))

**Privileges.** `CREATE SHARE` for shares; metastore admin or `CREATE RECIPIENT` for recipients; share owner plus `USE CATALOG`, `USE SCHEMA` and `SELECT` on tables you add; recipients need `USE PROVIDER` to see shares and `CREATE CATALOG` (or metastore admin) to mount one. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Create a recipient](https://docs.databricks.com/aws/en/delta-sharing/create-recipient), [Read shared data](https://docs.databricks.com/aws/en/opensharing/read-data-databricks))

**History.** Tables shared from Databricks Runtime 16.2 or above default to `WITH HISTORY`; earlier versions to `WITHOUT HISTORY`. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))

**Comments and tags.** Comments exist on UC securables and columns; `BROWSE` lets people read them. Tags are key/value pairs, set with `APPLY TAG` plus `USE SCHEMA` and `USE CATALOG` (or by the owner); limits: 50 per object, 256 characters per key and value, some characters not allowed in keys. ([Comments](https://docs.databricks.com/aws/en/comments/), [Tags](https://docs.databricks.com/aws/en/database-objects/tags))

**Certified.** The governed system tag `system.certification_status` takes `certified` or `deprecated`; you need `ASSIGN` on the tag. Domains and subdomains group assets by business purpose on the Discover page. ([Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data), [Domains](https://docs.databricks.com/aws/en/uc-semantics/domains))

**Self-service.** Genie One lets business users explore AI/BI dashboards and data; Genie Agents are set up by data teams. Details: module 14. ([Genie](https://docs.databricks.com/aws/en/genie/))

**Bundles.** The resources list has no key for shares or recipients (checked 2026-12-22); it has `jobs`, `schemas`, `volumes`, `dashboards`, `genie_spaces`, `genie_agents` among 44 types. ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))

**Templates.** A custom template is a `databricks_template_schema.json` plus a `template/` folder in Go templating; `databricks bundle init` takes a local path or URL; for a Git URL the schema file must be in the root. ([Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates))

## Best practices

1. **Share from documented gold.** Add comments and tags before the share, so recipients see them. ([Comments](https://docs.databricks.com/aws/en/comments/), [Tags](https://docs.databricks.com/aws/en/database-objects/tags))
2. **Keep the privileges that back the share.** If you lose SELECT on a shared table, the recipient loses access. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
3. **Prefer Databricks-to-Databricks when the recipient has Unity Catalog:** no credential file to protect. ([Recipient access](https://docs.databricks.com/aws/en/opensharing/recipient))
4. **For open recipients, set tokens to expire**, as the docs recommend. ([Open sharing](https://docs.databricks.com/aws/en/delta-sharing/share-data-open))
5. **Audit it.** Sharing events are in the audit system table. ([Audit](https://docs.databricks.com/aws/en/opensharing/audit-logs))
6. **Keep share SQL in Git** next to the bundle, since shares are not bundle resources. (Our practice; the absence is from [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources).)
7. **Template the layout once** and test it with `bundle init`. (Our practice; mechanics in [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates).)
8. **Runbook, onboarding path, peer review** for every bundle that others depend on. (Our recommendation. Tools: [CI/CD](https://docs.databricks.com/aws/en/dev-tools/ci-cd/), [GitHub pull request reviews](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews).)

## Limits and cost (as stated on 2026-12-22)

- Cloud tokens are valid up to one hour; revoking stops new tokens, issued ones live until expiry. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Open-sharing bearer tokens are valid at most one year; the credential file downloads once. ([Recipient access](https://docs.databricks.com/aws/en/opensharing/recipient))
- Cost: the FAQ lists compute, storage and egress charged by the cloud vendor; it states sharing within a region has no egress cost. We give no prices. ([Overview](https://docs.databricks.com/aws/en/delta-sharing/))
- Free Edition: the limitations page does not mention sharing (UNVERIFIED); Free accounts cannot become Marketplace providers. ([Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations))

## Common pitfalls

- Losing the underlying privileges. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Mixing metastores in one share. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Expecting revoke to cut already issued tokens at once. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Editing a comment on a busy table without thinking: it triggers an ALTER. ([Comments](https://docs.databricks.com/aws/en/comments/))
- Forbidden characters in tag keys. ([Tags](https://docs.databricks.com/aws/en/database-objects/tags))
- Looking for a `shares:` key in `databricks.yml`. ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))

## Quiz (5 questions, answers at the bottom)

1. What is the only privilege you can grant on a share?
2. Name one thing only Databricks-to-Databricks sharing supports.
3. Which tag key carries the certified status, and what do you need to set it?
4. What must be at the root of a Git repo used as a template?
5. Why is the share SQL kept in a file and not in `resources/`?

**Answers.** 1) `SELECT`. 2) Notebook, volume or AI model sharing. 3) `system.certification_status`; `ASSIGN` on the governed tag plus `APPLY TAG`, `USE SCHEMA`, `USE CATALOG`. 4) `databricks_template_schema.json`. 5) The resources list has no share or recipient key (checked 2026-12-22).

## Official sources
- [Sharing overview](https://docs.databricks.com/aws/en/delta-sharing/), [OpenSharing](https://docs.databricks.com/aws/en/opensharing/)
- [Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Create a recipient](https://docs.databricks.com/aws/en/delta-sharing/create-recipient), [Grant access](https://docs.databricks.com/aws/en/delta-sharing/grant-access)
- [Comments](https://docs.databricks.com/aws/en/comments/), [Tags](https://docs.databricks.com/aws/en/database-objects/tags), [Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)
