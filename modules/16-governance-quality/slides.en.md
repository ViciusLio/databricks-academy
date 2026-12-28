<!-- slide title | eyebrow: 16 - Operate -->
# The <span class="accent">map of trust</span>

Governance and data quality in Unity Catalog: label, protect, certify, watch, trace. The module that completes module 02.

Note: About 55 minutes. Prerequisites: Unity Catalog (02) and pipelines (05). Synthetic data only. Facts were read from the live docs on 2026-12-28, several features carry Beta or Preview labels and we repeat them on the slides. The lab was written from the docs and NOT run on a workspace.

<!-- slide dark | eyebrow: The Return - Canto 7 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_IV -->
## Canto 7: the master of those who know

<p class="mission">Poi ch’innalzai un poco più le ciglia,<br>vidi ’l maestro di color che sanno<br>seder tra filosofica famiglia.</p>

*Dante, Inferno, canto IV, lines 130 to 132. Gloss (ours): when I raised my eyes a little, I saw the master of those who know, seated among the family of philosophers.*

<div class="joke" markdown="1">
**Remake:** Quale tra mille tabelle è più fida?<br>Lo dice un tag, e lo assegna chi ha ASSIGN,<br>e certified, per chi cerca, è la guida.

*Gloss (ours): Which of a thousand tables is the most trustworthy? A tag says so, whoever holds ASSIGN attaches it, and for whoever searches, certified is the guide.*
</div>

Stage: **rubedo**, the reddening. In the tradition, the Work is done when it is lasting. Here: trust that does not depend on Sara remembering.

Note: 20 seconds. The verse was copied from it.wikisource.org (Inferno IV, lines 130 to 132, read 2026-12-28). The remake is ours; it only restates what the next slides source: certified is a system governed tag, ASSIGN is needed to attach it, and search finds certified assets.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## Sara's mission

<p class="mission">DataDevilAngel now has hundreds of tables. The masks Sara wrote one table at a time are already behind. Nobody can say which orders table is the trusted one. A late load broke a dashboard without a sound. And a column rename is about to hit people Sara has never met.</p>

<div class="flow" markdown="1">
<span class="step">label</span><span class="arrow">→</span><span class="step">protect</span><span class="arrow">→</span><span class="step">certify</span><span class="arrow">→</span><span class="step">watch</span><span class="arrow">→</span><span class="step gold">trace</span>
</div>

<div class="joke" markdown="1">
Gigi, the legacy script, certifies data too: it writes "final_v7_REAL.csv" and hopes.
</div>

Note: The scenario is made up. Module 02 gave Sara grants, one mask and lineage. This module is about doing it for hundreds of tables, without a person remembering each one.

<!-- slide light | eyebrow: 02 - The map | src: https://docs.databricks.com/aws/en/tables/constraints, https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage -->
## One map, five kinds of control

| Question | Control | Where we teach it |
|---|---|---|
| Can a bad row get in? | Delta constraints (`NOT NULL`, `CHECK`) | Module 03, here in the lab |
| Did the pipeline drop or flag it? | Pipeline expectations (warn, drop, fail) | Module 05 |
| Is the table fresh and complete? | Anomaly detection, data profiling | **This module** |
| Who may see it, and is it trusted? | Tags, ABAC, certification | **This module** (+ 02) |
| Who changed it, who is hit by a change? | Audit tables, lineage, impact analysis | Module 12 and **this module** |
| Can others get it safely? | Shares of certified data | Module 15 |

<div class="callout tip" markdown="1">
The map itself is **our practice**, not a docs page. Each row links a documented feature.
</div>

Note: The grouping into five questions is ours, a teaching device. Constraints: NOT NULL and CHECK are enforced, a violation fails the write; primary key, foreign key and unique are informational only. Expectations: warn is the default, drop and fail are the other actions. Anomaly detection and data profiling are the two capabilities of Data quality monitoring. Check the pages for current labels.

