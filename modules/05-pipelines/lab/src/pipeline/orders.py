"""Pipeline source (Python): bronze streaming tables, a silver table with expectations. Synthetic data only.
Tables are written to the layer schemas of docs/NAMING_STANDARD.md with fully qualified names:
https://docs.databricks.com/aws/en/ldp/target-schema"""
from pyspark import pipelines as dp
from pyspark.sql.functions import col

# All set under `configuration` in the pipeline resource (resources/orders_pipeline.yml).
landing = spark.conf.get("landing_path")
catalog = spark.conf.get("catalog")
bronze = spark.conf.get("bronze_schema")
silver = spark.conf.get("silver_schema")


def fq(schema: str, table: str) -> str:
    return f"{catalog}.{schema}.{table}"


# Streaming table: Auto Loader reads new files incrementally from the volume.
@dp.table(name=fq(bronze, "web_orders"), comment="Raw web shop orders as they arrive, append only (synthetic data)")
def web_orders():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .load(f"{landing}/orders")
    )


# Streaming table that feeds the AUTO CDC flow in customers.sql.
@dp.table(name=fq(bronze, "web_customer_events"), comment="Raw web shop customer change feed (insert, update, delete), append only (synthetic data)")
def web_customer_events():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .load(f"{landing}/customers_cdc")
    )


# Expectations: warn keeps the row, drop removes it, fail stops the update.
# Silver, business view: one row per valid order. Column comments and tags are added by src/apply_governance.py.
@dp.table(name=fq(silver, "web_order"), comment="Valid web shop orders: rows without an order id or with a non-positive amount are dropped")
@dp.expect("known_status", "status IN ('new', 'paid', 'shipped')")
@dp.expect_or_drop("has_order_id", "order_id IS NOT NULL")
@dp.expect_or_drop("positive_amount", "amount > 0")
def web_order():
    return spark.readStream.table(fq(bronze, "web_orders")).select(
        "order_id", "customer_id", "amount", "status", col("order_date").cast("date").alias("order_date")
    )
