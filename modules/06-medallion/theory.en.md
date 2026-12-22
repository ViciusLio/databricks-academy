# Theory recap: Medallion in practice

Recap page for module 06. Every factual claim is followed by a link to the official docs, read on 2026-12-22. What is **our** opinion or design choice is marked as such. Pipeline product name in the docs: "Spark Declarative Pipelines on Lakeflow" (we say Lakeflow Spark Declarative Pipelines, SDP, in the course).

## Key concepts

**The pattern.** The medallion architecture is a series of data layers that denote the quality of data in the lakehouse: bronze (raw), silver (validated), gold (enriched). Its goal is to improve structure and quality step by step, so it is also called a multi-hop architecture. Following it is "a recommended best practice but not a requirement". ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Who uses which layer.** Bronze: data engineers, data operations, compliance and audit. Silver: data engineers, analysts, data scientists. Gold: business analysts, BI developers, data scientists and ML engineers, executives, operational teams. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Bronze.** Keeps the raw state of the source, is appended incrementally, serves workloads that build silver (not analysts), is the single source of truth and allows reprocessing and auditing. Minimal validation: store most fields as string, VARIANT or binary and add metadata columns such as `_metadata.file_name`. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Silver.** Built by reading bronze (or other silver) tables. Databricks does not recommend writing to silver directly from ingestion. Reads from bronze should mostly be streaming when sources are append-only; batch reads are for small datasets. Silver always includes at least one validated, non-aggregated representation of each record. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Gold.** Highly refined views for analytics, dashboards, ML. Modeled with a dimensional model (relationships and measures). Some customers run several gold layers (HR, finance, IT). Large history is typically accessed in silver and not materialized in gold. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Change data capture (CDC).** A CDC feed carries, for each change, the operation (INSERT, UPDATE, DELETE), the data and a sequence number or timestamp that gives a deterministic order, so late and out-of-order arrivals are applied correctly. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))

**SCD Type 1 and Type 2.** Type 1 overwrites and keeps only the latest version of each record. Type 2 keeps full history; `__START_AT` and `__END_AT` mark the validity of each version and active rows have `__END_AT = NULL`. Bitemporal tables (not covered here) add a second timeline. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture), [AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc))

**AUTO CDC.** The AUTO CDC APIs replace the APPLY CHANGES APIs and have the same syntax. `AUTO CDC` is for a source with a CDC feed, `AUTO CDC FROM SNAPSHOT` for a source that only offers snapshots. They need a serverless pipeline or the Pro or Advanced edition. ([AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc))

## Best practices

