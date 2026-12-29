"""Capstone final task: checks the gold tables are not empty, then defines one metric view over them (module 14 pattern).
Synthetic data only. Run on a personal Free Edition workspace on 2026-12-29 (docs/LAB_TEST_LOG.md, row 28)."""
import argparse

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--gold-sales-schema", required=True)
    p.add_argument("--gold-shared-schema", required=True)
    a = p.parse_args()
    spark = SparkSession.builder.getOrCreate()
    sales = f"`{a.catalog}`.`{a.gold_sales_schema}`"
    shared = f"`{a.catalog}`.`{a.gold_shared_schema}`"

    # 1) A tiny data check: fail the task (and so the job) if a gold table is empty.
    for schema, table in ((sales, "dda_order_fact"), (shared, "dda_customer"), (sales, "dda_daily_revenue")):
        n = spark.table(f"{schema}.{table}").count()
        print(f"{table}: {n} rows")
        if n == 0:
            raise RuntimeError(f"{table} is empty: the Work is not finished")

    # 2) One definition of 'revenue' for everybody. Docs: CREATE VIEW ... WITH METRICS LANGUAGE YAML (module 14).
    spark.sql(f"""
        CREATE OR REPLACE VIEW {sales}.dda_revenue_metric
        WITH METRICS LANGUAGE YAML AS $$
        version: 1.1
        comment: DataDevilAngel revenue, one definition for everybody (dda_daily_revenue already excludes cancelled orders).
        source: {a.catalog}.{a.gold_sales_schema}.dda_daily_revenue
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
    print(f"Defined {a.catalog}.{a.gold_sales_schema}.dda_revenue_metric")


if __name__ == "__main__":
    main()
