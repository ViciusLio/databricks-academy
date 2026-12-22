# Theory recap: Lakeflow Spark Declarative Pipelines

Names: the product was Delta Live Tables (DLT), then Lakeflow Declarative Pipelines, and is now **Lakeflow Spark Declarative Pipelines (SDP)**; the docs landing page is titled "Spark Declarative Pipelines on Lakeflow" ([docs](https://docs.databricks.com/aws/en/ldp/); rename: [release note](https://docs.databricks.com/aws/en/release-notes/product/2025/november#lakeflow-declarative-pipelines-has-been-renamed-to-lakeflow-spark-declarative-pipelines)). The Python reference says the `dlt` module "has been replaced by" `pyspark.pipelines` and that `dlt` may still be used ([Python reference](https://docs.databricks.com/aws/en/ldp/developer/python-ref)).

## Key concepts
- A **pipeline** is the unit of development and execution; it contains flows, streaming tables, materialized views and sinks ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
- A **streaming table** processes each record once, assuming an append-only source; docs recommend it for most ingestion ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
- A **materialized view** is recomputed as needed; use it for joins, aggregations or sources whose rows change ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
- A **view** (Python `temporary_view`) is evaluated on demand and not persisted ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
- A **flow** reads a source, applies your logic and writes to a target ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
- Python: `from pyspark import pipelines as dp`, with `@dp.table` (streaming table), `@dp.materialized_view`, `@dp.temporary_view`, `@dp.append_flow` ([Python reference](https://docs.databricks.com/aws/en/ldp/developer/python-ref)). SQL: `CREATE [OR REFRESH] STREAMING TABLE`, `CREATE [OR REFRESH] MATERIALIZED VIEW`, `CREATE FLOW`, `AUTO CDC INTO` ([streaming table](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table), [materialized view](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view), [SQL reference](https://docs.databricks.com/aws/en/ldp/developer/sql-ref)).
- Python and SQL files can be mixed in one pipeline ([tutorial](https://docs.databricks.com/aws/en/ldp/tutorial-pipelines)).

## Expectations
- Three actions: warn (default, rows kept), drop, fail (update fails and a table update is rolled back) ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Python: `dp.expect`, `dp.expect_or_drop`, `dp.expect_or_fail` and the `_all` variants taking a dict. SQL: `CONSTRAINT name EXPECT (...) [ON VIOLATION DROP ROW | FAIL UPDATE]` ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Constraints cannot use custom Python functions, external service calls or subqueries on other tables; names are unique per dataset ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Supported on streaming tables, materialized views and temporary views; not with AUTO CDC FROM SNAPSHOT ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Metrics for warn and drop are in the pipeline UI and the event log; with fail, no metrics are recorded ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).

## AUTO CDC
- "The AUTO CDC APIs replace the APPLY CHANGES APIs and have the same syntax"; APPLY CHANGES is still available but AUTO CDC is recommended ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- SQL: `CREATE FLOW ... AS AUTO CDC INTO target FROM stream(source) KEYS (...) SEQUENCE BY ... STORED AS SCD TYPE 1|2`. Python: `dp.create_auto_cdc_flow(target=..., source=..., keys=[...], sequence_by=...)` ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- SCD type 1 overwrites; type 2 keeps history with `__START_AT` and `__END_AT`, current rows have `__END_AT` null ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- Sequencing values must be sortable; NULL is not supported ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- Requires serverless pipelines or Pro or Advanced edition ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).

## Modes, refresh, development and production
- Triggered (default) stops after refreshing; continuous keeps processing. Docs recommend a continuous job over setting pipeline mode to continuous for production ([pipeline mode](https://docs.databricks.com/aws/en/ldp/concepts/pipeline-mode)).
- Updates from the UI or editor use fast-start behaviour (cluster reuse, retries disabled); updates from Jobs or the API use automatic retry ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Full refresh clears streaming tables and checkpoints and reprocesses all records; docs recommend it only when necessary. `pipelines.reset.allowed = false` blocks it per table ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Bundle target `mode: development` marks pipelines `development: true`; `mode: production` validates `development: false` ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)).
- Serverless pipelines require Unity Catalog and the ADVANCED edition ([serverless](https://docs.databricks.com/aws/en/ldp/serverless)).

## Bundle resource and CLI
- `resources.pipelines.<name>` keys include name, catalog, schema, serverless, libraries, configuration, channel, edition, run_as. Exactly one of schema or target (legacy) ([bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)).
- Configuration keys are read with `spark.conf.get("key")` in Python and `${key}` in SQL ([parameters](https://docs.databricks.com/aws/en/ldp/parameters)).
- `databricks bundle run [flags] [KEY]` runs a job, pipeline, app or script ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Best practices
- Start with streaming tables for ingestion, materialized views for joins and aggregations ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
- Prefer serverless for new pipelines ([serverless](https://docs.databricks.com/aws/en/ldp/serverless)).
- Put rules in expectations. The page: drop removes invalid records; use fail "when invalid records are unacceptable" ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Run full refresh rarely ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Our advice, not a docs sentence: deploy dev and prod from the same bundle with different schemas. Deployment modes: [docs](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes).

## Common pitfalls
- Dataset functions must return a DataFrame; do not call `collect()`, `count()`, `toPandas()`, `save()`, `saveAsTable()`, `start()` or `toTable()` inside them ([Python reference](https://docs.databricks.com/aws/en/ldp/developer/python-ref)).
- `ALTER TABLE` is disallowed on streaming tables ([streaming table](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table)).
- Old YAML or code: `import dlt`, `apply_changes`, `target:`. `target` is legacy in favour of `schema` ([bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)).
- Setting `edition` below ADVANCED together with `serverless: true` conflicts with the serverless requirement ([serverless](https://docs.databricks.com/aws/en/ldp/serverless)).
- A full refresh reprocesses from the source: data files no longer in the source directory are dropped from the target table ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Free Edition: one active pipeline per pipeline type ([limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)); CLI and bundles on Free Edition are not documented, test first.

## Quiz (5 questions, answers at the bottom)
1. Which expectation action keeps the bad rows and only records a metric?
2. What replaces APPLY CHANGES, and what changed in the syntax?
3. Which dataset type fits a join plus an aggregation, and why?
4. What does `mode: production` check about pipelines in a bundle target?
5. Why do you never call `count()` inside a dataset function?

**Answers**
1. Warn (`EXPECT` / `dp.expect`), the default ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
2. AUTO CDC (`AUTO CDC INTO`, `create_auto_cdc_flow`); same syntax ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
3. Materialized view: recomputed as needed, suited to joins and aggregations ([concepts](https://docs.databricks.com/aws/en/ldp/concepts)).
4. That pipelines are `development: false` ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)).
5. Dataset functions must return a DataFrame; actions like `count()` are not allowed there ([Python reference](https://docs.databricks.com/aws/en/ldp/developer/python-ref)).

## Official sources
- [Spark Declarative Pipelines on Lakeflow](https://docs.databricks.com/aws/en/ldp/) | [Pipeline concepts](https://docs.databricks.com/aws/en/ldp/concepts) | [Expectations](https://docs.databricks.com/aws/en/ldp/expectations) | [AUTO CDC](https://docs.databricks.com/aws/en/ldp/cdc)
- [Updates](https://docs.databricks.com/aws/en/ldp/updates) | [Pipeline mode](https://docs.databricks.com/aws/en/ldp/concepts/pipeline-mode) | [Parameters](https://docs.databricks.com/aws/en/ldp/parameters) | [Serverless](https://docs.databricks.com/aws/en/ldp/serverless)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) | [Pipelines tutorial](https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial) | [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) | [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