1. **Keep bronze raw and minimal.** Store fields as string, VARIANT or binary and add provenance columns. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
2. **Do not write to silver straight from ingestion.** Read from bronze (the docs "do not recommend" it). ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
3. **Use streaming tables to ingest and expectations to check.** Databricks recommends streaming tables for most ingestion use cases and Auto Loader for files in cloud storage or a volume. Expectations have three actions: warn (default, keeps the rows), drop, fail. ([Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load), [Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
4. **Validate before AUTO CDC.** AUTO CDC evaluates expectations on the resulting target row, not on the incoming change record. ([AUTO CDC APIs, Limitations](https://docs.databricks.com/aws/en/ldp/cdc))
5. **Give every change feed a real sequence.** The sequencing column must be sortable, NULL values are not supported, and one key must have one distinct update per sequence value. ([AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc), [Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))
6. **Pick SCD Type 1 or 2 per table, from the question asked.** Type 1 for "what is true now", also useful because downstream materialized views can refresh incrementally. Type 2 for audit, point-in-time and trend questions. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))
7. **Keep rejected rows.** The docs show a quarantine pattern with expectations and private tables. Our lab uses a simpler inverse filter with the same goal. ([Expectation patterns](https://docs.databricks.com/aws/en/ldp/expectation-patterns))
8. **Model gold for the reader.** Dimensional model, pre-aggregates for repeated questions (materialized views). ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
9. **Choose freshness on purpose.** Continuous incremental ingestion costs more and has lower latency; triggered incremental costs less and has higher latency. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
10. **Land files in a Unity Catalog volume** rather than an ungoverned path, so lineage and access control reach the landing zone. ([Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load))
11. **Parameterize, do not copy.** Pipeline parameters (SQL only, string values, `:name` syntax) let the same code run on dev and prod. In a bundle they sit under `parameters:` of the pipeline. ([Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters))
12. **Layout and naming (our opinion, not a docs rule).** The docs example puts each layer in its own schema (`ops.bronze`, `ops.silver`, `ops.gold`). Choose schema-per-layer or prefix-per-layer, write the rule down, and give each layer an owner and its own grants. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

## Tools and building blocks used in the lab

| Piece | What it is | Docs |
|---|---|---|
| Streaming table | Incremental table backed by a pipeline; ingests with `STREAM read_files(...)` | [CREATE STREAMING TABLE](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table), [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files) |
| Materialized view | Precomputed result kept up to date by the pipeline (gold) | [CREATE MATERIALIZED VIEW](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view) |
| Expectation | Named SQL check with an action on violation | [Expectations](https://docs.databricks.com/aws/en/ldp/expectations) |
| AUTO CDC flow | Applies a change feed as SCD Type 1 or 2 | [AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc) |
| `try_cast` | Returns NULL instead of an error for an invalid value | [try_cast](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_cast) |
| Bundle resources | `schemas`, `volumes`, `pipelines`, `jobs` in YAML | [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) |
| `bundle run` | Runs a job or pipeline; `--params k=v` sets job parameters | [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) |

## Common pitfalls

- **Ingestion straight into silver.** Schema changes and corrupt records become failures. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
- **Analysts querying bronze.** Bronze is not meant for them. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
- **Expectations after AUTO CDC.** They see the target row, not the event; and NOT NULL columns of an AUTO CDC target are created nullable unless they are in a primary key, so use an expectation to keep NULLs out. ([AUTO CDC APIs, Limitations](https://docs.databricks.com/aws/en/ldp/cdc))
- **`fail` expectations in a continuous pipeline.** A failure stops the flow, all dependent flows and the pipeline; in a triggered pipeline one failing flow does not make parallel flows fail. For more control, split validation into a separate pipeline. ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
- **A check that returns NULL.** Our own lesson from the lab: a row whose check is NULL can fall out of both the "valid" and the "quarantine" path unless you handle it (`coalesce(..., false)`). Not stated in the docs: verify it on your data.
- **Dropping rows with no trace.** `drop` counts rows in the metrics but does not keep them; keep a quarantine table if you need the rows. ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
- **Expectation limits.** Constraints cannot use custom Python functions, external calls or subqueries on other tables; metrics are only available for streaming tables, materialized views and temporary views. ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
- **Changing the default catalog or schema** of a pipeline without fully qualified names: the next run creates the tables in the new place and marks the old ones inactive. ([Use Unity Catalog with pipelines](https://docs.databricks.com/aws/en/ldp/unity-catalog))
- **Date filters in parameterized pipelines** can trigger a full refresh each update (filtering on both sides of a range invalidates incremental processing of materialized views). ([Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters))
- **Free Edition promises.** The Free Edition pages list Lakeflow pipelines (one active per type) and serverless compute, but do not mention the CLI or bundles: UNVERIFIED, test before you teach it. ([Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations))

## Quiz (5 questions, answers at the bottom)

1. In the docs' medallion table, who is the intended user of bronze, and who of gold?
2. Why does the docs advise against writing to silver directly from ingestion?
3. A change feed has `op` and `seq`. An older UPDATE (seq 2) arrives after a newer one (seq 3) for the same key. With AUTO CDC SCD Type 1, which version stays in the target?
4. Why should data quality checks run before the AUTO CDC flow and not on its target?
5. Your boss wants "the full history of customer addresses for audits". SCD Type 1 or Type 2, and which two columns tell you whether a row is current?

### Answers

1. Bronze: data engineers, data operations, compliance and audit. Gold: business analysts and BI developers, data scientists and ML engineers, executives and decision makers, operational teams. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
2. Writing directly from ingestion introduces failures from schema changes or corrupt records in the sources. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
3. The seq 3 version. Events are applied in sequence order and late events older than the current version are dropped in SCD Type 1. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture), [AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc))
4. AUTO CDC evaluates expectations on the resulting target row, not on the incoming change record. ([AUTO CDC APIs, Limitations](https://docs.databricks.com/aws/en/ldp/cdc))
5. SCD Type 2. `__START_AT` and `__END_AT`: a current row has `__END_AT = NULL`. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))

## Official sources
- [What is the medallion lakehouse architecture?](https://docs.databricks.com/aws/en/lakehouse/medallion)
- [The AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc)
- [Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture)
- [Manage data quality with pipeline expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- [Expectation recommendations and advanced patterns](https://docs.databricks.com/aws/en/ldp/expectation-patterns)
- [Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load)
- [Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters)
- [Use Unity Catalog with pipelines](https://docs.databricks.com/aws/en/ldp/unity-catalog)
- [CREATE STREAMING TABLE (pipelines)](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table)
- [CREATE MATERIALIZED VIEW (pipelines)](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view)
- [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files)
- [Develop pipelines with Declarative Automation Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Databricks Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
