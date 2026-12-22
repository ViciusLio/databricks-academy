"""Generates a small synthetic `orders` table. No real data, fixed seed, so runs are repeatable."""
import argparse
import random
from datetime import date, timedelta

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--rows", type=int, default=1000)
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    rnd = random.Random(42)
    start = date(2026, 1, 1)
    products = ["notebook", "pen", "backpack", "lamp", "mug"]
    rows = [
        (i, f"customer_{rnd.randint(1, 200):03d}", rnd.choice(products),
         round(rnd.uniform(3, 120), 2), start + timedelta(days=rnd.randint(0, 364)))
        for i in range(1, a.rows + 1)
    ]
    df = spark.createDataFrame(rows, "order_id int, customer string, product string, amount double, order_date date")

    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{a.catalog}`.`{a.schema}`")
    target = f"`{a.catalog}`.`{a.schema}`.orders"
    df.write.mode("overwrite").saveAsTable(target)
    print(f"Wrote {df.count()} synthetic rows to {target}")


if __name__ == "__main__":
    main()
