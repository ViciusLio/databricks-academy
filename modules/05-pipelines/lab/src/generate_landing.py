"""Writes small SYNTHETIC JSON files into a Unity Catalog volume: orders and a customer change feed.
Fixed seed, a few deliberately bad order rows (so expectations have something to catch)."""
import argparse
import random

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--landing-schema", required=True, help="schema of the landing volume (created by the bundle)")
    p.add_argument("--volume", required=True, help="landing volume name (created by the bundle)")
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    # The schema and the volume are declared as bundle resources (resources/data.yml): nothing to create here.
    base = f"/Volumes/{a.catalog}/{a.landing_schema}/{a.volume}"

    rnd = random.Random(7)
    orders = [
        (i, rnd.randint(1, 20), round(rnd.uniform(5, 150), 2), rnd.choice(["new", "paid", "shipped"]),
         f"2026-12-{rnd.randint(1, 20):02d}")
        for i in range(1, 201)
    ]
    # Deliberately bad rows: missing order_id and negative amount.
    orders += [(None, 3, 40.0, "new", "2026-12-21"), (9001, 4, -15.0, "paid", "2026-12-21")]
    spark.createDataFrame(orders, "order_id int, customer_id int, amount double, status string, order_date string") \
        .coalesce(1).write.mode("overwrite").json(f"{base}/orders")

    # Customer change feed: INSERT, then UPDATE (city change), then DELETE. `seq` orders the changes.
    cities = ["Milan", "Turin", "Rome", "Naples"]
    feed = [(c, f"customer_{c:02d}", rnd.choice(cities), "INSERT", 1) for c in range(1, 21)]
    feed += [(c, f"customer_{c:02d}", rnd.choice(cities), "UPDATE", 2) for c in (2, 5, 7)]
    feed += [(c, f"customer_{c:02d}", None, "DELETE", 3) for c in (11, 12)]
    spark.createDataFrame(feed, "customer_id int, name string, city string, operation string, seq int") \
        .coalesce(1).write.mode("overwrite").json(f"{base}/customers_cdc")
    print(f"Wrote synthetic files under {base}")


if __name__ == "__main__":
    main()