<!-- slide light | eyebrow: 03 - Tags | src: https://docs.databricks.com/aws/en/database-objects/tags, https://docs.databricks.com/aws/en/admin/governed-tags/ -->
## Two kinds of tag

| | Plain tag (our name) | Governed tag |
|---|---|---|
| Defined by | whoever tags | an account-level **tag policy** |
| Values | anything within the limits | only the allowed values, if the policy lists them |
| To assign | owner, or `APPLY TAG` + `USE SCHEMA` + `USE CATALOG` | the same **plus `ASSIGN`** on the tag |
| Used by ABAC | no | **yes** |

- Limits on the tags page: 50 tags per object, 256 characters for key and value.
- Governed tags: 1,000 per account, 500 allowed values each.

<div class="joke" markdown="1">
A plain tag is a sticky note. A governed tag is a sticky note with a signature.
</div>

Note: The docs call the second kind governed tags, "account-level tags with enforced rules"; "plain" or "free-form" is our word. The two pages list different forbidden characters, so do not give a single list: send people to both. Numbers are docs values on 2026-12-28.

<!-- slide light | eyebrow: 04 - Tags | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags, https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions, https://docs.databricks.com/aws/en/database-objects/tags -->
## Make a governed tag, use it

```sql
CREATE GOVERNED TAG pii
  DESCRIPTION 'What kind of personal data a column holds'
  VALUES ('ssn', 'ccn', 'dob');

ALTER TABLE abac.customers.profiles
  ALTER COLUMN SSN SET TAGS ('pii' = 'ssn');
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏛️ CREATE
Make governed tags. Account admins have it by default.
</div>
<div class="card" markdown="1">
#### 🛠️ MANAGE
Edit, delete and give permissions. The creator gets it on their own tags.
</div>
<div class="card" markdown="1">
#### ✍️ ASSIGN
Attach the tag to objects.
</div>
</div>

Note: Both statements are the docs' own examples (the first one is the third example of the governed tag page, the second is the column example of the tags page). Governed tags are not a bundle resource (we checked the resource list), so the lab runs them in SQL. Tag permission changes can take 30 seconds or more to spread.

<!-- slide dark | eyebrow: 05 - Protect | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/ -->
## Per-table masks, or one policy?

| | Module 02: table mask | ABAC policy |
|---|---|---|
| You write | `ALTER ... SET MASK` on each column | one `CREATE POLICY` |
| Reach | that column | every tagged column under the catalog or schema |
| New table with a tagged column | masked only if someone remembers | covered by the policy |
| On views | not supported | supported (DBR 19+, no metric views) |
| Docs verdict | works, "harder to scale and maintain" | "the recommended approach" for many tables |

<div class="callout warn" markdown="1">
Not everything in ABAC is final: DENY policies, metastore-level policies and identity attributes are labelled **Beta** on the docs.
</div>

Note: Quotes are from the filters-and-masks page. Table-level limits worth repeating: one mask per column, no time travel, no clones. The ABAC overview itself has no page-level label; the Beta labels are per feature. Release notes mention more GA announcements (summarised read, not verified): check the page before saying "GA" in class.

<!-- slide light | eyebrow: 06 - Protect | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts -->
## One policy, every tagged column

```sql
CREATE POLICY mask_pii
ON SCHEMA main.gov_lab_dev
COLUMN MASK mask_text
TO `account users` EXCEPT `pii_readers`
FOR TABLES
MATCH COLUMNS has_tag_value('pii', 'email') AS em
ON COLUMN em;
```

- The policy covers the object **and everything under it**. The docs advise attaching high, usually at the catalog.
- To create it: `MANAGE` or ownership where it attaches, plus `EXECUTE` on the function.
- Needs serverless, or standard compute on DBR 16.4+ (dedicated: see the docs).

Note: Shape adapted from the docs' mask_ssn example (their policy sits on schema prod.customers and uses USING COLUMNS (4)). Ours is the same pattern with a constant mask function; it was not executed. The docs' warning: tagging is a security boundary, because whoever may attach a tag decides what a policy catches. Also: if two policies give one user conflicting filters, access is blocked with an error.

<!-- slide light | eyebrow: 07 - Who may | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference, https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions -->
## Who is allowed to do what

| Action | Who, as the docs state it |
|---|---|
| Grant privileges on an object | owner; owner of the catalog or schema; `MANAGE`; metastore admin |
| Create a governed tag | `CREATE` at account level (account and workspace admins by default) |
| Attach a governed tag | `ASSIGN` on the tag **and** `APPLY TAG` on the object |
| Create an ABAC policy | `MANAGE` or ownership where it attaches, plus `EXECUTE` on the function |
| Mark certified or deprecated | `ASSIGN` on `system.certification_status`, plus `APPLY TAG` |
| Comment on a table or column | owner, or `MODIFY` + `SELECT` (views: owner only) |

<div class="callout tip" markdown="1">
`MANAGE` is not "all privileges": the docs say `ALL PRIVILEGES` does not include it.
</div>

Note: Every cell is taken from the pages linked here. Ownership transfer has its own rules (view, function and model transfers to others are metastore-admin only): see the manage-privileges page. Our advice to give these rights to groups, not people, is a habit, not a docs rule.

<!-- slide dark | eyebrow: 08 - Watch | src: https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/, https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/ -->
## Data quality monitoring: two capabilities

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ⏱️ Anomaly detection
Watches **all tables of a schema** for freshness and completeness. Results land in `system.data_quality_monitoring.table_results`. Needs `MANAGE` on the schema or catalog.
</div>
<div class="card" markdown="1">
#### 📊 Data profiling
Summary statistics and drift for **one table** over time: two metric tables and a dashboard. Snapshot, time series or inference profile.
</div>
</div>

- Both run on serverless compute, billed as serverless DBUs (`DATA_QUALITY_MONITORING`). Prices: see the docs.
- Data profiling "was formerly known as" Lakehouse Monitoring: renamed, not replaced.
- Beta parts of anomaly detection: percent null, completeness slicing, resolved incidents.

Note: The overview page names the two capabilities and the rename. The old quality_monitors API is called deprecated on the API page, and the bundle docs list both quality_monitors and data_quality_monitors without saying which replaces which. Anomaly detection excludes views and foreign tables.

<!-- slide light | eyebrow: 09 - Trust | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data, https://docs.databricks.com/aws/en/comments/, https://docs.databricks.com/aws/en/search/ -->
## Certified, deprecated, findable

```sql
SET TAG ON TABLE main.sales.transactions `system.certification_status` = `certified`;
```

- A system governed tag with two values: `certified` and `deprecated`. Check mark or restricted icon in the workspace.
- Search: `certificationStatus:certified`. Updates can take a few minutes.
- Comments on tables and columns feed search too. Anyone with `BROWSE` can read them.

<div class="callout warn" markdown="1">
Saving a comment runs an `ALTER`: on a busy table it can disturb pipelines and jobs.
</div>

Note: The statement is the docs' example. Which tables deserve "certified" is a team decision, not a docs rule: write it down (our practice). The old page path discover/certified-deprecated returns 404 today; the page is under data-governance/unity-catalog. Automating certification is labelled beta.

<!-- slide light | eyebrow: 10 - Trace | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage, https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis -->
## Lineage, then impact analysis

<div class="flow" markdown="1">
<span class="step">customers</span><span class="arrow">→</span><span class="step">customers_by_country</span><span class="arrow">→</span><span class="step">dashboard</span><span class="arrow">→</span><span class="step gold">who is hit?</span>
</div>

- Lineage is automatic, down to the column. Look in Catalog Explorer, tab **Lineage**; you need `BROWSE` on the parent catalog.
- **Impact analysis** lists downstream assets with an impact level and owner. It is **Beta**: an account admin must turn it on from the Previews page.
- Limits: tables and columns, up to 1,000 downstream assets, results approximate.

Note: Lineage retention and limits are in module 02. Impact analysis shows certified assets first (docs). Say clearly that it is Beta and approximate.

<!-- slide dark | eyebrow: 11 - Hands-on | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Governance as code: what the bundle can do

<div class="flow" markdown="1">
<span class="step">schema + grants</span><span class="arrow">→</span><span class="step">monitor (optional)</span><span class="arrow">→</span><span class="step gold">SQL files: tag, policy, certify</span>
</div>

```yaml
resources:
  data_quality_monitors:
    lab_anomaly:
      object_type: schema
      object_id: ${resources.schemas.lab.schema_id}
