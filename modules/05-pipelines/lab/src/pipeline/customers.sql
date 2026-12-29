-- Pipeline source (SQL). Names are written with IDENTIFIER(...) and the pipeline parameters (:silver_schema, ...), so the
-- same code writes to dev_silver in dev and silver in prod. Names without a catalog resolve to the pipeline's default catalog.
-- Docs: https://docs.databricks.com/aws/en/ldp/parameters and https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-names-identifier-clause

-- AUTO CDC: keep the current state of each customer (SCD type 1). Deletes come from the feed.
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.web_customer')
COMMENT 'Current web shop customers, one row per customer (deleted customers removed)';

CREATE FLOW web_customer_cdc_flow AS AUTO CDC INTO
  IDENTIFIER(:silver_schema || '.web_customer')
FROM
  stream(IDENTIFIER(:bronze_schema || '.web_customer_events'))
KEYS
  (customer_id)
APPLY AS DELETE WHEN
  operation = "DELETE"
SEQUENCE BY
  seq
COLUMNS * EXCEPT
  (operation, seq, _rescued_data)
STORED AS
  SCD TYPE 1;

-- Materialized view: a batch result the pipeline keeps up to date. Gold, sales domain.
CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_sales_schema || '.web_revenue_by_city')
COMMENT 'Orders and revenue per customer city, from valid web shop orders'
AS SELECT c.city, COUNT(*) AS orders, ROUND(SUM(o.amount), 2) AS revenue
FROM IDENTIFIER(:silver_schema || '.web_order') o JOIN IDENTIFIER(:silver_schema || '.web_customer') c USING (customer_id)
GROUP BY c.city;
