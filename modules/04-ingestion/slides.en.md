<!-- slide dark | eyebrow: Inferno - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_III -->
<p class="canto-verse">Come d’autunno si levan le foglie<br>l’una appresso de l’altra, fin che ’l ramo<br>vede a la terra tutte le sue spoglie,</p>

<small>Dante, Inferno III, 112-114</small>

**Remake:** Cadono i file giù come le foglie,<br>ma il checkpoint tiene il conto di ciascuno:<br>una volta soltanto li raccoglie.

<small>*Gloss (ours): The files fall like leaves, but the checkpoint keeps count of each one: it gathers them only once.*</small>

Nigredo, the blackening: ingestion and connectors.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/ingestion/ -->
## Sara's mission: the files are late again

<p class="mission">Monday, 8:00. DataDevilAngel gets order files from a partner, a Salesforce export and a Kafka topic from the web shop. Gigi, the ancient legacy script, re-reads every file every night. Someone renamed a column and Gigi died at 3 a.m. Nobody knows if a file was loaded twice.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🎯 Goal
Incremental, repeatable, governed ingestion.
</div>
<div class="card" markdown="1">
#### 🧰 Method
Pick the right tool. Do not write folder loops.
</div>
</div>

<div class="joke" markdown="1">
Gigi has never been late. Gigi has also never been right.
</div>

Note: Ask who has written a "list the folder and load" loop. The module is a decision guide first, a lab second. The story is fictional.

<!-- slide light | eyebrow: 02 - Map | src: https://docs.databricks.com/aws/en/ingestion/, https://docs.databricks.com/aws/en/ingestion/overview -->
## The map: three layers

The docs say: start with the most managed layer.

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Managed connectors
Lakeflow Connect. Most automation, for supported sources: databases, SaaS apps, files, streams.
</div>
<div class="card" markdown="1">
#### Lakeflow pipelines
Streaming tables, `read_files`, Auto Loader inside a pipeline.
</div>
<div class="card" markdown="1">
#### Structured Streaming
Most customizable. You write the code.
</div>
</div>

Not copying data at all? Lakehouse Federation and OpenSharing are the "ingestion alternatives" the docs name.

Note: Layers are ordered from most managed to most customizable. The hub page says "Databricks recommends starting with the most managed layer." Do not claim managed always wins: it depends on the source.

<!-- slide light | eyebrow: 03 - Files | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/, https://docs.databricks.com/aws/en/volumes/ -->
## Files in cloud storage: Auto Loader

- Incrementally processes new files as they arrive, with a Structured Streaming source called `cloudFiles`.
- Formats: JSON, CSV, XML, Parquet, Avro, ORC, text, binary.
- Reads from S3, ADLS, GCS and Unity Catalog volumes (`/Volumes/...`).
- Remembers what it saw in the **checkpoint**, so each file is processed once.

<div class="flow" markdown="1">
<span class="step">new file lands</span><span class="arrow">→</span><span class="step">Auto Loader notices</span><span class="arrow">→</span><span class="step gold">checkpoint remembers</span><span class="arrow">→</span><span class="step">bronze table</span>
</div>

```python
spark.readStream.format("cloudFiles") \
  .option("cloudFiles.format", "json") \
  .option("cloudFiles.schemaLocation", state_path) \
  .load("/Volumes/<catalog>/<schema>/<volume>/orders")
```

Note: Volume path format is /Volumes/<catalog>/<schema>/<volume>/<path>, same in Spark, SQL and Python. The checkpoint stores discovered file metadata, which gives exactly-once processing per the docs.

<!-- slide light | eyebrow: 04 - Files | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/ -->
## Auto Loader or COPY INTO?

| | `COPY INTO` | Auto Loader |
|---|---|---|
| Good for | thousands of files over time | millions of files or more |
| Discovery cost | more operations | fewer operations |
| Schema changes | not as strong (docs) | better inference and evolution |
| Re-load a subset of files | easier | harder |

`COPY INTO` is retriable and idempotent: files already loaded are skipped.

<div class="callout tip" markdown="1">
Docs today: SQL users should use **streaming tables**. They call `CREATE STREAMING TABLE` the recommended alternative to `COPY INTO`.
</div>

<div class="joke" markdown="1">
Choosing a tool is like choosing a side: angel or devil, but decide before the 3 a.m. alert.
</div>

Note: Rows paraphrase the section "When to use COPY INTO and when to use Auto Loader". The numbers "thousands" and "millions" are the docs' orders of magnitude, not hard limits. COPY INTO is not deprecated in the docs we read, but the recommendation moved.

<!-- slide light | eyebrow: 05 - SQL | src: https://docs.databricks.com/aws/en/ldp/dbsql/streaming, https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files -->
## Streaming tables: Auto Loader in SQL

```sql
CREATE OR REFRESH STREAMING TABLE raw_orders
AS SELECT * FROM STREAM read_files(
  '/Volumes/<catalog>/<schema>/<volume>/source_data',
  format => 'json');
```

