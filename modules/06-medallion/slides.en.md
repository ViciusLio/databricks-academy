<!-- slide title | eyebrow: 06 - Build -->
# Medallion <span class="accent">in practice</span>

From raw files to a trusted dashboard, before the halo slips. Bronze, silver, gold, with deletes, late data and bad rows on the way.

Note: About 55 minutes. Prerequisites: Unity Catalog basics, Delta, and a first pipeline (module 05). Everything in the lab is synthetic. Pipeline product name in the docs: Spark Declarative Pipelines on Lakeflow (we say Lakeflow Spark Declarative Pipelines, SDP).

<!-- slide dark | eyebrow: Paradise - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_I -->
<p class="canto-verse">La gloria di colui che tutto move<br>per l’universo penetra, e risplende<br>in una parte più e meno altrove.</p>

<small>Dante, Paradiso I, 1-3</small>

**Remake:** Il bronzo tiene tutto, come piove;<br>l’argento lo controlla e lo misura;<br>l’oro risplende a chi lo legge altrove.

<small>*Gloss (ours): Bronze keeps everything as it arrives; silver checks and measures it; gold shines for whoever reads it elsewhere.*</small>

Citrinitas, the golden dawn: the medallion in practice.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Sara's mission

<p class="mission">Sara runs the revenue dashboard at DataDevilAngel. On Monday last Friday's revenue is 1,350. On Tuesday, same day, same report, it is lower. Someone cancelled an order, someone deleted a test order, and two rows have a negative quantity.</p>

<div class="flow" markdown="1">
<span class="step">raw files</span><span class="arrow">→</span><span class="step">?</span><span class="arrow">→</span><span class="step gold">dashboard</span>
</div>

<div class="joke" markdown="1">
Gigi, the legacy script, says it is all fine. Gigi always says that.
</div>

Note: Ask who has queried a raw landing table in a report. The medallion pattern is the answer, but it is a pattern, not magic: the docs call it a recommended best practice, not a requirement. The numbers are a made-up scenario.

<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Three layers, three jobs

The docs: layers that denote the **quality** of data. Bronze (raw), silver (validated), gold (enriched). Data improves step by step ("multi-hop").

<div class="flow" markdown="1">
<span class="step">🥉 Bronze: raw</span><span class="arrow">→</span><span class="step">🥈 Silver: validated</span><span class="arrow">→</span><span class="step gold">🥇 Gold: enriched</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🥉 Bronze
Raw ingestion. Users: data engineers, data operations, compliance and audit.
</div>
<div class="card" markdown="1">
#### 🥈 Silver
Cleaning and validation. Users: data engineers, analysts, data scientists.
</div>
<div class="card" markdown="1">
#### 🥇 Gold
Dimensional modeling and aggregation. Users: BI, ML, executives, operations.
</div>
</div>

<div class="callout tip" markdown="1">
Recommended best practice, not a requirement. Use it when it helps, skip the ceremony when it does not.
</div>

<div class="joke" markdown="1">
Think of a soul's journey: raw at the gate, cleaned in the middle, heavenly at the top. Nobody serves the raw souls.
</div>

Note: The "who is the user" row of the docs table is the most useful part: it lists the intended users of each layer. Turning that into grants is our suggestion, not a docs rule.

<!-- slide light | eyebrow: 03 - Bronze | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Bronze: keep everything, judge nothing

- Keeps the raw state of the source, appended incrementally, grows over time.
- Single source of truth: you can reprocess and audit from it.
- For workloads that build silver, **not** for analysts.
- Minimal validation. The docs recommend storing most fields as `string`, `VARIANT` or binary, so a schema surprise does not drop data.
- Add provenance columns, for example `_metadata.file_name`.

```sql
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:bronze_schema || '.orders') AS
SELECT *, _metadata.file_name AS _source_file,
       current_timestamp() AS _ingested_at
FROM STREAM read_files(:orders_path, format => 'json', schema => '... STRING');
```

