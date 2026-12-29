# Naming standard for the Academy schemas

Status: **our own convention, not a Databricks rule.** Phase 1 (names in the big bundle) is implemented; phase 2 (labs write into layer schemas) is planned. Nothing here was run by the author of this page: the first deploy was done by the owner (see `docs/LAB_TEST_LOG.md`).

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

Environment: `dev_` as a bundle variable `env_prefix` (empty in prod), **without** the user name. Table and column comments, and tags (domain, owner, classification, PII), are expected on silver and gold tables. Proposed names for tags and for the access groups are open decisions, to settle before phase 2.

## Phase 1: what is implemented

- `scripts/build_academy_bundle.py`: every module writes to `${var.env_prefix}sandbox_mNN` (dev: `dev_sandbox_m03`, prod: `sandbox_m03`). The bundle sets `experimental.skip_name_prefix_for_schema: true` ([bundle configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference), checked 2026-12-29, "Added in Databricks CLI version 0.255.0"), so schemas declared by the bundle and schemas used by the jobs carry the same name. This key is `experimental`: confirm it in a real deploy.
- The build fails if a schema declared by the bundle has a name outside the standard.
- The default catalog of the big bundle is `workspace` (what the owner could write to on Free Edition; `main` did not exist there).

## Phase 2: planned

The labs keep the layers inside one schema today (`bronze_orders`, `silver_orders`, `gold_fact_orders`). Moving them to `bronze`, `silver` and `gold_<domain>` means changing the SQL and Python of modules 04, 05, 06, 08, 15 and 99. It needs the table and tag syntax checked on the official pages and a real run on a workspace, so it is done module by module after the owner's tests, not in one change.
