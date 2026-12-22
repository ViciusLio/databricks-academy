"""Task 1: writes a small synthetic `orders` table (fixed seed, no real data).
Overwrite mode on purpose: a repaired or retried run must not duplicate rows (idempotent)."""
import argparse
import random
from datetime import date, timedelta

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--rows", type=int, default=500)
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    rnd = random.Random(7)
    regions = ["north", "south", "east", "west"]
    start = date(2026, 1, 1)
    rows = [
        (i, rnd.choice(regions), round(rnd.uniform(3, 120), 2), start + timedelta(days=rnd.randint(0, 364)))
        for i in range(1, a.rows + 1)
    ]
    df = spark.createDataFrame(rows, "order_id int, region string, amount double, order_date date")

    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{a.catalog}`.`{a.schema}`")
    target = f"`{a.catalog}`.`{a.schema}`.orders"
    df.write.mode("overwrite").saveAsTable(target)
    print(f"Wrote {a.rows} synthetic rows to {target}")


if __name__ == "__main__":
    main()