Note: In the lab every bronze column is a STRING. That is deliberate: the bad rows survive bronze and are caught in silver, where we can count them and keep them in quarantine. UNVERIFIED: the docs show `:param` in table and WHERE positions, and `schema =>` in read_files, but not `:param` as the read_files path inside STREAM; a first real run decides.

<!-- slide light | eyebrow: 04 - Silver | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/expectations -->
## Silver: validated, typed, current

- Built **from bronze**. The docs do not recommend writing to silver straight from ingestion: schema changes and corrupt records would break it.
- Reads from bronze as streams when sources are append-only.
- Keeps at least one validated, non-aggregated version of every record.
- Typical work: schema enforcement, nulls, deduplication, late and out-of-order data, quality checks, type casting, joins.

```sql
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.order_event_checked') (
  CONSTRAINT quantity_positive
    EXPECT (op = 'DELETE' OR quantity > 0) ON VIOLATION DROP ROW
) AS SELECT ... try_cast(quantity AS INT) AS quantity ...
FROM STREAM(IDENTIFIER(:bronze_schema || '.orders'));
```

Note: Three expectation actions exist: warn (keep, the default), drop, fail. Metrics for warn and drop show in the pipeline UI. We drop AND keep the bad rows in a quarantine table, so nobody loses evidence.

<!-- slide light | eyebrow: 05 - Gold | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Gold: made for the people who read it

- Models a business domain with a **dimensional model**: relationships and measures.
- Aggregated and filtered for reporting, dashboards, ML.
- In the docs example, gold has fewer datasets than silver and bronze. Some customers run several gold layers (HR, finance, IT).
- Big history is typically read from silver, not copied into gold.
- Pre-aggregate what everyone asks for, for example with a materialized view.

<div class="callout tip" markdown="1">
Test: can an analyst find a table, read its name and answer a business question without asking you?
</div>

Note: The docs example is a weekly_bookings materialized view. In the lab: gold_shared.customer, gold_sales.order_fact, gold_sales.daily_revenue, gold_sales.revenue_by_city.

<!-- slide light | eyebrow: 06 - Design | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/unity-catalog, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Layout and naming

The docs example: one catalog `ops`, one **schema per layer**.

| Layer | Docs example | Lab (our choice) |
|---|---|---|
| Bronze | `ops.bronze` | `bronze.orders` (dev: `dev_bronze`) |
| Silver | `ops.silver` | `silver.order` |
| Gold | `ops.gold` | `gold_sales.order_fact`, `gold_shared.customer` |

- A pipeline has one default catalog and schema. Other schemas are reachable with fully qualified names; in the lab the schema names come from pipeline parameters (`IDENTIFIER(:silver_schema || '.order')`).
- Layer in the name or layer in the schema: pick one rule for the team and write it down. Ours: layer schemas plus a domain for gold (`gold_sales`).
- Our suggestion, not a docs rule: let grants follow the docs' intended users of each layer.

Note: Same shape as the docs example (one schema per layer), plus our own rules from docs/NAMING_STANDARD.md: `dev_` prefix in dev and none in prod, business names in silver, a domain in the gold schema. These are our choices, not Databricks rules. One pipeline writes to five schemas (Free Edition allows one active pipeline per type, if the CLI works there at all: unverified). UNVERIFIED: `IDENTIFIER(...)` as the name in `CREATE OR REFRESH STREAMING TABLE` and `STREAM(...)`; the docs show it in USE, CREATE TABLE and SELECT. A first real run decides. `order` is a SQL word, so it is written with backticks.

<!-- slide light | eyebrow: 07 - Cost | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## How often should data move?

| Ingestion | Cost | Latency |
|---|---|---|
| Continuous incremental | Higher | Lower |
| Triggered incremental (schedule, file arrival) | Lower | Higher |

