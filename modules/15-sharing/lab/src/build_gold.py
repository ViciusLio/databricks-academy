"""Builds one synthetic DataDevilAngel gold table (`gold_sales.store_order`) WITH a table comment and a comment on every column.
No real data, fixed seed. Run on a personal Free Edition workspace on 2026-12-29 (docs/LAB_TEST_LOG.md, row 25): 500 rows."""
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
    fq = f"`{a.catalog}`.`{a.schema}`"  # the schema is a bundle resource (gold_sales), not created here
    spark.sql(f"""
        CREATE OR REPLACE TABLE {fq}.store_order (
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
        .write.mode("append").saveAsTable(f"{a.catalog}.{a.schema}.store_order")
    n = spark.table(f"{a.catalog}.{a.schema}.store_order").count()
    print(f"Built store_order ({n} rows) in {a.catalog}.{a.schema}")


if __name__ == "__main__":
    main()
