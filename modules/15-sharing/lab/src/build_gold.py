"""Builds one synthetic DataDevilAngel gold table WITH a table comment and a comment on every column.
No real data, fixed seed. Not executed by the author against a workspace (see sources.yml): run it once and read the log."""
import argparse
import random
from datetime import date, timedelta

from pyspark.sql import SparkSession

CITIES = ["Napoli", "Torino", "Bologna", "Palermo"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    a = p.parse_args()
    spark = SparkSession.builder.getOrCreate()
    fq = f"`{a.catalog}`.`{a.schema}`"
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {fq}")
    spark.sql(f"""
        CREATE OR REPLACE TABLE {fq}.gold_orders (
          order_id BIGINT COMMENT 'Unique order number. One row per order.',
          city STRING COMMENT 'City of the store that sold the order.',
          order_date DATE COMMENT 'Calendar day the order was placed.',
          order_total_eur DOUBLE COMMENT 'Order total in euro, tax included, after discounts.'
        ) COMMENT 'Gold: one row per delivered order of DataDevilAngel (synthetic). Cancelled orders are excluded.'
    """)
    rnd = random.Random(7)
    start = date(2026, 1, 1)
    rows = [
        (i, rnd.choice(CITIES), start + timedelta(days=rnd.randint(0, 89)), round(rnd.uniform(8, 60), 2))
        for i in range(1, 501)
    ]
    spark.createDataFrame(rows, "order_id bigint, city string, order_date date, order_total_eur double") \
        .write.mode("append").saveAsTable(f"{a.catalog}.{a.schema}.gold_orders")
    n = spark.table(f"{a.catalog}.{a.schema}.gold_orders").count()
    print(f"Built gold_orders ({n} rows) in {a.catalog}.{a.schema}")


if __name__ == "__main__":
    main()
