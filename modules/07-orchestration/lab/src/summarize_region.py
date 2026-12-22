"""For each iteration: summarize one region into its own table (overwrite = safe to rerun).
Pass --fail-region <name> to simulate a failure for that region (used in lab step on repair)."""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--region", required=True)
    p.add_argument("--fail-region", default="")
    a = p.parse_args()

    if a.fail_region and a.region == a.fail_region:
        raise RuntimeError(f"Simulated failure for region {a.region}")

    spark = SparkSession.builder.getOrCreate()
    src = f"`{a.catalog}`.`{a.schema}`.orders"
    out = f"`{a.catalog}`.`{a.schema}`.summary_{a.region}"
    df = (
        spark.table(src)
        .where(F.col("region") == a.region)
        .agg(F.count("*").alias("orders"), F.round(F.sum("amount"), 2).alias("revenue"))
        .withColumn("region", F.lit(a.region))
    )
    df.write.mode("overwrite").saveAsTable(out)
    print(f"Region {a.region}: wrote {out}")


if __name__ == "__main__":
    main()