- `read_files` uses Auto Loader when you use `STREAM`.
- A refresh only processes rows that arrived after the last update.
- `REFRESH STREAMING TABLE raw_orders;` triggers it by hand; add `FULL` to reprocess everything.

<div class="callout warn" markdown="1">
Full refresh on a source that does not keep its history can lose data. Check before you use it.
</div>

Note: Standalone streaming tables run on a dedicated serverless pipeline per the docs. We do not teach warehouse requirements because that page was not read; send people to the docs.

<!-- slide light | eyebrow: 06 - Pipelines | src: https://docs.databricks.com/aws/en/ldp/load -->
## Inside a pipeline

- Docs: "Databricks recommends using Auto Loader in pipelines for most data ingestion tasks from cloud object storage or from files in a Unity Catalog volume."
- Also: use streaming tables for most ingestion use cases.
- In a pipeline you do not set schema or checkpoint locations: the pipeline manages them.
- With Unity Catalog, load files through external locations.
- Message buses: `read_kafka`, `read_pubsub`, `read_sqs`.

You meet pipelines in module 05.

Note: The product is Lakeflow Spark Declarative Pipelines (docs title: Spark Declarative Pipelines on Lakeflow). Keep this slide short: pipelines are module 05. `read_sqs` needs a recent pipeline channel per the page: check it before you teach it.

<!-- slide light | eyebrow: 07 - Schema | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/patterns -->
## Schema inference and evolution

- `cloudFiles.schemaLocation` switches on inference and evolution. Samples the first 50 GB or 1000 files.
- JSON, CSV and XML columns come back as **strings** unless you set `cloudFiles.inferColumnTypes` to `true`.
- Avro and Parquet keep the types written in the file.
- Pin what you know with `cloudFiles.schemaHints`.

```python
.option("cloudFiles.schemaHints", "tags map<string,string>, version int")
```

Note: Strings by default is a common surprise: amounts arrive as text. The schema page says JSON, CSV and XML are inferred as strings unless `cloudFiles.inferColumnTypes` is true. The lab sets it to true. `read_files` (previous slides) infers exact column types by default, per the patterns page.

<!-- slide dark | eyebrow: 08 - Schema | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema -->
## A new column arrives: four choices

| `cloudFiles.schemaEvolutionMode` | What happens |
|---|---|
| `addNewColumns` | Stream fails once, schema updated, restart continues. Default without a schema. |
| `rescue` | Schema never changes, stream keeps going, new columns land in rescued data. |
| `failOnNewColumns` | Stream fails until you update the schema or remove the file. |
| `none` | New columns ignored. Default when you give a schema. |

A fifth, `addNewColumnsWithTypeWidening`, is Public Preview (DBR 16.4+).

Note: The failure in addNewColumns is by design: the job must restart, so put retries on the task. Type widening is Preview: mention, do not build on it.

<!-- slide light | eyebrow: 09 - Bad data | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/patterns -->
## Rescued data: nothing silently lost

Auto Loader adds a `_rescued_data` column when it infers the schema.

- Holds columns missing from the schema, type mismatches and case mismatches.
- Stored as a JSON blob with the **source file path**.
- Rename it with `rescuedDataColumn`.

```sql
SELECT order_id, _rescued_data
FROM <catalog>.dev_bronze.partner_orders
WHERE _rescued_data IS NOT NULL;
```

Note: This is the bronze safety net: keep raw data, fix in silver (module 06). Query it regularly, otherwise it hides problems.

<!-- slide light | eyebrow: 10 - Detection | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes -->
## How does it find new files?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📂 Directory listing
The default. Lists the folder. No extra permissions.
</div>
<div class="card" markdown="1">
#### 🔔 File notification
Uses queue services in your cloud account. The docs recommend file events for most workloads.
</div>
<div class="card" markdown="1">
#### 📦 On volumes
Directory listing is supported. File notification without file events is not.
</div>
</div>

File events: S3, ADLS, GCS on DBR 14.3 LTS or above. The docs recommend moving from directory listing to file events.

Note: The docs say Databricks recommends file notification mode using file events for most workloads. On volumes we stay with listing in the lab. The two sub-pages with setup steps were not read: send people there.

<!-- slide light | eyebrow: 11 - Connect | src: https://docs.databricks.com/aws/en/ingestion/overview -->
## Lakeflow Connect: connectors by source type

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Database
MySQL, PostgreSQL, Oracle, SQL Server, with change data capture.
</div>
<div class="card" markdown="1">
#### SaaS
Salesforce, HubSpot, Jira, Workday.
</div>
<div class="card" markdown="1">
#### File and streaming
Cloud storage, Google Drive, SharePoint. Kafka, RabbitMQ.
</div>
</div>

Also: query-based connectors (no CDC), direct write with the Zerobus Ingest API, and community connectors **without Databricks SLAs**.

<div class="callout warn" markdown="1">
Check the connector page before promising a source.
</div>

