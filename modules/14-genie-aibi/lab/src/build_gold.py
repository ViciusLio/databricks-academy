"""Builds synthetic DataDevilAngel gold tables with comments, plus a metric view. No real data, fixed seed.
Not executed by the author against a workspace (see sources.yml): run it once and read the log."""
import argparse
import random
from datetime import date, timedelta

from pyspark.sql import SparkSession

STORES = [("S01", "Napoli"), ("S02", "Torino"), ("S03", "Bologna"), ("S04", "Palermo")]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    a = p.parse_args()
    spark = SparkSession.builder.getOrCreate()
    fq = f"`{a.catalog}`.`{a.schema}`"
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {fq}")

    # 1) Gold table with a table comment and a comment on every column: this is what Genie reads.
    spark.sql(f"""
        CREATE OR REPLACE TABLE {fq}.gold_orders (
          order_id BIGINT COMMENT 'Unique order number. One row per order.',
          store_id STRING COMMENT 'Store code, joins to gold_stores.store_id.',
          order_date DATE COMMENT 'Calendar day the order was placed.',
          order_total_eur DOUBLE COMMENT 'Order total in euro, tax included, after discounts.',
          items INT COMMENT 'Number of items in the order.'
        ) COMMENT 'Gold: one row per delivered order of DataDevilAngel (synthetic). Cancelled orders are excluded.'
    """)
    spark.sql(f"""
        CREATE OR REPLACE TABLE {fq}.gold_stores (
          store_id STRING COMMENT 'Store code, primary key.',
          city STRING COMMENT 'City where the store is located.'
        ) COMMENT 'Gold: one row per DataDevilAngel store (synthetic).'
    """)

    rnd = random.Random(42)
    start = date(2026, 1, 1)
    orders = [
        (i, rnd.choice(STORES)[0], start + timedelta(days=rnd.randint(0, 89)), round(rnd.uniform(8, 60), 2), rnd.randint(1, 5))
        for i in range(1, 2001)
    ]
    spark.createDataFrame(orders, "order_id bigint, store_id string, order_date date, order_total_eur double, items int") \
        .write.mode("append").saveAsTable(f"{a.catalog}.{a.schema}.gold_orders")
    spark.createDataFrame(STORES, "store_id string, city string") \
        .write.mode("append").saveAsTable(f"{a.catalog}.{a.schema}.gold_stores")

    # 2) Metric view: measures defined once. Docs: CREATE VIEW ... WITH METRICS LANGUAGE YAML AS $$ ... $$ (create needs a
    #    recent Databricks Runtime or a SQL warehouse; check the docs page before running on other compute).
    spark.sql(f"""
        CREATE OR REPLACE VIEW {fq}.revenue_metrics
        WITH METRICS LANGUAGE YAML AS $$
        version: 1.1
        comment: DataDevilAngel revenue, one definition for everybody.
        source: {a.catalog}.{a.schema}.gold_orders
        joins:
          - name: stores
            source: {a.catalog}.{a.schema}.gold_stores
            'on': source.store_id = stores.store_id
        dimensions:
          - name: City
            expr: stores.city
            comment: City of the store.
          - name: Order Month
            expr: DATE_TRUNC('MONTH', order_date)
        measures:
          - name: Order Count
            expr: COUNT(1)
          - name: Total Revenue
            expr: SUM(order_total_eur)
            comment: Revenue in euro, tax included.
        $$
    """)
    print(f"Built gold_orders (2000 rows), gold_stores (4 rows) and view revenue_metrics in {a.catalog}.{a.schema}")


if __name__ == "__main__":
    main()
