# Lab: governance and data quality in Unity Catalog

**Status: run on a personal Free Edition workspace on 2026-12-29 (docs/LAB_TEST_LOG.md, rows 36 and 42), except the ABAC policy, which could not be created there.**
Steps 1 to 5, 7, 9 and 10 ran (step 6 is in the UI and was not run). Step 8 failed on Free Edition for a reason we can name (see step 8). Other "Expected" lines come from the docs. If a step fails for you, that is a result: tell the maintainers.

You will: deploy a schema with grants (bundle), create a synthetic table with enforced constraints, create a governed tag, tag a column,
mask it with one ABAC policy, certify the table, look at lineage, and clean up. Synthetic data only. Every command carries
`--profile <your-profile>` (replace the placeholder with a profile you created, see module 00). Never paste a host, token or secret here.

## What is a bundle resource and what is SQL
| Thing | Where | Why |
|---|---|---|
| Schema, grants | `resources/gov.yml` | `schemas` and `grants` are bundle resources (module 02) |
| Anomaly-detection monitor | `optional_anomaly_monitor.yml.txt` | `data_quality_monitors` exists in the docs (direct engine only, CLI 1.24.0+); the author's local CLI is older, so it is kept out of the validated bundle |
| Governed tag, tag assignment, ABAC policy, certification | `sql/` | The docs resource list has no key for them (checked 2026-12-28) |
| Data profiling of a table | UI, Python SDK or bundle after the table exists | See "Optional" below |

## Prerequisites
- Databricks CLI installed, a profile logged in (module 00). `python scripts/validate_bundles.py` needs a CLI on the PATH.
- A workspace with Unity Catalog, a catalog where you can create schemas (`CREATE SCHEMA`), a SQL warehouse (serverless compute is needed by ABAC on some compute and by monitoring).
- Rights for step 7 and 8: account admin or someone with the governed-tag `CREATE` permission, and `ASSIGN` on the tag and on `system.certification_status`. If you lack them the statements fail: write down which privilege the error names.
- An account group `pii_readers` (optional, for the "same table, different answer" test).
- Free Edition: the docs pages read do not say whether governed tags, ABAC or monitoring work there (UNVERIFIED). Observed 2026-12-29 on a personal workspace: deploy and `sql/01_table_and_quality.sql` (steps 1 to 5) work, the schema is `gov_lab_dev` (docs/LAB_TEST_LOG.md, row 36). Steps 6 onwards: see the status line at the top and the log (row 42).

## Steps
1. `cd modules/16-governance-quality/lab`
2. Read `databricks.yml` and `resources/gov.yml`. Find the variables and the grants.
3. Validate: `databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: `Validation OK!`
4. Deploy: `databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: schema `<catalog>.gov_lab_dev` with grants.
5. SQL editor, `sql/01_table_and_quality.sql` (replace `<catalog>`): table, constraint, one failing insert. Expected: the `country = 'XX'` insert is rejected.
6. Open the table in Catalog Explorer. Read the comments. Who can see them? (Users with BROWSE, per the comments page.)
7. `sql/02_governed_tag.sql`: governed tag, tag the column. Expected: the tag appears on the column.
8. (**Free Edition: not possible, observed 2026-12-29.** The function is created, but `CREATE POLICY` fails with `PRINCIPAL_DOES_NOT_EXIST`: policies accept only account-level groups, workspace-local groups are unsupported, and Free Edition has no account console to create one. The policy syntax itself was not reached, so it stays untested. On a paid workspace, create the account group `pii_readers` first.) `sql/03_abac_policy.sql`: one policy masks every column tagged `gov_lab_pii = email` in the schema. Expected: a user outside `pii_readers` sees `***`. Add a second table with a tagged column and see it masked with no new statement: that is the point of ABAC.
9. `sql/04_certify_and_discover.sql`: certify, then search `certificationStatus:certified`.
10. `sql/05_lineage_queries.sql`: build the downstream table, open the **Lineage** tab. Optional: Impact analysis is Beta and an account admin must turn it on first from the **Previews** page of the account console; then, on the table's Lineage tab, click "Conduct impact analysis". Results are approximate and new dependencies can take a few days to appear (docs).
11. Optional, data quality monitoring: read `optional_anomaly_monitor.yml.txt`, or enable it from the schema in Catalog Explorer (Details tab, Data Quality Monitoring). Anomaly detection needs MANAGE on the schema or catalog and serverless compute, and is billed as serverless DBUs (docs). For data profiling of one table the docs show the Python SDK (`databricks-sdk` 0.68.0 or newer) and a bundle `data_profiling_config`; both need the table UUID, so create the monitor after the table exists. No prices are quoted here: see the docs.
12. Cleanup: run `sql/99_cleanup.sql` (policy, then governed tag, then function and tables), then `databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. The docs do not say what `destroy` does with a schema that still holds tables: if it refuses, `DROP SCHEMA <catalog>.gov_lab_dev CASCADE;`.

## Notes
- `python scripts/validate_bundles.py` checks `databricks.yml` plus `resources/*.yml` against the CLI schema offline. It passes with CLI v1.14.0; it cannot check the optional monitor (key too new for that CLI).
- Privilege spellings in bundle grants (`USE_SCHEMA`, `SELECT`) come from the CLI schema and module 02; the docs show example values only.
- Dev mode: the docs we read do not say whether schemas or monitors get a development prefix, so the schema name is set per target by a variable, as in module 02.
