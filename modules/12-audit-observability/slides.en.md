<!-- slide title | eyebrow: 12 - Operate -->
# Audit & observability: <span class="accent">who clipped the halo of the margin table?</span>

System tables for audit, cost and lineage. Expectations for bad rows. Alerts before the 3 a.m. alert.

Note: About 55 minutes. Cast: Sara, junior data engineer at DataDevilAngel (fictional), and Gigi, the legacy script. Everything is synthetic. Facts were read in the live docs on 2026-12-22. Several system tables carry Preview or Beta labels: say so when you teach them.

<!-- slide dark | eyebrow: The Return - Canto 4 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_V -->
<p class="canto-verse">Stavvi Minòs orribilmente, e ringhia:<br>essamina le colpe ne l’intrata;<br>giudica e manda secondo ch’avvinghia.</p>

<small>Dante, Inferno V, 4-6</small>

**Remake:** Qui non si ringhia più: ciascuna entrata<br>dice chi cambia, e quanto costa il job;<br>la colonna ha l’origine segnata.

<small>*Gloss (ours): Nobody growls here any more: at each entrance it says who changes things and what a job costs, and every column has its origin marked.*</small>

Rubedo, the reddening: audit and observability.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/admin/system-tables/ -->
## Sara's mission

<p class="mission">Monday, 9:05. The margin table shows numbers nobody recognises, and finance asks why the cloud bill grew. Sara has to answer three questions before the choir finishes the morning hymn: who changed it, what did it cost, where does it come from?</p>

<div class="joke" markdown="1">
Gigi, asked for comment, said nothing. As usual.
</div>

Note: Three questions, three tools. Keep this list on the board: who (audit), how much (billing), where from (lineage).

<!-- slide light | eyebrow: 02 - The map | src: https://docs.databricks.com/aws/en/admin/system-tables/ -->
## Four questions, four places to look

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕵️ Who did it?
`system.access.audit`
</div>
<div class="card" markdown="1">
#### 💶 What did it cost?
`system.billing.usage` + `list_prices`
</div>
<div class="card" markdown="1">
#### 🧬 Where from?
`system.access.table_lineage` and `column_lineage`
</div>
<div class="card" markdown="1">
#### ⏱️ Did it run?
`system.lakeflow.*`
</div>
</div>

System tables are "free to use": you pay for the compute that queries them.

Note: Overview page lists all schemas with status labels. Audit logs are Public Preview; billing cost views are Beta. The tables are queryable from a Unity Catalog workspace.

<!-- slide light | eyebrow: 03 - Access | src: https://docs.databricks.com/aws/en/admin/system-tables/, https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands -->
## Switching them on, and who may read

<div class="flow" markdown="1">
<span class="step">Unity Catalog workspace</span><span class="arrow">→</span><span class="step gold">enable schema</span><span class="arrow">→</span><span class="step">grant</span><span class="arrow">→</span><span class="step">query</span>
</div>

<div class="terminal" markdown="1">
$ databricks system-schemas list &lt;metastore-id&gt; --profile &lt;your-profile&gt;

$ databricks system-schemas enable &lt;metastore-id&gt; &lt;schema-name&gt; --profile &lt;your-profile&gt;
</div>

- Account admins can read by default. Others need `USE CATALOG` on `system`, `USE SCHEMA` and `SELECT`.
- The CLI page says the caller must be an account admin or a metastore admin.

Note: The CLI example on the reference page uses the fully qualified schema name, as shown. Which schemas are on by default is not stated on the overview page; the CLI reference example writes system.audit, but the audit table is system.access.audit, so run list first and copy the exact schema name (not tested). Do not promise this on Free Edition: the Free Edition pages do not mention system tables (UNVERIFIED).

<!-- slide light | eyebrow: 04 - Who | src: https://docs.databricks.com/aws/en/admin/system-tables/audit-logs -->
## "Who changed this table?"

```sql
SELECT event_time, user_identity, service_name, action_name
FROM system.access.audit
WHERE event_date >= current_date() - INTERVAL 7 DAYS
  AND to_json(request_params) LIKE '%orders_checked%'
ORDER BY event_time DESC;
```

<div class="callout tip" markdown="1">
Filter on `event_date`, not `event_time`: the docs say it is faster. Account-level events show `workspace_id = 0`.
</div>

Note: Columns include event_time, event_date, user_identity, service_name, action_name, request_params, response. Read a few rows first to learn the action names in your workspace; we do not teach them from memory. The table is Public Preview, and some SQL-definition keys in request_params are hidden unless you are an account admin or in databricks_pii_access.

<!-- slide light | eyebrow: 05 - Cost | src: https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/system-tables/pricing -->
## "What did this job cost?"

<div class="flow" markdown="1">
<span class="step">billing.usage</span><span class="arrow">+</span><span class="step">list_prices</span><span class="arrow">=</span><span class="step gold">DBUs × price</span>
</div>

```sql
SELECT u.usage_metadata.job_id, SUM(u.usage_quantity) AS dbus
FROM system.billing.usage u
WHERE u.billing_origin_product = 'JOBS'
GROUP BY ALL;
```

