"""Entry points of the wheel: `transform` writes the tables, `check` asserts on them (integration check)."""
import argparse

from pyspark.sql import SparkSession

from orders_tx.data import RAW_SCHEMA, make_orders
from orders_tx.transforms import clean_orders, daily_revenue

SILVER_COLUMNS = ["order_id", "customer", "product", "amount", "order_date"]
GOLD_COLUMNS = ["order_date", "orders", "revenue"]


def _args(with_rows: bool) -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    if with_rows:
        p.add_argument("--rows", type=int, default=1000)
    return p.parse_args()


def _name(a: argparse.Namespace, table: str) -> str:
    return f"`{a.catalog}`.`{a.schema}`.{table}"


def main() -> None:
    a = _args(with_rows=True)
    spark = SparkSession.builder.getOrCreate()
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{a.catalog}`.`{a.schema}`")
    raw = spark.createDataFrame(make_orders(a.rows), RAW_SCHEMA)
    raw.write.mode("overwrite").saveAsTable(_name(a, "orders_raw"))
    silver = clean_orders(spark.table(_name(a, "orders_raw")))
    silver.write.mode("overwrite").saveAsTable(_name(a, "orders_clean"))
    daily_revenue(spark.table(_name(a, "orders_clean"))).write.mode("overwrite").saveAsTable(_name(a, "daily_revenue"))
    print(f"raw={raw.count()} clean={silver.count()} -> {a.catalog}.{a.schema}")


def check() -> None:
    """Integration check on the real tables: schema, no bad rows, totals agree. Raises on failure."""
    a = _args(with_rows=False)
    spark = SparkSession.builder.getOrCreate()
    silver, gold = spark.table(_name(a, "orders_clean")), spark.table(_name(a, "daily_revenue"))
    assert silver.columns == SILVER_COLUMNS, f"unexpected silver columns: {silver.columns}"
    assert gold.columns == GOLD_COLUMNS, f"unexpected gold columns: {gold.columns}"
    assert silver.count() > 0, "orders_clean is empty"
    assert silver.filter("amount IS NULL OR amount <= 0").count() == 0, "bad amounts survived the cleaning"
    assert silver.count() == silver.select("order_id").distinct().count(), "duplicate order ids"
    total_silver = silver.agg({"amount": "sum"}).first()[0]
    total_gold = gold.agg({"revenue": "sum"}).first()[0]
    assert abs(total_silver - total_gold) < 1.0, f"totals differ: {total_silver} vs {total_gold}"
    print("check OK")
