"""Table lifecycle on synthetic data: create (liquid clustering), merge, evolve schema, inspect.
One script, one --step per job task. Fixed seed, so runs are repeatable. Not executed by the author
(no workspace available): check the output against the README and report differences."""
import argparse
import random
from datetime import date, timedelta

from pyspark.sql import SparkSession

PRODUCTS = ["notebook", "pen", "backpack", "lamp", "mug"]


def synthetic(rnd, n, first_id=1):
    start = date(2026, 1, 1)
    return [
        (i, f"customer_{rnd.randint(1, 200):03d}", rnd.choice(PRODUCTS),
         round(rnd.uniform(3, 120), 2), start + timedelta(days=rnd.randint(0, 364)), "new")
        for i in range(first_id, first_id + n)
    ]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--step", required=True, choices=["create", "merge", "evolve", "inspect"])
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--rows", type=int, default=1000)
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    table = f"`{a.catalog}`.`{a.schema}`.orders"
    cols = "order_id int, customer string, product string, amount double, order_date date, status string"

    if a.step == "create":
        spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{a.catalog}`.`{a.schema}`")
        # Liquid clustering: CLUSTER BY after the table name. No PARTITIONED BY, no ZORDER.
        spark.sql(f"DROP TABLE IF EXISTS {table}")  # makes the step repeatable
        spark.sql(f"CREATE TABLE {table} ({cols}) CLUSTER BY (order_date)")
        df = spark.createDataFrame(synthetic(random.Random(42), a.rows), cols)
        df.write.mode("append").saveAsTable(table)
        print(f"Created {table} with {df.count()} rows")

    elif a.step == "merge":
        # 100 changed orders (same ids, new amount, status 'updated') + 50 new orders.
        # The source has exactly one row per order_id (duplicates would make MERGE fail).
        rnd = random.Random(7)
        changed = [(i, f"customer_{rnd.randint(1, 200):03d}", rnd.choice(PRODUCTS),
                    round(rnd.uniform(3, 120), 2), date(2026, 6, 1), "updated") for i in range(1, 101)]
        new = synthetic(rnd, 50, first_id=a.rows + 1)
        spark.createDataFrame(changed + new, cols).createOrReplaceTempView("orders_updates")
        spark.sql(f"""
            MERGE INTO {table} AS t
            USING orders_updates AS s
            ON t.order_id = s.order_id
            WHEN MATCHED THEN UPDATE SET *
            WHEN NOT MATCHED THEN INSERT *
        """)
        print(f"After MERGE: {spark.table(table).count()} rows")

    elif a.step == "evolve":
        # The source gained a column (coupon). MERGE WITH SCHEMA EVOLUTION adds it to the target.
        rnd = random.Random(11)
        rows = [r + ("SAVE10",) for r in synthetic(rnd, 20, first_id=a.rows + 1000)]
        spark.createDataFrame(rows, cols + ", coupon string").createOrReplaceTempView("orders_v2")
        spark.sql(f"""
            MERGE WITH SCHEMA EVOLUTION INTO {table} AS t
            USING orders_v2 AS s
            ON t.order_id = s.order_id
            WHEN MATCHED THEN UPDATE SET *
            WHEN NOT MATCHED THEN INSERT *
        """)
        print("Columns now:", spark.table(table).columns)

    elif a.step == "inspect":
        print("--- DESCRIBE HISTORY (newest first) ---")
        spark.sql(f"DESCRIBE HISTORY {table}").select("version", "timestamp", "operation").show(truncate=False)
        # Version 1 is expected to be the first insert (version 0 = CREATE). Confirm in the history above.
        old = spark.sql(f"SELECT count(*) AS n FROM {table} VERSION AS OF 1").first()["n"]
        now = spark.table(table).count()
        print(f"Rows at VERSION AS OF 1: {old}; rows now: {now}")
        print("--- VACUUM DRY RUN (lists files, deletes nothing) ---")
        spark.sql(f"VACUUM {table} DRY RUN").show(truncate=False)


if __name__ == "__main__":
    main()
