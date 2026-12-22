# Theory recap: Audit & observability

System tables answer "who, what, how much, where from". Expectations and monitoring protect the data. Notifications and alerts tell you early.
Every claim links to the official page. Checked 2026-12-22. Draft: not yet reviewed by a second person.

## Key concepts

- **System tables** are read-only tables in the `system` catalog; they are free to use and you pay for the compute that queries them. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Access.** Account admins can read by default. Others need `USE CATALOG`, `USE SCHEMA` and `SELECT` granted by an admin. Views named `<schema>_by_principal` are open to every account user by default and need Databricks Runtime 19 or above on compute that meets the ABAC requirements. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Enabling a schema.** The CLI has `databricks system-schemas enable <metastore-id> <schema-name>` (the CLI page's example writes `system.audit`, but the audit table is in the `access` schema: run `list` and copy the exact name), plus `disable` and `list`; the caller must be an account admin or a metastore admin. [system-schemas CLI](https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands)
- **Retention.** 395 days by default for most tables; some are indefinite (for example `system.billing.usage`, `system.compute.clusters`). The retention setting accepts 30 to 3650 days. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Audit log.** `system.access.audit` (Public Preview). Key columns: `event_time`, `event_date`, `user_identity`, `service_name`, `action_name`, `request_params`, `response`, `identity_metadata`. Account-level events have `workspace_id = 0`. Filter on `event_date`. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- **Billing.** `system.billing.usage` has `sku_name`, `usage_quantity`, `usage_unit`, `usage_metadata` (with `job_id`, `job_run_id`, `dlt_pipeline_id`, `warehouse_id` and more), `billing_origin_product`, `record_type` (ORIGINAL, RETRACTION, RESTATEMENT). ORIGINAL records are typically available within 12 hours. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- **Prices.** `system.billing.list_prices` logs SKU prices with `price_start_time`, `price_end_time`, `sku_name`, `currency_code` and a `pricing` struct. [Pricing](https://docs.databricks.com/aws/en/admin/system-tables/pricing)
- **Lineage.** `system.access.table_lineage` and `column_lineage`: a subset of read/write events, rolling 395 days; `statement_id` links to query history. [Lineage](https://docs.databricks.com/aws/en/admin/system-tables/lineage)
- **Jobs and pipelines.** `system.lakeflow` (formerly `workflow`): `jobs`, `job_tasks`, `pipelines` are SCD2; `job_run_timeline`, `job_task_run_timeline`, `pipeline_update_timeline` are immutable timelines. [Jobs tables](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- **Expectations.** warn (default, row kept), drop (`ON VIOLATION DROP ROW`), fail (`ON VIOLATION FAIL UPDATE`). Work on streaming tables, materialized views and temporary views. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- **Event log.** Query with `event_log(<pipeline-id>)`; data quality counts live in `details:flow_progress:data_quality:expectations` of `flow_progress` events. [Event log](https://docs.databricks.com/aws/en/ldp/monitor-event-logs)
- **Data quality monitoring.** Anomaly detection (freshness, completeness) and data profiling (statistics and drift; formerly Lakehouse Monitoring); serverless, billed under `DATA_QUALITY_MONITORING`. [Data quality monitoring](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/)
- **Job notifications.** Events: start, success, failure, duration warning, streaming backlog. Destinations: email or system destinations (Slack, PagerDuty, Microsoft Teams, webhooks). [Notifications](https://docs.databricks.com/aws/en/jobs/notifications)
- **SQL alerts.** Run a query on a schedule and notify when a condition is met; states OK, TRIGGERED, ERROR. [SQL alerts](https://docs.databricks.com/aws/en/sql/user/alerts/)

## Best practices

- Start every audit query with a date filter on `event_date` and a small `LIMIT`; read a few rows before writing filters. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- Aggregate billing with a plain `SUM(usage_quantity)` so retractions net out. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- Take the latest `change_time` per key on SCD2 tables, then filter `delete_time IS NULL`. [Jobs tables](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- Use `billing_origin_product` to tell apart products that share a SKU. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- Use fail only for rules that must stop the flow; the page notes that in a continuous pipeline the failing flow and its dependents stop. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- Use task-level notifications if you want mails for retries. [Notifications](https://docs.databricks.com/aws/en/jobs/notifications)
- Grant system table access to groups, not one by one (our advice, not a documented rule).

## Common pitfalls

- **Wrong place for serverless.** The compute tables hold classic all-purpose, jobs and Lakeflow pipelines compute, not serverless compute or SQL warehouses. [Compute tables](https://docs.databricks.com/aws/en/admin/system-tables/compute)
- **Looking too early.** Billing rows typically take up to 12 hours. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- **Trusting lineage as complete.** It is a subset of events. [Lineage](https://docs.databricks.com/aws/en/admin/system-tables/lineage)
- **Region limit.** Most audit logs are only available in the workspace's region. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- **Expectation limits.** No custom Python functions or subqueries to other tables; no metrics for fail; not supported with `AUTO CDC FROM SNAPSHOT`. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- **Hidden SQL text.** `statement_text` in query history is redacted by default; some `request_params` keys are hidden unless you are an account admin or in `databricks_pii_access`. [Query history](https://docs.databricks.com/aws/en/admin/system-tables/query-history) , [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- **Free Edition.** The Free Edition pages do not mention system tables (UNVERIFIED); there is no account console. [Limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- **Preview labels.** Audit logs are Public Preview, cost tables Beta: behaviour may change. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)

## Quiz (5 questions, answers at the bottom)

1. Which three privileges does a non-admin need to query a system table?
2. A job ran serverless yesterday. Which table family will not list its compute?
3. Which `record_type` values can appear in billing usage, and what does a plain SUM do with them?
4. Which expectation action keeps invalid rows and only records a metric?
5. Name the two current data quality monitoring features.

**Answers.**
1. `USE CATALOG` on `system`, `USE SCHEMA` and `SELECT`, granted by an admin. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
2. The `system.compute` tables (classic all-purpose, jobs and pipelines compute; no serverless). [Compute tables](https://docs.databricks.com/aws/en/admin/system-tables/compute)
3. ORIGINAL, RETRACTION, RESTATEMENT. A retraction is the negative of the original, so a SUM nets it out. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
4. warn, the default: `EXPECT` without `ON VIOLATION`. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
5. Anomaly detection and data profiling. [Data quality monitoring](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/)

## Official sources

- https://docs.databricks.com/aws/en/admin/system-tables/
- https://docs.databricks.com/aws/en/admin/system-tables/audit-logs
- https://docs.databricks.com/aws/en/admin/system-tables/billing
- https://docs.databricks.com/aws/en/admin/system-tables/pricing
- https://docs.databricks.com/aws/en/admin/system-tables/lineage
- https://docs.databricks.com/aws/en/admin/system-tables/jobs
- https://docs.databricks.com/aws/en/admin/system-tables/compute
- https://docs.databricks.com/aws/en/admin/system-tables/query-history
- https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands
- https://docs.databricks.com/aws/en/ldp/expectations
- https://docs.databricks.com/aws/en/ldp/observability
- https://docs.databricks.com/aws/en/ldp/monitor-event-logs
- https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/
- https://docs.databricks.com/aws/en/jobs/monitor
- https://docs.databricks.com/aws/en/jobs/notifications
- https://docs.databricks.com/aws/en/sql/user/alerts/
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
