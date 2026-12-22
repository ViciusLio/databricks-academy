<!-- slide title | eyebrow: 05 - Pipelines -->
# Lakeflow Pipelines: <span class="accent">declare</span> your data flow

You say what the tables should contain. The pipeline works out how to keep them fresh.

Note: About 55 minutes. Product name today: Lakeflow Spark Declarative Pipelines (SDP). The docs landing page is titled "Spark Declarative Pipelines on Lakeflow". Older name: Delta Live Tables (DLT). We use the current names and explain the old ones when you meet them in old code.

<!-- slide dark | eyebrow: Purgatory - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_I -->
<p class="canto-verse">Per correr miglior acque alza le vele<br>omai la navicella del mio ingegno,<br>che lascia dietro a sé mar sì crudele;</p>

<small>Dante, Purgatorio I, 1-3</small>

**Remake:** Sara dichiara il cosa, non le vele:<br>ché il grafo si ricava dalle query,<br>e Gigi resta a mollo in mar crudele.

<small>*Gloss (ours): Sara declares the what, not the sails: the graph is worked out from the queries, and Gigi is left soaking in the cruel sea.*</small>

Albedo, the whitening: Lakeflow Pipelines.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/ldp/ -->
## Sara's mission

<p class="mission">Sara at DataDevilAngel inherits Gigi, a chain of 14 notebooks that builds the daily orders report. One bad file at 3 a.m. and the whole chain stops. Her mission: turn the chain into tables that keep themselves fresh and reject bad orders.</p>

<div class="joke" markdown="1">
Gigi has been running since before the first halo was polished. Nobody has the courage to ask how.
</div>

Note: Ask who has a notebook chain like this. A pipeline is not magic: it is the same logic written as table definitions, with dependencies inferred from the queries. The joke is only a joke, no claim in it.
<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/ldp/, https://docs.databricks.com/aws/en/ldp/concepts -->
## What is a pipeline?

- A **pipeline** is "the unit of development and execution". It holds flows, streaming tables, materialized views and sinks.
- You write SQL or Python files. You do not schedule each step: the pipeline builds a dependency graph.
- Names: Delta Live Tables (DLT) became Lakeflow Declarative Pipelines, then **Lakeflow Spark Declarative Pipelines**. The Apache Spark project has its own Spark Declarative Pipelines.

<div class="callout tip" markdown="1">
Mental model: a pipeline is a folder of table definitions. Run it, and every table is brought up to date in the right order.
</div>

<div class="flow" markdown="1">
<span class="step">landing files</span><span class="arrow">→</span><span class="step">bronze</span><span class="arrow">→</span><span class="step">silver + expectations</span><span class="arrow">→</span><span class="step gold">gold view</span>
</div>

<div class="joke" markdown="1">
The dependency graph is a recipe: dough before toppings, always.
</div>

Note: FACTS records the rename from DLT. The Python reference says the dlt module has been replaced by pyspark.pipelines and that dlt can still be used. Old blog posts and notebooks still say DLT.

<!-- slide light | eyebrow: 03 - Concept | src: https://docs.databricks.com/aws/en/ldp/concepts -->
## Three kinds of dataset

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Streaming table
Processes each new record once, for append-only sources. Docs recommend it for most ingestion.
</div>
<div class="card" markdown="1">
#### Materialized view
A batch result recomputed as needed. Good for joins and aggregations.
</div>
<div class="card" markdown="1">
#### View
Evaluated on demand, not saved. Python name: `temporary_view`.
</div>
</div>

A **flow** reads a source, applies your logic and writes to a target. Most of the time it is implicit.

Note: Rule of thumb from the concepts page: growing source and low latency, use a streaming table. Aggregations, joins or rows that get updated or deleted at the source, use a materialized view. A view is for intermediate steps you do not want to publish.

<!-- slide light | eyebrow: 04 - Syntax | src: https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table, https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view -->
## SQL: two statements to start

```sql
CREATE OR REFRESH STREAMING TABLE customers_bronze
AS SELECT * FROM STREAM read_files(
  "/Volumes/<catalog>/<schema>/landing/customers",
  format => "json");

CREATE OR REFRESH MATERIALIZED VIEW revenue_by_city
AS SELECT city, SUM(amount) AS revenue
FROM orders_silver GROUP BY city;
```

- A streaming table query must be a streaming query: use `STREAM`.
- `OR REFRESH` is optional in the documented syntax.

Note: Syntax from the CREATE STREAMING TABLE and CREATE MATERIALIZED VIEW (pipelines) pages: CREATE [OR REFRESH] [PRIVATE] ... Examples there use OR REFRESH. Paths are placeholders.

<!-- slide light | eyebrow: 05 - Syntax | src: https://docs.databricks.com/aws/en/ldp/developer/python-ref, https://docs.databricks.com/aws/en/ldp/tutorial-pipelines -->
## Python: the current module

