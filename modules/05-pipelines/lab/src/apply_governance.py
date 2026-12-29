"""Adds column comments and tags to the silver and gold tables the pipeline publishes (synthetic data only).

Why a separate step: the SQL syntax for pipeline tables has a table COMMENT, but no clause for tags, and a pipeline cannot
declare comments for the columns of an AUTO CDC target. So the pipeline sets the table comment and this script does the rest.
Run it after every pipeline update (a full refresh may recreate the table).

Syntax used, all from the official pages (checked 2026-12-29, see sources.yml of the module):
  COMMENT ON COLUMN <table>.<column> IS '<text>'                        (works on tables, streaming tables, materialized views)
  ALTER STREAMING TABLE|MATERIALIZED VIEW <name> SET TAGS ('k' = 'v')   (tag key and value are string literals)
Tag names are PROPOSED, not decided (docs/NAMING_STANDARD.md): domain, owner, classification, pii.
Tag data is stored as plain text: never put personal or secret values in a tag (tags page, WARNING box).
Tag limits (tags page): 50 tags per table or column, keys and values up to 256 characters, keys case sensitive,
none of  . , - = / :  in a key.
"""
import argparse

from pyspark.sql import SparkSession

OWNER = "academy_team"  # a team label, not a person (tags are plain text)

# (schema key, table, kind, tags, {column: comment}). kind: "st" streaming table, "mv" materialized view.
TABLES = [
    ("silver", "web_order", "st",
     {"domain": "sales", "owner": OWNER, "classification": "internal", "pii": "false"},
     {"order_id": "Order number from the web shop, unique per order",
      "customer_id": "Customer who placed the order",
      "amount": "Order total in euro, always greater than zero",
      "status": "Order state: new, paid or shipped",
      "order_date": "Day the order was placed"}),
    ("silver", "web_customer", "st",
     {"domain": "customer", "owner": OWNER, "classification": "confidential", "pii": "true"},
     {"customer_id": "Customer number from the web shop, unique per customer",
      "name": "Customer name (synthetic)",
      "city": "Current city of the customer"}),
    ("gold_sales", "web_revenue_by_city", "mv",
     {"domain": "sales", "owner": OWNER, "classification": "internal", "pii": "false"},
     {"city": "Customer city",
      "orders": "Number of valid orders",
      "revenue": "Sum of order amounts in euro, rounded to cents"}),
]


def lit(text: str) -> str:
    if "'" in text or "\\" in text:
        raise ValueError(f"quote or backslash not allowed in this text: {text!r}")
    return f"'{text}'"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--silver-schema", required=True)
    p.add_argument("--gold-sales-schema", required=True)
    a = p.parse_args()
    schemas = {"silver": a.silver_schema, "gold_sales": a.gold_sales_schema}

    spark = SparkSession.builder.getOrCreate()
    for key, table, kind, tags, columns in TABLES:
        fq = f"`{a.catalog}`.`{schemas[key]}`.`{table}`"
        for column, comment in columns.items():
            spark.sql(f"COMMENT ON COLUMN {fq}.`{column}` IS {lit(comment)}")
        alter = "ALTER STREAMING TABLE" if kind == "st" else "ALTER MATERIALIZED VIEW"
        try:  # a tag key that already exists may raise an error: clear ours first (untested: see the lab README)
            spark.sql(f"{alter} {fq} UNSET TAGS ({', '.join(lit(k) for k in tags)})")
        except Exception as e:  # noqa: BLE001 - the first run has nothing to unset
            print(f"  (unset tags on {fq}: {type(e).__name__}, continuing)")
        spark.sql(f"{alter} {fq} SET TAGS ({', '.join(f'{lit(k)} = {lit(v)}' for k, v in tags.items())})")
        print(f"Governance applied to {fq}: {len(columns)} column comments, {len(tags)} tags")


if __name__ == "__main__":
    main()
