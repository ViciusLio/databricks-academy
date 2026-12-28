# Curriculum: the puzzle

Each module is an independent piece (`modules/<id>/`): slides (EN+IT), theory recap, lab (a small bundle), `sources.yml`.
Pieces declare `prerequisites`, so learners can follow a path or jump in. Names of products change often:
**always confirm current naming in the live docs** (see `docs/FACTS.md`) before writing.

| Id | Track | Module | Lab idea (synthetic data) | Free Ed. |
|---|---|---|---|---|
| 00-welcome | 0 Foundations | How the Academy works, setup (Free Edition, CLI, auth profiles) | `bundle init` + hello job | ? |
| 01-platform | 0 Foundations | Lakehouse & platform architecture, compute, workspace | explore sample data | ? |
| 02-unity-catalog | 0 Foundations | Unity Catalog, governance, permissions, masks, lineage | catalog/schema/volume + grants as bundle | ? |
| 03-delta | 1 Build | Delta Lake, liquid clustering, time travel, maintenance | table lifecycle | ? |
| 04-ingestion | 1 Build | Ingestion & connectors: Auto Loader, COPY INTO, Lakeflow Connect, federation, SFTP/Kafka | volume to bronze with Auto Loader | ? |
| 05-pipelines | 1 Build | Lakeflow Spark Declarative Pipelines (ex DLT), expectations | pipeline bundle | ? |
| 06-medallion | 1 Build | Medallion in practice: bronze/silver/gold, CDC/SCD | orders dataset end to end | ? |
| 07-orchestration | 1 Build | Lakeflow Jobs: tasks, triggers, repair, for-each | multi-task job | ? |
| 08-transformations | 1 Build | SQL/PySpark best practices, testing, dbt on Databricks | unit-tested transformations | ? |
| 09-dabs-101 | 2 DABs | Bundle anatomy, targets, variables, deploy/run/destroy | bundle from scratch | ? |
| 10-dabs-advanced | 2 DABs | Resources, substitutions, presets, includes, templates, Python bundles | multi-resource bundle | ? |
| 11-cicd | 2 DABs | CI/CD with GitHub Actions, service principals / OIDC, environments | PR validate, main deploy | ? |
| 12-audit-observability | 3 Operate | Audit & system tables, lineage, data quality, monitoring | audit queries | ? |
| 13-security-cost | 3 Operate | Cluster policies, serverless, budgets, FinOps | policy + budget | ? |
| 14-genie-aibi | 3 Operate | Genie spaces, AI/BI dashboards, metric views | Genie over gold tables | ? |
| 16-governance-quality | 4 Hero | Tags and governed tags, ABAC, data quality monitoring, certification, lineage | quality map | ? |
| 17-agent-factory | 4 Hero | The agentic factory: agents, bundles, git, human-approved deploy | agent project + CI templates | ? |
| 99-capstone | 4 Hero | End-to-end project, "From Zero to Hero" | full bundle | ? |

`Free Ed.` is filled by each module author after checking the Free Edition limits in the docs (do not assume).
Run order for writers: 09 first (it defines the lab conventions all others reuse), then 00/01/02, then the rest in parallel.

## Books (narrative frame, see docs/NARRATIVE.md)
Prologue 00, 01, 02 · Inferno/nigredo 03, 04 · Purgatorio/albedo 05, 07, 08 · Paradiso/citrinitas 06, 14 · The Return/rubedo 09, 10, 11, 12, 13, 15, 16, 17, 99.
New: `15-sharing` (Condividere: sharing data and knowledge, only what the official docs confirm) and `99-capstone` close the fourth book.