```python
from pyspark import pipelines as dp

@dp.table
def orders_bronze():
    return (spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .load(f"{landing}/orders"))

@dp.materialized_view
def revenue_by_city():
    return spark.read.table("orders_silver")...
```

Old code: `import dlt`, `@dlt.table`, `@dlt.view`. Still works, but docs recommend `pipelines`.

Note: Mapping from the docs table: @dlt.table on a streaming dataframe is @dp.table, @dlt.table on a batch dataframe is @dp.materialized_view, @dlt.view is @dp.temporary_view. Functions must return a DataFrame; do not call collect, count or saveAsTable inside them.

<!-- slide light | eyebrow: 06 - Quality | src: https://docs.databricks.com/aws/en/ldp/expectations -->
## Expectations: quality rules in the table

| Action | SQL | Python | What happens |
|---|---|---|---|
| warn | `EXPECT` | `dp.expect` | bad rows kept, metric recorded |
| drop | `... ON VIOLATION DROP ROW` | `dp.expect_or_drop` | bad rows removed |
| fail | `... ON VIOLATION FAIL UPDATE` | `dp.expect_or_fail` | update fails, rolled back |

```sql
CONSTRAINT valid_amount EXPECT (amount > 0) ON VIOLATION DROP ROW
```

Note: Constraints must be plain SQL: no Python functions, no external calls, no subqueries on other tables. Warn is the default. With fail there are no metrics, because the update fails. Metrics for warn and drop are in the pipeline UI and in the event log. The page shows dp.expect in examples; its own lists are slightly inconsistent about the @ sign, so copy the examples.

<!-- slide light | eyebrow: 07 - Demo | src: https://docs.databricks.com/aws/en/ldp/expectations -->
## Live: three rules on the silver table

```python
@dp.table
@dp.expect("known_status", "status IN ('new','paid','shipped')")
@dp.expect_or_drop("has_order_id", "order_id IS NOT NULL")
@dp.expect_or_drop("positive_amount", "amount > 0")
def orders_silver():
    return spark.readStream.table("orders_bronze")...
```

Our synthetic data has two bad rows on purpose. After the run, open the pipeline, Tables tab, **View data quality**.

Note: The lab generates 202 orders, 2 deliberately bad: a null order_id and a negative amount. Expect 2 dropped rows in the metrics. If the numbers differ, do not edit the slide: check the generator and the run.

<!-- slide light | eyebrow: 08 - CDC | src: https://docs.databricks.com/aws/en/ldp/cdc -->
## AUTO CDC: apply a change feed

```sql
CREATE OR REFRESH STREAMING TABLE customers_current;

CREATE FLOW customers_cdc_flow AS AUTO CDC INTO customers_current
FROM stream(customers_bronze)
KEYS (customer_id)
APPLY AS DELETE WHEN operation = "DELETE"
SEQUENCE BY seq
COLUMNS * EXCEPT (operation, seq)
STORED AS SCD TYPE 1;
```

- Python: `dp.create_auto_cdc_flow(...)`. SCD type 2 keeps history.
- Old name: **APPLY CHANGES**. Docs: AUTO CDC APIs "replace" it, same syntax.

Note: SEQUENCE BY orders changes so late events do not overwrite newer data; NULL sequence values are not supported. Type 2 adds __START_AT and __END_AT, and current rows have __END_AT null. AUTO CDC needs serverless pipelines or Pro or Advanced edition.

<!-- slide light | eyebrow: 09 - Running | src: https://docs.databricks.com/aws/en/ldp/concepts/pipeline-mode, https://docs.databricks.com/aws/en/ldp/updates -->
## Triggered or continuous? Refresh or full refresh?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕐 Triggered (default)
Refreshes all tables on the data available, then stops.
</div>
<div class="card" markdown="1">
#### 🌊 Continuous
Keeps processing as data arrives. For continuous runs, docs recommend a continuous *job* over the pipeline's own continuous mode.
</div>
<div class="card" markdown="1">
#### 🔄 Refresh
Processes new records.
</div>
<div class="card" markdown="1">
#### 💣 Full refresh
Clears streaming tables and checkpoints, reprocesses all records. Only when needed.
</div>
</div>

Table property `pipelines.reset.allowed = false` blocks full refresh on a table.

<div class="joke" markdown="1">
Full refresh is the "turn it off and on again" of pipelines. It works, and it takes a while.
</div>

Note: Quoted behaviour: updates started from the UI or editor use fast-start, debugging-focused behaviour (cluster reuse, retries off). Updates from Jobs or the API use automatic retry. Reset checkpoints is a third option that keeps the data.
<!-- slide light | eyebrow: 10 - Dev vs prod | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/ldp/updates -->
## Development vs production

