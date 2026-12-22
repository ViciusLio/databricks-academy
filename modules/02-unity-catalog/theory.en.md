# Theory recap: Unity Catalog and governance

Unity Catalog is "the unified governance layer for data and AI built into Databricks". Every claim below links to the official page it comes from. Checked 2026-12-22. Independently reviewed 2026-12-22 (see REVIEW.md); the lab was not executed.

## Key concepts

- **Securable objects and namespace.** Governed assets are securable objects you can grant permissions on. Tables, views, metric views, volumes, functions, models and services use the three-level namespace `catalog.schema.object`. [Unity Catalog overview](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
- **Metastore-level objects.** Storage credentials, external locations, connections and shares sit directly under the metastore, not under catalogs. [Unity Catalog overview](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
- **Hierarchy in text.** Metastore, then catalogs, then schemas, then tables, views, volumes, functions and models. [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- **Managed vs external tables.** Managed tables are "the default and recommended table type"; data files live in the schema or catalog that contains them. [Managed tables](https://docs.databricks.com/aws/en/tables/managed) Dropping an external table removes metadata but not the data files; creating one needs a `LOCATION` in a registered external location. [External tables](https://docs.databricks.com/aws/en/tables/external)
- **Drop recovery.** Managed tables are recoverable for 7 days after a drop by default (`UNDROP TABLE`); the setting is configurable (labelled Public Preview). [Managed tables](https://docs.databricks.com/aws/en/tables/managed)
- **Volumes.** Path `/Volumes/<catalog>/<schema>/<volume>/<path>/<file-name>`. Managed volumes: Unity Catalog manages layout and deletion (7-day default recovery); external volumes: data stays in cloud storage when you drop the volume. Files in a volume cannot be registered as tables. Needs a SQL warehouse or Databricks Runtime 13.3 LTS or above. [Volumes](https://docs.databricks.com/aws/en/volumes/)
- **Starting point.** Users initially have no data access in a metastore. Every object has an owner with all privileges on it. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- **Privileges.** `USE CATALOG` is a usage privilege needed to work with objects in a catalog (it grants no data access by itself); `USE SCHEMA` is the schema-level equivalent; `SELECT` queries a table or view; `MODIFY` inserts, updates, deletes; `CREATE TABLE`, `CREATE VOLUME`, `READ VOLUME`, `WRITE VOLUME`, `MANAGE` (manage privileges, transfer ownership, rename, drop). [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges) `SELECT` and `MODIFY` also need `USE CATALOG` and `USE SCHEMA` (and `MODIFY` also needs `SELECT`). Granting on a catalog or schema can cover current and future child objects.
- **Grant, revoke, inspect.** `GRANT <privilege> ON <securable-type> <name> TO <principal>`, `REVOKE ... FROM`, `SHOW GRANTS ON SCHEMA main.default`; `DESCRIBE <type> EXTENDED` shows the owner; `ALTER <type> <name> OWNER TO <principal>` transfers it. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- **Who may grant.** The owner, the owner of the containing catalog or schema, a holder of `MANAGE`, or a metastore admin. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- **Row filters and column masks.** A row filter is a SQL UDF returning boolean (one per table); a column mask is a SQL UDF returning the original or a masked value (one per column). [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/) Apply with `ALTER TABLE t SET ROW FILTER f ON (col)` and `ALTER TABLE t ALTER COLUMN c SET MASK m`; remove with `DROP ROW FILTER` and `DROP MASK`. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- **Privileges for masks.** `EXECUTE` on the function plus `USE SCHEMA` and `USE CATALOG`; on an existing table: owner, or `MANAGE` and `SELECT`. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- **Compute for masks.** SQL warehouse, or standard access mode on DBR 12.2 LTS or above; dedicated access mode on DBR 15.4 LTS or above. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- **ABAC.** Access decided by attributes such as governed tags; policies attach at catalog, schema or table level (metastore level is Beta). Docs recommend ABAC for consistent filtering and masking across many tables. [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/), [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- **Tags.** `ALTER TABLE t ALTER COLUMN c SET TAGS ('pii' = 'ssn')`. Governed tags are account-level with values from a tag policy. Limits include 50 tags per object and 256 characters per key or value. Needs ownership, or `APPLY TAG` plus `USE SCHEMA` and `USE CATALOG`. [Tags](https://docs.databricks.com/aws/en/database-objects/tags)
- **Lineage.** Captured automatically for queries on Databricks, down to column level; view it in Catalog Explorer on the table's Lineage tab; needs at least `BROWSE` on the parent catalog; also in `system.access.table_lineage` and `column_lineage`. Nothing is captured before 1 September 2024. [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- **Bundles.** `schemas` and `volumes` are bundle resource types with `grants` (a list of `principal` and `privileges`) inside each resource; a top-level `grants` mapping is not supported. The schema owner is always the deployment user. Volumes: `volume_type` is `EXTERNAL` or `MANAGED`; managed volumes must omit `storage_location`; volumes are not name-prefixed in development mode. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

## Best practices

- Grant to groups, not to individual users. The docs' examples all grant to groups; the rule itself is our habit, not a documented requirement. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- Grant at schema level (`CREATE TABLE`, `CREATE VOLUME`) and give `EXECUTE` per function. [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- Prefer managed tables and managed volumes unless you need outside access to the files. [Managed tables](https://docs.databricks.com/aws/en/tables/managed), [Volumes](https://docs.databricks.com/aws/en/volumes/)
- Use volumes for file access instead of broad file-level privileges. [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- Use masks for a few tables; move to ABAC when the same rule repeats across many. [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- Match the mask function parameter type to the column type: with ANSI mode disabled, values that cannot be cast silently become NULL. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- Keep schemas, volumes and grants in a bundle; use `lifecycle.prevent_destroy` on resources you must not lose (the key exists; the docs do not describe it for schemas specifically, so test it). [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

## Common pitfalls

- Granting `SELECT` without `USE SCHEMA` and `USE CATALOG`: the user cannot read. [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- Dropping a mask or row filter function before removing it from the table: the table can become inaccessible. Run `DROP MASK` or `DROP ROW FILTER` first. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- Masks and filters cannot be applied to views; time travel, clones, Delta Lake APIs and path-based file access are not supported on such tables. See the full limitation list. [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- Python UDFs as masks must be wrapped in a SQL UDF. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- Forgetting external table data after a drop: files stay in cloud storage and must be deleted manually. [External tables](https://docs.databricks.com/aws/en/tables/external)
- Expecting the bundle `run_as` to change schema ownership: it is ignored for schemas. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- Expecting lineage for data older than 1 September 2024, or for renamed objects. [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- Assuming Free Edition supports every lab step: the Free Edition pages do not name Unity Catalog, grants, masks or bundles (UNVERIFIED). [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 questions, answers at the bottom)

1. Which privileges does a user need to run `SELECT` on `main.sales.orders`?
2. What happens to the files when you drop an external table? And a managed table?
3. Which statement attaches a mask function to a column?
4. Why must you run `DROP MASK` before `DROP FUNCTION`?
5. In a bundle, where do you put the `grants` for a schema?

**Answers.** 1) `USE CATALOG` on `main`, `USE SCHEMA` on `main.sales`, `SELECT` on the table (or inherited from a higher level). 2) External: files stay; managed: deleted after the recovery period (default 7 days). 3) `ALTER TABLE t ALTER COLUMN c SET MASK fn`. 4) Otherwise the table can become inaccessible. 5) Inside the schema resource under `resources.schemas.<name>.grants`, as `principal` plus `privileges`.

## Official sources

- [Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
- [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- [Row filters and column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- [Apply filters and masks manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/)
- [Tags](https://docs.databricks.com/aws/en/database-objects/tags)
- [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- [Volumes](https://docs.databricks.com/aws/en/volumes/), [Managed tables](https://docs.databricks.com/aws/en/tables/managed), [External tables](https://docs.databricks.com/aws/en/tables/external)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