Note: The overview page does not give Beta or GA labels, so we do not either. Free Edition excludes the CDC database connectors, because their gateway needs classic compute.

<!-- slide light | eyebrow: 12 - Sources | src: https://docs.databricks.com/aws/en/ingestion/sftp, https://docs.databricks.com/aws/en/connect/streaming/kafka -->
## SFTP and Kafka as documented

**SFTP**: a file connector that "extends Auto Loader". Needs Unity Catalog, a connection, DBR 17.3+.

```sql
CREATE OR REFRESH STREAMING TABLE sftp_bronze
AS SELECT * FROM STREAM read_files(
  "sftp://<user>@<host>:<port>/<path>", format => "csv")
```

Not supported in `COPY INTO`, `spark.read` or `dbutils.ls`.

**Kafka**: Structured Streaming source. Needs `kafka.bootstrap.servers` and one of `subscribe`, `subscribePattern`, `assign`. Key and value arrive as **binary**: cast them.

Docs for incremental batch loading: Kafka with `Trigger.AvailableNow`.

Note: Neither page shows a maturity label, so we show none. PEM private key is the recommended SFTP auth. Kafka authentication has its own page we did not read.

<!-- slide light | eyebrow: 13 - Federation | src: https://docs.databricks.com/aws/en/query-federation/ -->
## Lakehouse Federation: query it where it lives

- Governed, **read-only** access to external data through Unity Catalog foreign catalogs.
- Query federation: JDBC with pushdown to MySQL, PostgreSQL, SQL Server, Snowflake, BigQuery and others.
- Catalog federation: queries run on Databricks compute against object storage (for example Glue, Hive metastores).
- Steps: connection, foreign catalog, grants, query.

Good for ad hoc reporting and proofs of concept. For high volume or low latency the docs point to Lakeflow Connect.

Note: The page title is "Connect to external databases and catalogs". The exact SQL for connections is not on that page, so read the linked pages in class.

<!-- slide dark | eyebrow: 14 - Watch it happen | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog, https://docs.databricks.com/aws/en/volumes/utility-commands -->
## Lab: from files to bronze

<div class="flow" markdown="1">
<span class="step">land batch 1</span><span class="arrow">→</span><span class="step">Auto Loader</span><span class="arrow">→</span><span class="step">land batch 2 (new column)</span><span class="arrow">→</span><span class="step gold">rescue</span><span class="arrow">→</span><span class="step">batch 3: fail, rerun</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle run land_and_ingest -t dev --profile <your-profile>

*Landed 3 files (150 rows) for batch 1*

*Rows now in ...bronze.partner_orders: 150*
</div>
{: .fragment }

Checkpoint and schema live in the volume, **outside** the source folder. Expected output follows the code and the docs: the author has not run the lab.

Note: Open lab/README.md. Everything is deployed with a bundle (module 09 conventions). Say clearly the lab was written from the docs and not executed by the author.

<!-- slide light | eyebrow: 15 - Pitfalls | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔤 Everything is a string
Forgot `inferColumnTypes`. Amounts arrived as text.
</div>
<div class="card" markdown="1">
#### 🕳️ Nobody read `_rescued_data`
The safety net only works if someone looks.
</div>
<div class="card" markdown="1">
#### 💥 The stream failed on purpose
`addNewColumns` and `failOnNewColumns` fail by design. Add retries.
</div>
</div>

<div class="callout danger" markdown="1">
Checkpoint and schema information: keep them in a Unity Catalog managed location, never nested under the table directory (docs), and do not delete them by hand: they hold the stream's state. Also: `COPY INTO` for a folder heading to millions of files, a connector promised from memory, Kafka `value` read as text (it is binary).
</div>

Note: Pitfalls about strings, rescued data and failing modes are in the docs. The location advice is from the Unity Catalog page. Deleting the checkpoint by hand is our inference from the checkpoint holding file state (RocksDB, per the Auto Loader page).

<!-- slide dark | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/ -->
## Mini quiz

1. Which tool when you expect millions of files over time?
2. What is `_rescued_data`?
3. Which evolution mode never changes the schema, keeps the stream running and puts new columns in the rescued data column?
4. What do the docs call the recommended alternative to `COPY INTO`?

Answers: Auto Loader. A JSON blob of data that did not fit the schema, with the file path. `rescue`. Streaming tables (`CREATE STREAMING TABLE`).

<div class="joke" markdown="1">
Answers at the bottom. Gigi gets no vote.
</div>

Note: Give two minutes, then reveal. Full quiz in the theory page.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/ingestion/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Ingestion Wrangler
- You can choose between Auto Loader, COPY INTO, streaming tables, Lakeflow Connect and federation.
- You can land files from a volume into bronze and control schema evolution.
- You can find bad data in `_rescued_data`.
- Next: the lab, the theory recap, then module 05 (pipelines).
</div>

Note: Recap: start with the most managed layer that fits; files go through Auto Loader or streaming tables; databases and SaaS through Lakeflow Connect; reading in place is federation. SFTP and Kafka are documented, check maturity on the page.

