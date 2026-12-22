"""Pipeline source (Python): bronze streaming tables, a silver table with expectations. Synthetic data only."""
from pyspark import pipelines as dp
from pyspark.sql.functions import col

landing = spark.conf.get("landing_path")  # set under `configuration` in the pipeline resource


# Streaming table: Auto Loader reads new files incrementally from the volume.
@dp.table(comment="Raw orders as they arrive")
def orders_bronze():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .load(f"{landing}/orders")
    )


# Streaming table that feeds the AUTO CDC flow in customers.sql.
@dp.table(comment="Raw customer change feed")
def customers_bronze():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .load(f"{landing}/customers_cdc")
    )


# Expectations: warn keeps the row, drop removes it, fail stops the update.
@dp.table(comment="Clean orders")
@dp.expect("known_status", "status IN ('new', 'paid', 'shipped')")
@dp.expect_or_drop("has_order_id", "order_id IS NOT NULL")
@dp.expect_or_drop("positive_amount", "amount > 0")
def orders_silver():
    return spark.readStream.table("orders_bronze").select(
        "order_id", "customer_id", "amount", "status", col("order_date").cast("date").alias("order_date")
    )
