"""DataFrame transformations: small functions, DataFrame in, DataFrame out, no I/O, no global state."""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def clean_orders(df: DataFrame) -> DataFrame:
    """Normalize product names, drop rows without a positive amount, drop duplicate order ids."""
    return (
        df.withColumn("product", F.lower(F.trim("product")))
        .filter(F.col("amount").isNotNull() & (F.col("amount") > 0))
        .dropDuplicates(["order_id"])
    )


def daily_revenue(df: DataFrame) -> DataFrame:
    """One row per day: number of orders and total amount."""
    return (
        df.groupBy("order_date")
        .agg(F.count("*").alias("orders"), F.round(F.sum("amount"), 2).alias("revenue"))
        .orderBy("order_date")
    )
