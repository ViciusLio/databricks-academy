"""Entry points of the wheel: `transform` writes the tables, `check` asserts on them (integration check), `govern` adds comments and tags.

Tables (names in governance.py): bronze.pos_orders (raw, dirty), silver.pos_order (clean), gold_sales.pos_daily_revenue.
The schemas are bundle resources (resources/orders_tx.job.yml); the job passes their names.
"""
import argparse

from pyspark.sql import SparkSession

from orders_tx.data import RAW_SCHEMA, make_orders
from orders_tx.governance import BRONZE_TABLE, GOLD_TABLE, SILVER_TABLE, statements, unset_statement, TABLES
from orders_tx.transforms import clean_orders, daily_revenue

SILVER_COLUMNS = ["order_id", "customer", "product", "amount", "order_date"]
GOLD_COLUMNS = ["order_date", "orders", "revenue"]


def _args(with_rows: bool) -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--bronze-schema", required=True)
    p.add_argument("--silver-schema", required=True)
    p.add_argument("--gold-schema", required=True)
    if with_rows:
        p.add_argument("--rows", type=int, default=1000)
    return p.parse_args()


def _schemas(a: argparse.Namespace) -> dict[str, str]:
    return {"bronze": a.bronze_schema, "silver": a.silver_schema, "gold_sales": a.gold_schema}


def _name(a: argparse.Namespace, layer: str, table: str) -> str:
    return f"`{a.catalog}`.`{_schemas(a)[layer]}`.`{table}`"


def main() -> None:
    a = _args(with_rows=True)
    spark = SparkSession.builder.getOrCreate()
    raw = spark.createDataFrame(make_orders(a.rows), RAW_SCHEMA)
    raw.write.mode("overwrite").saveAsTable(_name(a, "bronze", BRONZE_TABLE))
    silver = clean_orders(spark.table(_name(a, "bronze", BRONZE_TABLE)))
    silver.write.mode("overwrite").saveAsTable(_name(a, "silver", SILVER_TABLE))
    daily_revenue(spark.table(_name(a, "silver", SILVER_TABLE))).write.mode("overwrite").saveAsTable(_name(a, "gold_sales", GOLD_TABLE))
    print(f"raw={raw.count()} clean={silver.count()} -> {a.catalog}.{a.bronze_schema} / {a.silver_schema} / {a.gold_schema}")


def check() -> None:
    """Integration check on the real tables: schema, no bad rows, totals agree. Raises on failure."""
    a = _args(with_rows=False)
    spark = SparkSession.builder.getOrCreate()
    silver, gold = spark.table(_name(a, "silver", SILVER_TABLE)), spark.table(_name(a, "gold_sales", GOLD_TABLE))
    assert silver.columns == SILVER_COLUMNS, f"unexpected silver columns: {silver.columns}"
    assert gold.columns == GOLD_COLUMNS, f"unexpected gold columns: {gold.columns}"
    assert silver.count() > 0, f"{SILVER_TABLE} is empty"
    assert silver.filter("amount IS NULL OR amount <= 0").count() == 0, "bad amounts survived the cleaning"
    assert silver.count() == silver.select("order_id").distinct().count(), "duplicate order ids"
    total_silver = silver.agg({"amount": "sum"}).first()[0]
    total_gold = gold.agg({"revenue": "sum"}).first()[0]
    assert abs(total_silver - total_gold) < 1.0, f"totals differ: {total_silver} vs {total_gold}"
    print("check OK")


def govern() -> None:
    """Table and column comments and tags (names proposed in docs/NAMING_STANDARD.md). Run after `transform`: saveAsTable overwrite may drop them."""
    a = _args(with_rows=False)
    spark = SparkSession.builder.getOrCreate()
    schemas = _schemas(a)
    for layer, (table, _, _) in TABLES.items():
        try:  # SET TAGS raises when a key already exists: clear ours first (the first run has nothing to unset)
            spark.sql(unset_statement(a.catalog, schemas[layer], table))
        except Exception as e:  # noqa: BLE001
            print(f"  (unset tags on {table}: {type(e).__name__}, continuing)")
    for sql, what in statements(a.catalog, schemas):
        spark.sql(sql)
        print(f"applied: {what}")