```

- `data_quality_monitors`: direct engine only, CLI 1.24.0 or newer.
- No bundle key for governed tags, ABAC policies, masks or certification (checked 2026-12-28): they stay SQL.

Note: The YAML is the docs' schema-monitor shape, shortened. In the lab it sits in an optional file because the author's CLI was older than 1.24.0 and could not validate it. Absence claims are time sensitive: re-open the resources page.

<!-- slide dark | eyebrow: 12 - Watch it happen | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies -->
## Watch it happen

<div class="flow" markdown="1">
<span class="step">deploy</span><span class="arrow">→</span><span class="step">tag</span><span class="arrow">→</span><span class="step">CREATE POLICY</span><span class="arrow">→</span><span class="step gold">SELECT</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
SELECT customer_id, email FROM customers;

*1  \*\*\*   (you are not in pii_readers)*
</div>
{: .fragment }

Note: Expected output written from the docs, not pasted from a run: the lab was not executed. A second table with a tagged column is masked with no new statement: that is the point.

<!-- slide light | eyebrow: 13 - Pitfalls | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags, https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements, https://docs.databricks.com/aws/en/database-objects/tags -->
## Where Sara got burned

- **Deleted a governed tag a policy uses.** Queries in the policy scope fail. Drop the policy first.
- **Used a plain tag in an ABAC policy.** ABAC uses governed tags, not ungoverned ones.
- **Tagged the table, expected the columns.** Tags do not inherit to the column level.
- **Two policies, one column.** Conflicting masks for one user block access with an error.
- **Cloned a protected table.** Deep and shallow clones are not supported with ABAC policies.
- **Read "Beta" as "ready".** Check the label on the exact feature.

<div class="joke" markdown="1">
The devil is in the details. The angel is in the permissions table.
</div>

Note: Every point is a documented behaviour; only the closing joke is ours.

<!-- slide light | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions, https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/tables/constraints -->
## Mini quiz

1. Which permission must you hold, besides `APPLY TAG`, to attach a governed tag?
2. Name the two capabilities of data quality monitoring.
3. What was data profiling called before?
4. Which Delta constraints are enforced?
5. What must an account admin do before you can use impact analysis?

<div class="callout tip" markdown="1">
Answers on the next slide. Try first.
</div>

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions, https://docs.databricks.com/aws/en/data-quality-monitoring/, https://docs.databricks.com/aws/en/tables/constraints, https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis -->
## Quiz answers

1. `ASSIGN` on the governed tag.
2. Anomaly detection and data profiling.
3. Lakehouse Monitoring.
4. `NOT NULL` and `CHECK`.
5. Turn on Impact Analysis from the account console Previews page (it is Beta).

Note: Question 5 is time sensitive: if the feature changed label, say so.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Trust Cartographer
- You can tell plain tags from governed tags and say who may assign them.
- You can protect every tagged column with one ABAC policy.
- You can certify a table, switch on monitoring and trace who a change reaches.
- You can place each quality control on the map of the Academy.
- Next: the lab, the theory page, then the capstone.
</div>