- Streaming tables work in both styles. What changes is when the pipeline runs.
- Ask the business how fresh "fresh" has to be before you run a pipeline 24/7.

Note: The docs also list a third style, batch with manual incremental logic, with the highest latency and a lot of upstream work. Not our default.

<!-- slide light | eyebrow: 08 - Changes | src: https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture -->
## Sources do not just append

A change feed (CDC) says what happened: `INSERT`, `UPDATE`, `DELETE`, plus a **sequence number** to put events in order.

```json
{"order_id": 9, "status": "cancelled", "op": "UPDATE", "seq": 3}
{"order_id": 9, "status": "shipped",   "op": "UPDATE", "seq": 2}
```

- The second event arrives later but is older. The sequence tells us who wins.
- Hand-written `MERGE INTO` for this is, in the docs' words, complex and error-prone.
- No change feed? Use snapshots and `AUTO CDC FROM SNAPSHOT` instead (not in this lab).

Note: The sequence must be sortable, never NULL, and one key has one event per sequence value. This is the cause of the "last wins" rule everybody gets wrong in hand-made MERGE statements.

<!-- slide light | eyebrow: 09 - AUTO CDC | src: https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture -->
## AUTO CDC: SCD Type 1 and Type 2

```sql
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.`order`');

CREATE FLOW order_cdc AS AUTO CDC INTO IDENTIFIER(:silver_schema || '.`order`')
FROM STREAM(IDENTIFIER(:silver_schema || '.order_event_checked'))
KEYS (order_id)
APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY seq
COLUMNS * EXCEPT (op, seq)
STORED AS SCD TYPE 1;     -- current state only
```

- `SCD TYPE 2` keeps history: rows get `__START_AT` and `__END_AT`, the current one has `__END_AT` NULL.
- Name check: AUTO CDC replaces `APPLY CHANGES`, same syntax.
- Needs a serverless pipeline or the Pro or Advanced edition.

Note: Orders use Type 1 (we want the current status). Customers use Type 2 (we want to know where they lived). Type 1 also lets downstream materialized views refresh incrementally, per the CDC concepts page.

<!-- slide light | eyebrow: 10 - Quality | src: https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/expectation-patterns -->
## Check quality before the change step

- AUTO CDC evaluates expectations on the **resulting target row**, not on the incoming event.
- So the lab validates the stream first (`silver.order_event_checked`), then applies changes.
- Bad rows are not thrown away: a quarantine table keeps them with their source file.
- Our note, not a docs sentence: a check that evaluates to NULL is easy to lose. Our quarantine rule wraps the test in `coalesce(..., false)`.

<div class="callout warn" markdown="1">
A rule that silently drops rows and keeps no trace is the fastest way to lose the trust of the business.
</div>

Note: The docs quarantine pattern uses expectations on a private table. Ours is the simpler inverse filter. Both are fine, the point is that rejected rows stay inspectable.

<!-- slide light | eyebrow: 11 - Modelling | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view -->
## A small star in gold

```sql
CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_shared_schema || '.customer') AS
SELECT customer_id, name, city
FROM IDENTIFIER(:silver_schema || '.customer_history') WHERE __END_AT IS NULL;   -- current rows

CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_sales_schema || '.daily_revenue') AS
SELECT order_date, count(*) AS orders, sum(amount) AS revenue
FROM IDENTIFIER(:gold_sales_schema || '.order_fact') WHERE status <> 'cancelled'
GROUP BY order_date;
```

- One **dimension** (customer), one **fact** (orders), two aggregates for the dashboard.
- Business rules ("cancelled does not count") live in gold, once, with a name.

Note: A dimension from an SCD Type 2 table: take current rows with `__END_AT IS NULL`. Point-in-time joins are possible but the docs' __START_AT and __END_AT hold the sequence values, so you need a business-time sequence to join on. Not covered here.

<!-- slide dark | eyebrow: 12 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: day 1 and day 2

