<!-- slide title | eyebrow: 02 - Foundations -->
# Who may touch the <span class="accent">sacred scrolls</span>?

Unity Catalog and governance: who sees what, where data came from, and how to write it all as code.

Note: About 55 minutes. Synthetic data only. The lab deploys a schema, a volume and grants with a bundle, then protects a column with a mask in SQL. Product line to repeat: Unity Catalog is the governance layer built into Databricks.

<!-- slide dark | eyebrow: Prologue - Canto 3 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_III -->
<p class="canto-verse">vuolsi così colà dove si puote<br>ciò che si vuole, e più non dimandare</p>

<small>Dante, Inferno III, 95-96</small>

**Remake:** Qui si parte da zero, e chi ne chiede<br>riceve un GRANT; con REVOKE si ritira.<br>Con SHOW GRANTS si sa ciò che si concede.

<small>*Gloss (ours): Here everything starts from zero, and whoever asks for access gets a GRANT; with REVOKE it is withdrawn; with SHOW GRANTS you can see what has been granted.*</small>

Prima materia: Unity Catalog and governance.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## Sara's mission

<p class="mission">DataDevilAngel has grown. Analysts keep private copies of the orders table "just to be safe", nobody knows who can read customer emails, and an auditor asks where the monthly revenue number comes from. Sara has to fix all three before Friday.</p>

<div class="joke" markdown="1">
Gigi, the ancient legacy script, has never heard of least privilege. Gigi has never heard of Friday either.
</div>

Note: Keep it a story. The docs describe Unity Catalog as the unified governance layer for data and AI built into Databricks. Ask: how would you answer the auditor today?

<!-- slide light | eyebrow: 02 - Model | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## Every dough ball has an address

`catalog.schema.object` is the address of everything.

<div class="flow" markdown="1">
<span class="step">Metastore</span><span class="arrow">→</span><span class="step">Catalog</span><span class="arrow">→</span><span class="step">Schema</span><span class="arrow">→</span><span class="step gold">Table · View · Volume · Function · Model</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🗂️ Catalog
Top container.
</div>
<div class="card" markdown="1">
#### 📁 Schema
Groups tables, views, volumes, functions, models.
</div>
<div class="card" markdown="1">
#### 🔑 Metastore level
Storage credentials, external locations, connections, shares.
</div>
</div>

Note: The docs list tables, views, metric views, volumes, functions, models and services in the three-level namespace. The overview has a picture of the hierarchy but no text list; the privileges reference gives it in text. Do not state "one metastore per region": the pages we read do not say it.

<!-- slide light | eyebrow: 03 - Model | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/, https://docs.databricks.com/aws/en/tables/managed, https://docs.databricks.com/aws/en/tables/external -->
## Managed or external?

| | Managed | External |
|---|---|---|
| Who manages data files | Unity Catalog | You, in cloud storage |
| `DROP TABLE` | Files deleted after the recovery period | Metadata removed, files stay |
| Docs advice | Default and recommended | For special formats or outside readers |

- Managed tables are recoverable for 7 days after a drop by default (`UNDROP TABLE`).
- Creating an external table needs a `LOCATION` inside a registered external location.

Note: Direct quotes from the docs: managed tables are "the default and recommended table type" and, for external tables, Unity Catalog "does not delete the underlying data files". The recovery period configuration (ALTER CATALOG ... RETAIN DROPPED) is labelled Public Preview: mention it only as "exists, check the docs".

<!-- slide light | eyebrow: 04 - Model | src: https://docs.databricks.com/aws/en/volumes/ -->
## Volumes: governed files

Tables are for rows. **Volumes** are for files: images, audio, video, PDFs, libraries.

```text
/Volumes/<catalog>/<schema>/<volume>/<path>/<file-name>
```

- Managed volume: stored by Unity Catalog, 7-day default recovery on delete.
- External volume: registered on an existing storage path; data stays when you drop the volume.
- You cannot register files in a volume as a table.

Note: The docs recommend managed volumes as the default choice for Databricks workloads; external ones are for governing existing storage or files shared with outside systems. Needs a SQL warehouse or a cluster on Databricks Runtime 13.3 LTS or above.

<!-- slide light | eyebrow: 05 - Access | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ -->
## Access starts at zero (no free slices)

