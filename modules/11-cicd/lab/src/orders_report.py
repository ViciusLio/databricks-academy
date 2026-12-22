"""Synthetic orders and a per-product total. Pure functions first (testable with pytest, no Spark), Spark only in main()."""
import argparse
import random
from collections import defaultdict
from datetime import date, timedelta

PRODUCTS = ["halo", "wings", "scroll", "pitchfork", "harp"]


def make_orders(n: int, seed: int = 42) -> list[tuple]:
    """Return n synthetic orders: (order_id, store, product, amount, order_date). Same seed, same rows."""
    rnd = random.Random(seed)
    start = date(2026, 1, 1)
    return [
        (i, f"store_{rnd.randint(1, 8):02d}", rnd.choice(PRODUCTS),
         round(rnd.uniform(3, 40), 2), start + timedelta(days=rnd.randint(0, 364)))
        for i in range(1, n + 1)
    ]


def total_by_product(rows: list[tuple]) -> dict[str, float]:
    """Sum the amount per product."""
    totals: dict[str, float] = defaultdict(float)
    for _, _, product, amount, _ in rows:
        totals[product] += amount
    return {k: round(v, 2) for k, v in sorted(totals.items())}


def main() -> None:
    from pyspark.sql import SparkSession  # imported here so the tests do not need pyspark

    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--rows", type=int, default=500)
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    rows = make_orders(a.rows)
    df = spark.createDataFrame(rows, "order_id int, store string, product string, amount double, order_date date")
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{a.catalog}`.`{a.schema}`")
    target = f"`{a.catalog}`.`{a.schema}`.orders"
    df.write.mode("overwrite").saveAsTable(target)
    print(f"Wrote {len(rows)} synthetic rows to {target}")
    print(f"Totals: {total_by_product(rows)}")


if __name__ == "__main__":
    main()