One bundle: a volume with raw files, a pipeline (bronze, silver, gold), a job that lands a batch and refreshes the pipeline.

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run medallion_run -t dev --profile <your-profile>

$ databricks bundle run medallion_run --params batch=2 -t dev --profile <your-profile>
</div>
{: .fragment }

- Day 1: 40 order events, 3 bad, 37 reach silver.
- Day 2: updates, one cancellation, a stale event, one delete, new orders.
- Question for the room: which row in gold changes, and why?

Note: Numbers come from simulating the generator rules, the lab was not executed against a workspace yet (see sources.yml). If you demo live, run day 1 before the session.

<!-- slide light | eyebrow: 13 - Live | src: https://docs.databricks.com/aws/en/ldp/cdc -->
## What to look for after day 2

| Check | Expected |
|---|---|
| `bronze.orders` | 62 rows: every event kept |
| `silver.order` | 45 rows: 37 + 9 new valid - 1 deleted |
| order 9 | `cancelled` (the older "shipped" lost) |
| `silver.order_rejected` | 5 rows (order 7 twice, 13, 21, 45) |
| customer C002 | two rows in silver history, one current in gold |

Bronze grows, silver stays the size of the truth, gold stays small.

Note: Let people predict each number before showing the query. The quarantine count surprises people: order 7 is bad on day 1 and again in its day 2 update.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
## Where Sara got burned

- **Ingestion straight into silver.** A schema change breaks it (docs advise against it).
- **Analysts reading bronze.** Bronze is for engineers and audit, not for reports.
- **Cleaning in bronze.** The docs ask for minimal validation there; the lost evidence for replays is our reading.
- **No sequence column** or NULL sequence values: AUTO CDC cannot order changes.
- **Quality checks after AUTO CDC:** they see the target row, not the event.
- **Gold copies of full history** when silver can serve it.
- **Layers without owners or permissions:** three folders are not an architecture.

Note: The first four and the history point are from the medallion page (bronze is minimal validation). The sequence and expectation points are from the AUTO CDC page. The last one is our opinion: label it as such.

<!-- slide light | eyebrow: 15 - Recap | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Recap

- Bronze: raw, append-only, provenance, no judgement.
- Silver: from bronze, typed, checked, de-duplicated, current. Keep rejected rows.
- Gold: dimensional models and aggregates for readers.
- AUTO CDC: `KEYS`, `SEQUENCE BY`, `APPLY AS DELETE`, SCD Type 1 or 2.
- Decide the layout and naming rule once, and give each layer an owner.

Next: module 07 puts this pipeline in a multi-task job.

Note: Theory page has the best practices list, the pitfalls with links and a 5-question quiz.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
## Mini quiz

1. Who is the main reader of bronze?
2. Where do you check data quality when you use AUTO CDC, and why?
3. SCD Type 1 or Type 2 if the business asks "where did this customer live in March"?
4. Is the medallion architecture mandatory?

<div class="callout tip" markdown="1">
Answers on the next slide. Try first.
</div>

Note: Give two minutes. Let pairs answer.

<!-- slide light | eyebrow: 17 - Quiz | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
## Quiz answers

1. Data engineers, data operations, compliance and audit. Bronze feeds silver, it is not for analysts.
2. Before the AUTO CDC step, on the incoming stream: AUTO CDC checks expectations on the resulting target row, not on the incoming change record.
3. Type 2: it keeps history with `__START_AT` and `__END_AT`.
4. No. The docs call it a recommended best practice, not a requirement.

Note: Point 3 needs a business-time sequence in real life, not just any counter.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Medallion Maker
- You can design bronze, silver and gold and say who reads each one.
- You can apply a change feed with AUTO CDC (SCD Type 1 and 2) and quarantine bad rows.
- You can model a small gold star and spot the common anti-patterns.
- Next: the lab, the theory page, then module 07 (jobs).
</div>