<div class="flow" markdown="1">
<span class="step">USE CATALOG</span><span class="arrow">→</span><span class="step">USE SCHEMA</span><span class="arrow">→</span><span class="step gold">SELECT</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🚪 Zero by default
New users have no data access in a metastore.
</div>
<div class="card" markdown="1">
#### 👑 Owner
Every object has an owner with all privileges on it.
</div>
<div class="card" markdown="1">
#### ⬇️ Inheritance
Grants on a catalog or schema flow to current and future children.
</div>
</div>

<div class="callout tip" markdown="1">
`USE CATALOG` alone shows nothing: it only lets you reach what is inside.
</div>

Note: Source details: the privileges page says USE CATALOG is required to interact with any object inside a catalog; SELECT and MODIFY need USE CATALOG and USE SCHEMA (MODIFY also needs SELECT). Inheritance is on the privileges reference.

<!-- slide light | eyebrow: 06 - Access | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges -->
## GRANT, REVOKE, SHOW GRANTS

```sql
GRANT USE CATALOG ON CATALOG main TO `finance-team`;
GRANT USE SCHEMA  ON SCHEMA  main.default TO `finance-team`;
GRANT CREATE TABLE ON SCHEMA main.default TO `finance-team`;

REVOKE CREATE TABLE ON SCHEMA main.default FROM `finance-team`;

SHOW GRANTS ON SCHEMA main.default;
```

- Principals: users, service principals, groups. Names with special characters need backticks.
- Volumes: `READ VOLUME` and `WRITE VOLUME`. Tables: `SELECT`, `MODIFY`.

Note: The first four statements are the docs' own examples. All doc examples grant to a group. Our advice to grant to groups rather than people is a habit, not a documented rule: say so.

<!-- slide light | eyebrow: 07 - Access | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ -->
## Ownership

```sql
DESCRIBE TABLE EXTENDED main.sales.orders;   -- shows the owner
ALTER TABLE main.sales.orders OWNER TO `accounting`;
```

- Who may grant: the owner, the owner of the containing catalog or schema, a holder of `MANAGE`, or a metastore admin.
- `MANAGE` lets someone manage privileges, transfer ownership, rename and drop.
- Pipeline-created materialized views and streaming tables: change the pipeline run-as user instead.

Note: The ownership examples are from the docs. Practical tip (ours): give ownership of shared objects to a group, so nobody leaving the team leaves orphans.

<!-- slide dark | eyebrow: 08 - Fine grained | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply -->
## Row filters and column masks

Same table, different views of it.

- **Row filter:** a SQL function returning true or false per row. One per table.
- **Column mask:** a SQL function returning the real or a masked value. One per column.
- Both are set by the table owner (or `MANAGE` plus `SELECT`).

```sql
ALTER TABLE sales SET ROW FILTER us_filter ON (region);
ALTER TABLE users ALTER COLUMN ssn SET MASK ssn_mask;
```

Note: Statements are the docs' examples. Limitations to mention: no filters or masks on views; compute needs a SQL warehouse or standard access mode on DBR 12.2 LTS or above (dedicated access mode needs 15.4 LTS or above). Check the docs page for the full list.

<!-- slide light | eyebrow: 09 - Fine grained | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply -->
## A mask in three lines

```sql
CREATE FUNCTION email_mask(email STRING)
RETURN CASE WHEN is_account_group_member('pii_readers')
            THEN email ELSE '***@***' END;

ALTER TABLE customers ALTER COLUMN email SET MASK email_mask;
```

<div class="callout warn" markdown="1">
Remove first, drop later: run `ALTER TABLE ... DROP MASK` **before** `DROP FUNCTION`, or the table can become inaccessible (the docs warn about this).
</div>

Note: The docs example uses is_account_group_member in exactly this CASE shape (their group is HumanResourceDept and their value is a fake SSN). Our email_mask is the same pattern. Python UDFs must be wrapped in a SQL UDF.

<!-- slide light | eyebrow: 10 - Fine grained | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/, https://docs.databricks.com/aws/en/database-objects/tags -->
## Tags, and the next step: ABAC

```sql
ALTER TABLE customers ALTER COLUMN email SET TAGS ('pii' = 'email');
```

- Tags are key-value labels. **Governed tags** are account-level, with allowed values set by a tag policy.
- Docs: for consistent masking across many tables, use **ABAC policies** on governed tags instead of per-table masks.
- Parts of ABAC are labelled Beta (identity and context attributes, DENY policies). Check the page before promising them.

