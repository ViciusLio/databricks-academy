"""Builds a tiny summary table: revenue per product."""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    src = f"`{a.catalog}`.`{a.schema}`.orders_raw"
    out = f"`{a.catalog}`.`{a.schema}`.revenue_by_product"
    df = spark.table(src).groupBy("product").agg(F.round(F.sum("amount"), 2).alias("revenue"), F.count("*").alias("orders"))
    df.write.mode("overwrite").saveAsTable(out)
    print(f"Wrote {df.count()} rows to {out}")


if __name__ == "__main__":
    main()