- In a bundle, target `mode: development` marks pipelines `development: true`. Production mode requires `development: false`.
- Dev also prefixes names with `[dev <user>]`.
- In the UI, runs from the editor use fast-start (retries off) so you see errors at once. Runs from Jobs retry on specific errors.

<div class="callout warn" markdown="1">
Our advice, not a docs sentence: keep dev and prod in different schemas, so the two targets never write the same table names.
</div>

Note: The pipeline resource key table does not list development or continuous as documented keys; the lab sets development through the target mode, as deployment-modes describes. Say this out loud, it prevents copying old YAML.

<!-- slide light | eyebrow: 11 - Bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial -->
## The pipeline as a bundle resource

```yaml
resources:
  pipelines:
    orders_pipeline:
      name: pipelines05_orders
      catalog: ${var.catalog}
      schema: ${var.schema}
      serverless: true
      libraries:
        - file: {path: ../src/pipeline/orders.py}
        - file: {path: ../src/pipeline/customers.sql}
      configuration:
        landing_path: /Volumes/${var.catalog}/${var.schema}/landing
```

Python and SQL files can live in the same pipeline.

Note: Keys from the resources page: name, catalog, schema (target is legacy; exactly one of schema or target), serverless, libraries, configuration. Docs: serverless pipelines require the ADVANCED edition, so the lab leaves edition unset.

<!-- slide dark | eyebrow: 12 - Watch it happen | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial -->
## From YAML to tables

<div class="flow" markdown="1">
<span class="step">validate</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step">generate files</span><span class="arrow">→</span><span class="step gold">run pipeline</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle validate --profile <your-profile>

*Validation OK!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy --profile <your-profile>

*job and pipeline created, names prefixed with [dev <you>]*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run generate_landing --profile <your-profile>

*Wrote synthetic files under /Volumes/...*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run orders_pipeline --profile <your-profile>

*update completed: 2 orders dropped by expectations*
</div>
{: .fragment }

`bundle run` takes the resource key. Check the pipeline flags (`--refresh-all`, `--full-refresh-all`) with `--help` on your CLI.

Note: Click through the fragments one at a time and say what each command does before showing the output. Outputs are the lab README's expected results, derived from the seeded generator; if they differ on a live run, trust the run.
<!-- slide light | eyebrow: 13 - Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Will it run on Free Edition?

- Free Edition is serverless only, and the limits table says "One active pipeline per pipeline type".
- A serverless pipeline fits those limits.
- **Not documented:** whether the CLI and bundles work on Free Edition. Test before you promise it. Fallback: paste the two source files in the pipeline editor.

Note: This is honest uncertainty: FACTS lists CLI and bundles on Free Edition as UNVERIFIED. The module is marked partial.

<!-- slide dark | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/developer/python-ref, https://docs.databricks.com/aws/en/ldp/updates -->
## Where Sara got burned

<div class="callout danger" markdown="1">
**Burn 1.** She called `count()` inside a dataset function to "check the size". Dataset functions must return a DataFrame.
</div>

<div class="callout warn" markdown="1">
**Burn 2.** She used `fail` on every rule. One bad row made the update fail. `drop` was enough.
</div>

<div class="callout warn" markdown="1">
**Burn 3.** She expected expectations on an AUTO CDC FROM SNAPSHOT flow. Not supported.
</div>

<div class="callout tip" markdown="1">
**Burn 4.** She pasted `import dlt` from an old post. It still works, but docs recommend `pyspark.pipelines`. A full refresh can drop records whose source files are gone: the updates page says files no longer in the source directory are dropped from the target table.
</div>

Note: Both parts of Burn 4 are on the updates and Python reference pages (full refresh outcome table; dlt may still be used, pipelines recommended).
<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/concepts -->
## Mini quiz

1. Which expectation action stops the update?
2. Which statement replaces APPLY CHANGES?
3. Streaming table or materialized view for a join plus aggregation?

Note: Answers on the next slide. Give people a minute.

<!-- slide light | eyebrow: 17 - Answers | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/concepts -->
## Quiz answers

1. **fail** (`expect_or_fail`, `FAIL UPDATE`). The update fails and a table update rolls back.
2. **AUTO CDC INTO** (Python `create_auto_cdc_flow`).
3. **Materialized view**, per the concepts page.

Note: If someone answered drop for question 1, explain drop removes rows but the update goes on.

<!-- slide dark | eyebrow: 18 - Badge | src: https://docs.databricks.com/aws/en/ldp/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Pipeline Seraph
- You can build a pipeline with streaming tables and materialized views.
- You can protect quality with expectations and apply a change feed with AUTO CDC.
- You can deploy the pipeline as a bundle resource to dev and prod.

Next: do the lab, read the theory page, then module 06.
</div>