Note: Tag limits: 50 tags per object, 256 characters per key or value (do not memorize, point to the docs). Tagging needs ownership or APPLY TAG plus USE SCHEMA and USE CATALOG. The docs' own column example is ALTER TABLE ... ALTER COLUMN ... SET TAGS.

<!-- slide light | eyebrow: 11 - Lineage | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage -->
## Lineage: free, automatic, column level

- Captured automatically for queries run on Databricks, down to the column.
- Look: Catalog Explorer, open the table, **Lineage** tab, see the lineage graph.
- You need at least `BROWSE` on the parent catalog.
- Programmatic: `system.access.table_lineage` and `system.access.column_lineage`.

Limits to know: nothing before 1 September 2024; renamed objects lose lineage; UDFs only give table-level lineage.

Note: Answer to the auditor from the hook. Retention: Catalog Explorer lineage kept indefinitely for data captured after 1 Sep 2024; system tables roll over 395 days by default.

<!-- slide dark | eyebrow: 12 - Hands-on | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Governance as code

```yaml
resources:
  schemas:
    lab:
      catalog_name: ${var.catalog}
      name: ${var.schema_name}
      grants:
        - principal: ${var.reader_group}
          privileges: [USE_SCHEMA, SELECT]
  volumes:
    landing:
      catalog_name: ${var.catalog}
      schema_name: ${resources.schemas.lab.name}
      name: landing
      volume_type: MANAGED
```

Note: Docs: grants live inside each resource (a top-level grants mapping is not supported). The schema owner is always the deployment user. The docs say volumes are not prefixed in development mode; they do not say what happens to schema names, so the lab sets a schema name per target with a variable. Privilege spellings (USE_SCHEMA) come from the CLI JSON schema; the docs list example values, so check.

<!-- slide dark | eyebrow: 13 - Watch it happen | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply -->
## Watch it happen

<div class="flow" markdown="1">
<span class="step">validate</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step">SHOW GRANTS</span><span class="arrow">→</span><span class="step gold">SET MASK</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev --profile <your-profile>

*Validation OK!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
SELECT email FROM customers;

*\*\*\*@\*\*\**  (you are not in pii_readers)
</div>
{: .fragment }

Note: Full steps with expected output are in lab/README.md. Outputs here are expected from the docs, not pasted from a run. Free Edition: the docs do not say whether CLI, bundles, masks or grants work there; try and report.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply, https://docs.databricks.com/aws/en/tables/external -->
## Where Sara got burned

- **Grant `SELECT` but forget `USE SCHEMA`.** The user still cannot read.
- **Drop the mask function first.** Drop the mask, then the function.
- **External table drop.** Metadata goes, files stay.
- **Grants on people, not groups.** Reorgs become a clean-up job.
- **Mask on a view.** Not supported: masks and filters are for tables.
- **Mask types.** The function parameter must match the column type.

<div class="joke" markdown="1">
Lesson learned: a mask you cannot remove is just a very expensive blindfold.
</div>

Note: Each point is a documented behavior except the group advice (our habit). The type rule: with ANSI mode off, uncastable values silently become NULL. The docs do not recommend a setting here; they only warn about the silent NULL.

<!-- slide dark | eyebrow: 15 - Recap | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
## Recap

- `catalog.schema.object`; files live in volumes.
- Managed by default; external when you must.
- Access starts at zero: grant `USE`, then the privilege; owners and `MANAGE` delegate.
- Masks and filters protect rows and columns; ABAC scales them.
- Lineage is automatic. Schemas, volumes and grants fit in a bundle.

Note: Next module: 03 (Delta). Ask each person which of their tables should have a mask.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/, https://docs.databricks.com/aws/en/tables/external, https://docs.databricks.com/aws/en/volumes/ -->
## Mini quiz

1. Which three privileges let a user read one table?
2. You drop an external table. What happens to the files?
3. What is the path format of a file in a volume?
4. In which order do you remove a mask and its function?

Note: Answers. 1) USE CATALOG, USE SCHEMA, SELECT. 2) They stay in cloud storage. 3) /Volumes/<catalog>/<schema>/<volume>/<path>/<file-name>. 4) DROP MASK on the table first, then DROP FUNCTION.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Governance Guardian
- You can explain the metastore, catalog, schema, table and volume model.
- You can grant least-privilege access and read who owns what.
- You can define a schema, a volume and grants as bundle resources.
- You can protect a column with a mask and follow lineage.
- Next: the lab, the theory recap, then module 03 (Delta).
</div>
