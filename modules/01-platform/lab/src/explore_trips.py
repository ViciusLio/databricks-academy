# Databricks notebook source
# Explores the Databricks sample table samples.nyctaxi.trips and saves a small summary table.
# Run it as the bundle job, or open it in the workspace and run it cell by cell (Shift+Enter).

# COMMAND ----------
dbutils.widgets.text("catalog", "workspace")
dbutils.widgets.text("schema", "dev_sandbox_m01")
catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")

# COMMAND ----------
# Look first: a few rows and the column list.
display(spark.sql("SELECT * FROM samples.nyctaxi.trips LIMIT 10"))
display(spark.sql("DESCRIBE TABLE samples.nyctaxi.trips"))

# COMMAND ----------
# One row per pickup zip: how many trips, average fare, average distance.
spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{catalog}`.`{schema}`")
target = f"`{catalog}`.`{schema}`.trips_by_zip"
spark.sql(f"""
    CREATE OR REPLACE TABLE {target} AS
    SELECT pickup_zip,
           count(*)                     AS trips,
           round(avg(fare_amount), 2)   AS avg_fare,
           round(avg(trip_distance), 2) AS avg_distance
    FROM samples.nyctaxi.trips
    GROUP BY pickup_zip
""")

# COMMAND ----------
display(spark.sql(f"SELECT * FROM {target} ORDER BY trips DESC LIMIT 10"))
print(f"Wrote summary table {target}")
