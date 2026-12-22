"""Hello job for module 00. Prints a greeting and who runs it. Touches no data."""
import argparse

from pyspark.sql import SparkSession


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--greeting", required=True)
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--target", required=True)
    a = p.parse_args()

    spark = SparkSession.builder.getOrCreate()
    user = spark.sql("SELECT current_user()").first()[0]
    print(f"{a.greeting}! target={a.target} catalog={a.catalog} schema={a.schema}")
    print(f"This run belongs to: {user}")


if __name__ == "__main__":
    main()