- Join to `list_prices` on `sku_name` and the validity window to get money.
- Corrections arrive as `RETRACTION` (negative) and `RESTATEMENT` rows: a plain SUM nets them out.

Note: usage typically shows up within 12 hours. usage_metadata.job_id is filled for job compute and serverless jobs. The docs' own examples use different price fields (pricing.default vs pricing.effective_list.default): look at the pricing page and pick one on purpose.

<!-- slide light | eyebrow: 06 - Lineage | src: https://docs.databricks.com/aws/en/admin/system-tables/lineage -->
## "Where does this column come from?"

<div class="flow" markdown="1">
<span class="step">source table.column</span><span class="arrow">→</span><span class="step">job / pipeline / notebook</span><span class="arrow">→</span><span class="step gold">target table.column</span>
</div>

```sql
SELECT DISTINCT source_table_full_name, source_column_name, target_column_name
FROM system.access.column_lineage
WHERE target_table_full_name = '<catalog>.<schema>.orders_checked';
```

<div class="callout warn" markdown="1">
Lineage is "a subset of all read/write events". Absence in the table is not proof that nothing happened.
</div>

Note: Lineage rows have entity_type (job, pipeline, notebook, dashboard and others) and a statement_id that joins to system.query.history for SQL warehouse and serverless runs. Rolling 395 days; Catalog Explorer and the lineage API keep lineage captured after 1 September 2024 indefinitely.

<!-- slide light | eyebrow: 07 - Did it run | src: https://docs.databricks.com/aws/en/admin/system-tables/jobs -->
## "Did the job run, and how did it end?"

```sql
SELECT job_id, run_id, result_state, termination_code
FROM system.lakeflow.job_run_timeline
WHERE result_state IS NOT NULL AND result_state <> 'SUCCEEDED';
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📜 SCD2 tables
`jobs`, `job_tasks`, `pipelines`: take the latest `change_time` per key, then drop deleted rows.
</div>
<div class="card" markdown="1">
#### 🧱 Timeline tables
`job_run_timeline` and friends are immutable hourly slices: `result_state` is set on the last slice of a run.
</div>
</div>

Note: The schema used to be called workflow; it is lakeflow now. Timeline rows typically arrive within one hour.

<!-- slide light | eyebrow: 08 - Limits | src: https://docs.databricks.com/aws/en/admin/system-tables/compute, https://docs.databricks.com/aws/en/admin/system-tables/ , https://docs.databricks.com/aws/en/admin/system-tables/query-history -->
## What system tables do not tell you

<div class="callout warn" markdown="1">
The compute tables cover classic all-purpose, jobs and Lakeflow pipelines compute. The page says they "do not contain records for serverless compute or SQL warehouses".
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🗓️ Retention
Default 395 days for most tables; some are indefinite (billing usage). Admins can change it.
</div>
<div class="card" markdown="1">
#### 🌍 Region
Most audit logs are only available in the workspace's region.
</div>
<div class="card" markdown="1">
#### 🏷️ Labels
Audit logs: Public Preview. Cost tables: Beta.
</div>
</div>

For serverless, look at billing usage and `system.query.history` instead of the compute tables.

Note: Query history covers SQL warehouses, serverless compute for notebooks and jobs, and pipelines; statement_text is redacted by default. Retention range 30 to 3650 days via the st_retention setting, per the overview. Retention beyond the free 395 days incurs storage charges, per the overview.

<!-- slide light | eyebrow: 09 - Data quality | src: https://docs.databricks.com/aws/en/ldp/expectations -->
## Bad rows: warn, drop or fail

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🟡 warn
Row is kept, metric is logged. SQL: `EXPECT`. Python: `dp.expect`.
</div>
<div class="card" markdown="1">
#### 🟠 drop
Row is removed. `ON VIOLATION DROP ROW`. Python: `dp.expect_or_drop`.
</div>
<div class="card" markdown="1">
#### 🔴 fail
Update stops. `ON VIOLATION FAIL UPDATE`. Python: `dp.expect_or_fail`.
</div>
</div>

```sql
CREATE OR REFRESH MATERIALIZED VIEW orders_checked (
  CONSTRAINT has_store EXPECT (store_id IS NOT NULL),
  CONSTRAINT amount_positive EXPECT (amount > 0) ON VIOLATION DROP ROW
) AS SELECT ...;
```

<div class="joke" markdown="1">
Like a heavenly doorkeeper, but he only checks the rows.
</div>

Note: Expectations work on streaming tables, materialized views and temporary views. Constraints must be valid SQL: no custom Python functions or subqueries to other tables. Names are unique per dataset. Metrics are shown for warn and drop only.

<!-- slide light | eyebrow: 10 - Metrics | src: https://docs.databricks.com/aws/en/ldp/monitor-event-logs, https://docs.databricks.com/aws/en/ldp/observability -->
## Where the numbers land

<div class="flow" markdown="1">
<span class="step">expectation</span><span class="arrow">→</span><span class="step">event log</span><span class="arrow">→</span><span class="step gold">UI or SQL</span>
</div>

```sql
SELECT explode(from_json(details:flow_progress:data_quality:expectations,
  'array<struct<name: string, dataset: string, passed_records: int, failed_records: int>>'))
