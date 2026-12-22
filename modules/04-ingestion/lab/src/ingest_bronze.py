"""Auto Loader: incrementally ingests the landed JSON files into a bronze Delta table.
trigger(availableNow=True) processes everything new and then stops, so it fits a job task."""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql.functions import current_timestamp


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--mode", default="addNewColumns")
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    base = f"/Volumes/{a.catalog}/{a.schema}/landing"
    src = f"{base}/orders"
    state = f"{base}/_state/orders_bronze"      # schema + checkpoint live OUTSIDE the source folder
    target = f"`{a.catalog}`.`{a.schema}`.orders_bronze"

    stream = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", state)           # enables inference and evolution
        .option("cloudFiles.inferColumnTypes", "true")        # default is false (everything is string)
        .option("cloudFiles.schemaEvolutionMode", a.mode)
        .load(src)
        .withColumn("_ingested_at", current_timestamp())
    )
    query = (
        stream.writeStream
        .option("checkpointLocation", state)
        .option("mergeSchema", "true")                        # let the Delta target accept new columns
        .trigger(availableNow=True)
        .toTable(target)
    )
    query.awaitTermination()
    print(f"Ingest finished (mode={a.mode}). Rows now in {target}: {spark.table(target).count()}")


if __name__ == "__main__":
    main()
