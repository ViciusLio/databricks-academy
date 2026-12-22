"""Capstone final task: checks the gold tables are not empty, then defines one metric view over them (module 14 pattern).
Synthetic data only. Not executed by the author against a workspace: run it once and read the log."""
import argparse

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    a = p.parse_args()
    spark = SparkSession.builder.getOrCreate()
    fq = f"`{a.catalog}`.`{a.schema}`"

    # 1) A tiny data check: fail the task (and so the job) if a gold table is empty.
    for table in ("gold_fact_orders", "gold_dim_customer", "gold_daily_revenue"):
        n = spark.table(f"{fq}.{table}").count()
        print(f"{table}: {n} rows")
        if n == 0:
            raise RuntimeError(f"{table} is empty: the Work is not finished")

    # 2) One definition of 'revenue' for everybody. Docs: CREATE VIEW ... WITH METRICS LANGUAGE YAML (module 14).
    spark.sql(f"""
        CREATE OR REPLACE VIEW {fq}.revenue_metrics
        WITH METRICS LANGUAGE YAML AS $$
        version: 1.1
        comment: DataDevilAngel revenue, one definition for everybody (gold_daily_revenue already excludes cancelled orders).
        source: {a.catalog}.{a.schema}.gold_daily_revenue
        dimensions:
          - name: Order Date
            expr: order_date
        measures:
          - name: Order Count
            expr: SUM(orders)
          - name: Total Revenue
            expr: SUM(revenue)
        $$
    """)
    print(f"Defined {a.catalog}.{a.schema}.revenue_metrics")


if __name__ == "__main__":
    main()
