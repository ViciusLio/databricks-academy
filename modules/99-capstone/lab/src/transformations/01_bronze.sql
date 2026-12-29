-- BRONZE: raw, append-only, as close to the source as possible. Schema `bronze`, one table per source entity.
-- Capstone tables carry the source prefix `dda_` (DataDevilAngel), so they never clash with the tables of modules 05 and 06 in the big bundle.
-- Everything is read as STRING on purpose: a surprise in the source must not drop data here.
-- Metadata columns (source file, ingestion time) give provenance and make audits and replays possible.
-- Parameters (:orders_path, :bronze_schema, ...) come from the pipeline settings in resources/pipeline.yml.
-- Names are written IDENTIFIER(:bronze_schema || '.dda_orders'): the parameter carries the environment prefix (dev_bronze or bronze).
-- Docs: https://docs.databricks.com/aws/en/ldp/parameters and https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-names-identifier-clause

CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:bronze_schema || '.dda_orders')
COMMENT 'Raw order change events from the DataDevilAngel app, one row per event, nothing cleaned (synthetic data)'
AS SELECT
  *,
  _metadata.file_name AS _source_file,
  current_timestamp() AS _ingested_at
FROM STREAM read_files(
  :orders_path,
  format => 'json',
  schema => 'order_id STRING, customer_id STRING, product STRING, quantity STRING, unit_price STRING, status STRING, order_date STRING, op STRING, seq STRING'
);

CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:bronze_schema || '.dda_customers')
COMMENT 'Raw customer change events from the DataDevilAngel app, one row per event, nothing cleaned (synthetic data)'
AS SELECT
  *,
  _metadata.file_name AS _source_file,
  current_timestamp() AS _ingested_at
FROM STREAM read_files(
  :customers_path,
  format => 'json',
  schema => 'customer_id STRING, name STRING, city STRING, op STRING, seq STRING'
);