FROM event_log('<pipeline-id>')
WHERE event_type = 'flow_progress';
```

- UI: pipeline, Tables tab, "View data quality".
- The docs also describe a `pipeline_events` system table that covers all pipelines in a region.

Note: By default only the pipeline's run-as user can query the hidden event log table; you can publish it from the pipeline's advanced settings. Standalone SQL pipeline objects do not show metrics in the UI: query the event log. Expectations are not supported on AUTO CDC FROM SNAPSHOT.

<!-- slide light | eyebrow: 11 - Monitoring | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/ -->
## Data quality monitoring: current names

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📈 Anomaly detection
Checks freshness and completeness of the tables in a schema.
</div>
<div class="card" markdown="1">
#### 🔬 Data profiling
Summary statistics and drift over time. "Formerly known as Lakehouse Monitoring."
</div>
</div>

Runs on serverless compute, billed under the `DATA_QUALITY_MONITORING` product.

<div class="callout tip" markdown="1">
Expectations guard rows while they flow. Monitoring watches tables after they land. You usually want both.
</div>

Note: The overview page shows no Beta or Preview label, but the subpages were not read: check them for setup and output location before a live demo. The product name appears in billing_origin_product.

<!-- slide light | eyebrow: 12 - Alerts | src: https://docs.databricks.com/aws/en/jobs/notifications, https://docs.databricks.com/aws/en/jobs/monitor, https://docs.databricks.com/aws/en/sql/user/alerts/ -->
## Tell Sara before finance does

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔔 Job notifications
Start, success, failure, duration warning. To email or system destinations (Slack, PagerDuty, Teams, webhooks).
</div>
<div class="card" markdown="1">
#### 🧪 SQL alerts
Run a query on a schedule, notify when a condition is met. States: OK, TRIGGERED, ERROR.
</div>
</div>

- Job-level notifications are not sent for task retries: use task notifications.
- A SQL alert can also run as a task in a job.

Note: Run history in the jobs UI is kept for 60 days. A system destination is created by an admin. Max three system destinations per event type per job or task. SQL alerts own their query: existing saved queries cannot be reused.

<!-- slide dark | eyebrow: 13 - Watch it happen | src: https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks, https://docs.databricks.com/aws/en/ldp/expectations -->
## Live: the lab in four commands

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run refresh_checked_orders -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="terminal" markdown="1">
SELECT count(*) FROM &lt;catalog&gt;.audit12_dev.orders_checked;   → 172 (illustrative)
</div>
{: .fragment }

200 synthetic rows, 28 dropped for `amount <= 0`. Rows with a NULL store are kept (unless their amount is also bad) and counted as failing.
{: .fragment }

Note: Output is computed from the generator rule, not captured from a run. Then show the data quality panel and run the system table queries from the lab sql folder.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/admin/system-tables/, https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/system-tables/compute -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔒 No access
Querying `system` as a normal user: needs grants from an admin.
</div>
<div class="card" markdown="1">
#### ⏳ Too early
Billing rows typically need up to 12 hours. Yesterday's job was not there yet.
</div>
<div class="card" markdown="1">
#### 🖥️ Wrong table
Looked for a serverless job in the compute tables. They do not hold serverless.
</div>
<div class="card" markdown="1">
#### ➕ Double count
Summed rows without thinking about retractions and restatements.
</div>
</div>

<div class="joke" markdown="1">
Moral: the sacred scrolls never lie, but the choir sings them a little late.
</div>

Note: Each card maps to a documented behaviour. Lineage is a subset of events, so "no lineage row" is not proof either.

<!-- slide dark | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/admin/system-tables/audit-logs -->
## Mini quiz

1. Which expectation action stops the update?
2. Why filter audit queries on `event_date`?
3. Do the `system.compute` tables contain serverless compute?

Note: Answers on the next slide.

<!-- slide light | eyebrow: 16 - Answers | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/admin/system-tables/audit-logs, https://docs.databricks.com/aws/en/admin/system-tables/compute -->
## Answers

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`fail`: `ON VIOLATION FAIL UPDATE`.
</div>
<div class="card" markdown="1">
#### 2
The docs say it improves query performance.
</div>
<div class="card" markdown="1">
#### 3
No. The page says they do not contain serverless compute or SQL warehouses.
</div>
</div>

Five more questions are on the theory page.

Note: Full quiz with answers in theory.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/admin/system-tables/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Audit Detective
- You can query system tables for audit, cost, lineage and job runs.
- You can add warn, drop and fail expectations and read their metrics.
- You can set notifications and pick between job alerts and SQL alerts.
- Next: lab README, theory page, then module 13 (security and cost). Gigi is still not talking.
</div>

Note: Same outcomes as module.yml.
