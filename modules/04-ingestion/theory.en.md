# Theory recap: Ingestion and connectors

Checked against the live AWS docs on 2026-12-22. Other clouds may differ. Anything the docs did not state is marked.

## Key concepts

- **Three layers.** Databricks recommends starting with the most managed layer: managed connectors (Lakeflow Connect), then Lakeflow pipelines, then Structured Streaming. [Ingestion hub](https://docs.databricks.com/aws/en/ingestion/)
- **Auto Loader** incrementally processes new files in cloud storage through the `cloudFiles` Structured Streaming source. Formats: JSON, CSV, XML, Parquet, Avro, ORC, text, binary. Locations: S3, ADLS, GCS, Unity Catalog volumes. [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/)
- **COPY INTO** loads files into a Delta table; it is retriable and idempotent, and already loaded files are skipped. [COPY INTO](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/)
- **Streaming tables** are the SQL way: `CREATE OR REFRESH STREAMING TABLE ... AS SELECT ... FROM STREAM read_files(...)`. A refresh appends only new data. [Streaming tables](https://docs.databricks.com/aws/en/ldp/dbsql/streaming), [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files)
- **Lakeflow Connect** organizes connectors by source type: database (with CDC), SaaS, file, streaming, query-based, and direct write. [What is Lakeflow Connect?](https://docs.databricks.com/aws/en/ingestion/overview)
- **Lakehouse Federation** gives governed, read-only access to external data through foreign catalogs; it comes as query federation (JDBC) and catalog federation. [Federation](https://docs.databricks.com/aws/en/query-federation/)
- **Volumes** are addressed as `/Volumes/<catalog>/<schema>/<volume>/<path>` in Spark, SQL and Python. [Volumes](https://docs.databricks.com/aws/en/volumes/)

## Choosing the tool

| Situation | Docs say | Source |
|---|---|---|
| Files, SQL user | Use streaming tables; they are the recommended alternative to `COPY INTO`. | [hub](https://docs.databricks.com/aws/en/ingestion/), [COPY INTO](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/) |
| Files in a pipeline | Auto Loader for most ingestion from object storage or volumes; streaming tables for most ingestion use cases. | [Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load) |
| Thousands of files over time | `COPY INTO` is an option. | [Cloud object storage](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/) |
| Millions of files or more | Use Auto Loader (fewer discovery operations, better schema evolution). | [Cloud object storage](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/) |
| Database or SaaS source | Managed connectors in Lakeflow Connect. | [overview](https://docs.databricks.com/aws/en/ingestion/overview) |
| Ad hoc query without copying | Lakehouse Federation; for higher volume and lower latency the docs recommend Lakeflow Connect. | [Federation](https://docs.databricks.com/aws/en/query-federation/) |
| SFTP server | The SFTP connector, "extends Auto Loader". Needs Unity Catalog, a connection and DBR 17.3+. Not supported in `COPY INTO`, `spark.read`, `dbutils.ls`. | [SFTP](https://docs.databricks.com/aws/en/ingestion/sftp) |
| Kafka topic | Structured Streaming `kafka` source, or `read_kafka` in SQL. For incremental batch loading use `Trigger.AvailableNow`. | [Kafka](https://docs.databricks.com/aws/en/connect/streaming/kafka) |

Maturity labels (Beta, Preview, GA) were not stated on the Lakeflow Connect overview, SFTP or Kafka pages: check them before you commit.

## Best practices

1. **Set `cloudFiles.schemaLocation`** to turn on inference and evolution; keep it and the checkpoint in a Unity Catalog managed location, not nested under the table directory. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema), [Auto Loader with Unity Catalog](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog)
2. **Decide the evolution mode on purpose.** `addNewColumns` (default without a schema) fails once and continues after restart; `rescue` never changes the schema; `failOnNewColumns` stops until you act; `none` ignores new columns. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
3. **Get real types.** JSON, CSV and XML infer strings unless `cloudFiles.inferColumnTypes` is `true`; add `cloudFiles.schemaHints` for what you know. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
4. **Keep and query `_rescued_data`.** It holds mismatched or unexpected data as JSON with the source file path. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
5. **Use `trigger(availableNow=True)`** for scheduled incremental runs: the docs' Unity Catalog example does it. [Auto Loader with Unity Catalog](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog)
6. **Detection mode:** directory listing is the default and needs no extra permissions; the docs recommend file notification with file events for most workloads (S3, ADLS, GCS, DBR 14.3 LTS+). [File detection modes](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes)
7. **Let the job restart the stream** when a mode fails by design: the docs recommend running Auto Loader streams from Lakeflow Jobs so they restart automatically. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
8. **Avoid a full refresh of a streaming table** whose source does not keep the full history (the docs: not recommended, it truncates existing data). [Streaming tables](https://docs.databricks.com/aws/en/ldp/dbsql/streaming)
9. **Cast Kafka `key` and `value`:** they are always byte arrays. [Kafka](https://docs.databricks.com/aws/en/connect/streaming/kafka)

## Common pitfalls

- Strings everywhere (no `inferColumnTypes`). [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
- Surprised by a failing stream after a new column: that is the documented `addNewColumns` behaviour. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
- Ignoring `_rescued_data`.
- `COPY INTO` for a folder growing into millions of files. [Cloud object storage](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/)
- Expecting SFTP in `COPY INTO` or `dbutils.ls`. [SFTP](https://docs.databricks.com/aws/en/ingestion/sftp)
- Expecting file notification on volumes without file events: not supported. [File detection modes](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes)
- Relying on community connectors as if they had an SLA: they are not backed by Databricks SLAs. [overview](https://docs.databricks.com/aws/en/ingestion/overview)
- Promising a connector or a Free Edition feature without checking: Free Edition pages do not mention Auto Loader or volumes, and exclude CDC database connectors of Lakeflow Connect. [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 questions, answers at the bottom)

1. You expect millions of files over time in a bucket. Which ingestion tool do the docs point to?
2. Which option enables Auto Loader schema inference and evolution?
3. A new column appears in the files. With `cloudFiles.schemaEvolutionMode = rescue`, where does it go and does the stream fail?
4. What does the docs' hub call the recommended alternative to `COPY INTO` for SQL users?
5. True or false: Lakehouse Federation lets you write back to the external database.

**Answers**

1. Auto Loader (fewer discovery operations than `COPY INTO`).
2. `cloudFiles.schemaLocation`.
3. Into the rescued data column (`_rescued_data` by default); the schema does not evolve and the stream does not fail.
4. `CREATE STREAMING TABLE` (streaming tables).
5. False. Both query and catalog federation are read-only; for write access the page points to Spark data sources.

## Official sources

- https://docs.databricks.com/aws/en/ingestion/
- https://docs.databricks.com/aws/en/ingestion/overview
- https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/
- https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/
- https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/
- https://docs.databricks.com/aws/en/ldp/dbsql/streaming
- https://docs.databricks.com/aws/en/query-federation/
- https://docs.databricks.com/aws/en/ingestion/sftp
- https://docs.databricks.com/aws/en/connect/streaming/kafka
