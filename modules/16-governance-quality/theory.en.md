# Theory recap: Governance and data quality in Unity Catalog

Recap for module 16, the module that completes [module 02](../02-unity-catalog/theory.en.md). Every factual claim is followed by a link to the official docs, read on 2026-12-28 (summarizing fetch tool: wording is paraphrased, re-open the page before quoting a number). What is **our** practice is marked "(our practice)". The lab was **not run** on a workspace.

## Key concepts

**Two kinds of tag.** Governed tags are "account-level tags with enforced rules"; you can still make tags that are not governed. "Plain tag" is our word. ([Tags](https://docs.databricks.com/aws/en/database-objects/tags), [Governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/))

**Tag limits.** 50 tags per object, 1,000 column tags per table, 256 characters for key and value, keys case sensitive. Governed tags: 1,000 per account, 500 allowed values each. The two pages list different forbidden characters. ([Tags](https://docs.databricks.com/aws/en/database-objects/tags), [Governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/))

**Assigning tags.** Own the object, or hold `APPLY TAG` plus `USE SCHEMA` and `USE CATALOG`. A governed tag also needs `ASSIGN` on it. ([Tags](https://docs.databricks.com/aws/en/database-objects/tags))

**Creating governed tags.** Needs `CREATE` at account level; SQL `CREATE GOVERNED TAG` with an optional `VALUES` list; editing and deleting need `MANAGE`. ([Manage governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags), [Permissions](https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions))

**ABAC.** Policies attached at a catalog, schema or table (metastore-level is Beta) apply to everything beneath. Row filter and column mask policies match columns by governed tags. DENY policies and identity attributes are Beta. ([ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/), [Core concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts))

**ABAC versus table masks.** "For consistent row filtering and column masking across many tables, ABAC policies are the recommended approach." Table-level: one mask per column, no views, no time travel, no clones. ([Row filters and column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/))

**Data quality monitoring.** Two capabilities: anomaly detection (freshness and completeness for the tables of a schema) and data profiling (statistics and drift for one table), the latter "formerly known as Lakehouse Monitoring". ([Overview](https://docs.databricks.com/aws/en/data-quality-monitoring/), [Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/), [Data profiling](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/))

**Certification.** The system tag `system.certification_status` has the values `certified` and `deprecated`; `ASSIGN` on it is required. ([Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data))

**Lineage and impact.** Lineage is automatic and column-level; impact analysis (Beta, enabled by an account admin) lists downstream assets. ([Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage), [Impact analysis](https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis))

## Who is allowed to do what (as the docs state it)

| Action | Who | Source |
|---|---|---|
| Grant privileges on an object | owner, owner of the containing catalog or schema, `MANAGE`, metastore admin | [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/) |
| Create a governed tag | `CREATE` at account level (account and workspace admins by default) | [Permissions](https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions) |
| Attach a governed tag | `ASSIGN` on the tag and `APPLY TAG` on the object | [Core concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts) |
| Create an ABAC policy | `MANAGE` or ownership where it attaches, plus `EXECUTE` on the function | [Policies](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies) |
| Certify or deprecate | `ASSIGN` on `system.certification_status`, plus `APPLY TAG` | [Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data) |
| Enable anomaly detection | `MANAGE` on the schema or its catalog | [Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/) |
| Create a data profile | `USE CATALOG`, `USE SCHEMA`, `SELECT` and `MANAGE` | [Data profiling](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/) |
| Comment on a table or column | owner, or `MODIFY` and `SELECT` plus `USE CATALOG`, `USE SCHEMA`; views: owner only | [Comments](https://docs.databricks.com/aws/en/comments/) |

`MANAGE` lets you manage privileges, transfer ownership and delete an object without being the owner; `ALL PRIVILEGES` does not include it. ([Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference))

## The quality map (our practice)

| Question | Control | Module |
|---|---|---|
| Can a bad row get in? | Delta `NOT NULL` and `CHECK` are enforced; primary key, foreign key, unique are informational ([Constraints](https://docs.databricks.com/aws/en/tables/constraints)) | 03 |
| Was a bad row dropped or flagged? | Expectations: warn, drop, fail ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations)) | 05 |
| Is the table fresh and complete? | Anomaly detection, data profiling | 16 |
| Who sees it, is it trusted? | Tags, ABAC, certification | 02, 16 |
| Who changed it, who is hit? | Audit and lineage system tables, impact analysis ([Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)) | 12, 16 |
| Can others have it safely? | Share the certified table | 15 |

## Best practices

- Attach ABAC policies high, usually at the catalog; the docs advise it. ([Core concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts))
- Treat who may assign a governed tag as a security decision: the docs call tagging a security boundary. ([Core concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts))
- Drop a policy before the governed tag it uses. ([Manage governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags))
- Give `BROWSE` on catalogs to all account users so people can find and request data; the docs recommend it. ([Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference))
- Read the Beta label of the exact feature: anomaly detection has Beta parts (percent null, completeness slicing, recently resolved incidents). ([Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/))
- (our practice) Agree in writing what "certified" means for your team, and who may set it.
- (our practice) Give tag and policy rights to groups, not people.
- (our practice) Keep the SQL for tags and policies in Git, even if the bundle cannot deploy it.

## Tools and connectors

- Bundle: `schemas` and `grants` yes; `data_quality_monitors` (direct engine only, CLI 1.24.0+); no resource key for governed tags, ABAC, masks or certification found (2026-12-28). ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))
- Data profiling by code: Python SDK `databricks-sdk` 0.68.0 or newer. ([API page](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/create-monitor-api))
- Both monitoring capabilities run on serverless compute and are billed as serverless DBUs; we give no prices. ([Overview](https://docs.databricks.com/aws/en/data-quality-monitoring/))
- Free Edition: UNVERIFIED, no page read names these features. Test first.

## Common pitfalls

- Deleting a governed tag a policy uses: queries in its scope fail. ([Manage governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags))
- Using a plain tag in a policy: ABAC uses governed tags. ([Requirements](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements))
- Expecting tags on a table to reach its columns. ([Tags](https://docs.databricks.com/aws/en/database-objects/tags))
- Two policies that conflict for one user block access with an error; clones of ABAC tables are unsupported. ([Requirements](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements))
- Editing a comment on a busy table: it runs an `ALTER`. ([Comments](https://docs.databricks.com/aws/en/comments/))
- Old link `discover/certified-deprecated` returns 404; use the page under data-governance. ([Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data))
- Open point: the filters-and-masks page now seems to recommend ANSI mode; module 02's review found no such sentence. Re-open the page. ([Row filters and column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/))

## Quiz (5 questions, answers at the bottom)

1. Which permission, besides `APPLY TAG`, do you need to attach a governed tag?
2. What does anomaly detection check, and on which objects?
3. Where do anomaly-detection results go?
4. Name two ABAC features that are Beta.
5. Which bundle resource covers a schema monitor, and what does it need?

**Answers.** 1) `ASSIGN` on the tag. 2) Freshness and completeness, on the tables of a schema. 3) `system.data_quality_monitoring.table_results`. 4) For example DENY policies, metastore-level policies, identity attributes. 5) `data_quality_monitors` with `object_type: schema`; direct engine, CLI 1.24.0+.

## Official sources
- [Tags](https://docs.databricks.com/aws/en/database-objects/tags), [Governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/), [Manage governed tags](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags), [Governed tag permissions](https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions)
- [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/), [Core concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts), [Policies](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies), [Requirements](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements), [Row filters and column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- [Data quality monitoring](https://docs.databricks.com/aws/en/data-quality-monitoring/), [Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/), [Data profiling](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/)
- [Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data), [Comments](https://docs.databricks.com/aws/en/comments/), [Search](https://docs.databricks.com/aws/en/search/), [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference)
- [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage), [Impact analysis](https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis), [Constraints](https://docs.databricks.com/aws/en/tables/constraints), [Expectations](https://docs.databricks.com/aws/en/ldp/expectations), [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
