# Naming standard for the Academy schemas

Status: **our own convention, not a Databricks rule.** Phase 1 (names in the big bundle) is implemented; phase 2 (labs write into layer schemas) is done in code for modules 04, 05, 06, 08, 15 and 99: phase 2 is complete in code. Nothing here was run by the author of this page: the first deploy was done by the owner (see `docs/LAB_TEST_LOG.md`).

## Why

The first deploy of the big bundle (2026-12-29) showed two problems:

1. Two naming rules at once: schemas declared by the bundle got the CLI development prefix (`dev_<user>_...`), schemas created by the jobs did not.
2. A schema name like `m02` says nothing about what is inside. Governance should be readable from the name.

## The standard

One catalog (variable `catalog`). Schemas follow the **layer of the data**, not the module number:

| Schema | Role |
|---|---|
| `landing` | raw files (volumes, one folder per source) |
| `bronze` | raw data, one table per source entity, append only |
| `silver` | the business view: cleaned entities with business names (`customer`, `order`), singular, snake_case |
| `gold_<domain>` | shared data products by domain (a "fruit market": take what you need). Proposed: `gold_shared`, `gold_sales`, `gold_customer`, `gold_finance`, `gold_ops` |
| `sandbox_mNN` | what the lab of module NN produces; safe to delete |

Environment: `dev_` as a bundle variable `env_prefix` (empty in prod), **without** the user name. Table and column comments, and tags (domain, owner, classification, PII), are expected on silver and gold tables. Proposed names for tags and for the access groups are open decisions (the labs use the proposals, see phase 2).

## Phase 1: what is implemented

- `scripts/build_academy_bundle.py`: every module writes to `${var.env_prefix}sandbox_mNN` (dev: `dev_sandbox_m03`, prod: `sandbox_m03`). The bundle sets `experimental.skip_name_prefix_for_schema: true` ([bundle configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference), checked 2026-12-29, "Added in Databricks CLI version 0.255.0"), so schemas declared by the bundle and schemas used by the jobs carry the same name. This key is `experimental`: confirm it in a real deploy.
- The build fails if a schema declared by the bundle has a name outside the standard.
- The default catalog of the big bundle is `workspace` (what the owner could write to on Free Edition; `main` did not exist there).

## Phase 2: layer schemas, module by module

Status per module (nothing here was run by the author; the owner tests on a workspace and only then sets `lab_tested`):

| Module | Status | Writes to (dev prefix shown without `dev_`) |
|---|---|---|
| 04 ingestion | **done in code, untested** | volume `landing.partner_orders`, table `bronze.partner_orders` |
| 05 pipelines | **done in code, untested** | volume `landing.web_feed`; `bronze.web_orders`, `bronze.web_customer_events`; `silver.web_order`, `silver.web_customer`; `gold_sales.web_revenue_by_city` |
| 06 medallion | **done in code, untested** | volume `landing.shop_changes`; `bronze.orders`, `bronze.customers`; `silver.order`, `silver.order_event_checked`, `silver.order_rejected`, `silver.customer_history`; `gold_shared.customer`; `gold_sales.order_fact`, `gold_sales.daily_revenue`, `gold_sales.revenue_by_city` |
| 08 transformations | **done in code, untested** | `bronze.pos_orders`, `silver.pos_order`, `gold_sales.pos_daily_revenue` (wheel job, comments and tags applied by its third task) |
| 15 sharing | **done in code, untested** | `gold_sales.store_order`, shared as `gold_sales.store_order` through `ADD TABLE ... AS` (the recipient does not see the dev prefix; untested) |
| 99 capstone | **done in code, untested** | volume `landing.capstone_feed`; `bronze.dda_orders`, `bronze.dda_customers`; `silver.dda_order`, `silver.dda_order_event_checked`, `silver.dda_order_rejected`, `silver.dda_customer_history`; `gold_shared.dda_customer`; `gold_sales.dda_order_fact`, `dda_daily_revenue`, `dda_revenue_by_city`, metric view `gold_sales.dda_revenue_metric` |

How it works:

- Every lab declares the layer schemas it uses as bundle resources, with the key equal to the layer name and the name `${var.env_prefix}<layer>`. The standalone lab has its own `catalog` (default `workspace`) and `env_prefix` (default `dev_`, empty in the `prod` target) variables and `experimental.skip_name_prefix_for_schema: true`.
- The big bundle (`scripts/build_academy_bundle.py`) declares each layer schema **once**, in `resources/schemas.yml`, shared by all modules, and keeps the key (`${resources.schemas.bronze.name}`). Two modules that declare the same layer with a different catalog or name make the build fail. The lint accepts `landing`, `bronze`, `silver`, `gold_<domain>` and `sandbox_mNN` after `${var.env_prefix}`.
- One landing **volume per source system** (not one shared volume), and bronze tables named after the source, so two labs never write the same path or table. This is why 05 uses `web_` names (its silver and gold names would otherwise clash with 06 when both are deployed) and 04 uses `partner_orders`. It is our choice, not a Databricks rule.
- `order` is a SQL word. The standard asks for `silver.order`, so the lab writes it with backticks (`` silver.`order` ``) in pipeline SQL and in the README queries.
- Pipeline SQL takes the schema names from pipeline **parameters** and writes names as `IDENTIFIER(:silver_schema || '.web_customer')`, so the same file writes `dev_silver` in dev and `silver` in prod. Python pipeline code reads the same values from `configuration`. Names without a catalog resolve to the pipeline's default catalog.
- Table comments are in the pipeline definition (`COMMENT`). Column comments and **tags** are applied by a small script after each pipeline update (`src/apply_governance.py`, a job task in 06, a separate job in 05), because the pipeline SQL has no tag clause and a pipeline cannot declare comments for the columns of an AUTO CDC target.

### Proposed tags (OPEN DECISION: names and values are proposals, not decided)

| Tag | Values used in the labs | Note |
|---|---|---|
| `domain` | `sales`, `customer` | business domain of the table |
| `owner` | `academy_team` | a team label, never a person: tags are stored as plain text |
| `classification` | `internal`, `confidential` | proposed scale: `public`, `internal`, `confidential` |
| `pii` | `true`, `false` | `true` on the customer tables (they have a name column; the data is synthetic) |

### What was verified on the official pages (read live on 2026-12-29)

- [SET TAG](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-set-tag): `SET TAG ON TABLE <name> <key> = <value>`, DBR 16.1+; "If a tag assignment with the same key already exists an exception is raised". So the script clears its own tag keys first (`UNSET TAGS`, errors tolerated) and then sets them: **untested**.
- [ALTER MATERIALIZED VIEW](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-alter-materialized-view) and [ALTER STREAMING TABLE](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-alter-streaming-table): `SET TAGS ( tag_name = tag_value [, ...] )` and `UNSET TAGS`, DBR 16.3+, needs `APPLY TAG`. The pages are marked "Databricks SQL"; running them from a serverless job is **untested**.
- [COMMENT ON](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-comment): `COMMENT ON COLUMN <relation>.<column> IS '<text>'`, DBR 16.1+, the relation may be a table, streaming table, view or materialized view; `COMMENT ON TABLE ... IS '<text>'`.
- [CREATE MATERIALIZED VIEW (pipelines)](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view): `COMMENT view_comment` clause and column comments only inside a typed column list. There is no tag clause.
- [Tags page](https://docs.databricks.com/aws/en/database-objects/tags), constraints: at most 50 tags per table or column, at most 1,000 column tags per table, keys and values up to 256 characters, keys are case sensitive and cannot contain `. , - = / :`, no leading or trailing spaces; tags are plain text and "may be replicated globally": no personal or sensitive data in them. Needs `APPLY TAG`, `USE SCHEMA`, `USE CATALOG` (or ownership). Governed tags need `ASSIGN` on the tag: ours are ordinary tags.
- [CREATE SCHEMA](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-schema): `CREATE SCHEMA [IF NOT EXISTS] name [COMMENT ...]`. The labs create schemas as bundle resources (with a `comment`), not with SQL.
- [Set the target catalog and schema](https://docs.databricks.com/aws/en/ldp/target-schema): fully qualified names are allowed in pipeline SQL and Python (`@dp.materialized_view(name="main.stores.regional_sales")`); the update creates the schema if needed.
- [Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters) and [IDENTIFIER clause](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-names-identifier-clause): `IDENTIFIER(:p || '.name')` is allowed for the subject name of a CREATE statement and for a table in a query. The pages show it in `USE`, `CREATE TABLE` and `SELECT`; they do **not** show it in `CREATE OR REFRESH STREAMING TABLE`, `AUTO CDC INTO` or `STREAM(...)`. That use is **untested** and is the first thing to try on the workspace (fallback: `USE SCHEMA IDENTIFIER(:schema)` per file, shown on the parameters page).
- [Partial schema inference](https://docs.databricks.com/aws/en/ldp/developer/partial-schema-inference): `override_schema` is Beta, Python only, and not for AUTO CDC targets. Not used.

### What the owner must still decide

Names of the tags and of their values, the final list of gold domains, names of the access groups, and whether `order` stays as a table name (it needs backticks).
