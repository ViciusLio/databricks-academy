"""Writes a synthetic orders CSV into a Unity Catalog volume, then loads it into a table. No real data, fixed seed."""
import argparse
import csv
import random
from datetime import date, timedelta

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--volume", required=True)
    p.add_argument("--rows", type=int, default=1000)
    a = p.parse_args()

    path = f"/Volumes/{a.catalog}/{a.schema}/{a.volume}/orders.csv"
    rnd = random.Random(42)
    start = date(2026, 1, 1)
    products = ["halo_polish", "wing_wax", "harp_strings", "pitchfork", "lantern"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "store", "product", "amount", "order_date"])
        for i in range(1, a.rows + 1):
            w.writerow([i, f"store_{rnd.randint(1, 20):02d}", rnd.choice(products),
                        round(rnd.uniform(3, 30), 2), start + timedelta(days=rnd.randint(0, 364))])

    spark = SparkSession.builder.getOrCreate()
    df = spark.read.option("header", True).option("inferSchema", True).csv(path)
    target = f"`{a.catalog}`.`{a.schema}`.orders_raw"
    df.write.mode("overwrite").saveAsTable(target)
    print(f"Wrote {a.rows} synthetic rows to {path} and {target}")


if __name__ == "__main__":
    main()
