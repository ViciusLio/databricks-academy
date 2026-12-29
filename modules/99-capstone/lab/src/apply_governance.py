"""Adds column comments and tags to the silver and gold tables the capstone pipeline publishes (synthetic data only). Same step as module 06.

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

def tags(domain, classification, pii):
    return {"domain": domain, "owner": OWNER, "classification": classification, "pii": pii}


ORDER_COLUMNS = {
    "order_id": "Order number from the source system, unique per order",
    "customer_id": "Customer who placed the order (customer table, same key)",
    "product": "Product sold (notebook, pen, backpack, lamp or mug)",
    "quantity": "Units sold, greater than zero for a valid order",
    "unit_price": "Price of one unit in euro",
    "status": "Order state: paid, shipped or cancelled",
    "order_date": "Day the order was placed",
}

# (schema key, table, kind, tags, {column: comment}). kind: "st" streaming table, "mv" materialized view.
TABLES = [
    ("silver", "dda_order", "st", tags("sales", "internal", "false"), ORDER_COLUMNS),
    ("silver", "dda_order_event_checked", "st", tags("sales", "internal", "false"),
     {**ORDER_COLUMNS, "op": "Change type from the source: INSERT, UPDATE or DELETE",
      "seq": "Sequence number that orders the changes of one order"}),
    ("silver", "dda_order_rejected", "st", tags("sales", "internal", "false"),
     {"order_id": "Order number from the source system (text, as received)",
      "_source_file": "File the event came from",
      "_ingested_at": "When the event was read into bronze"}),
    ("silver", "dda_customer_history", "st", tags("customer", "confidential", "true"),
     {"customer_id": "Customer number from the source system, unique per customer",
      "name": "Customer name (synthetic)",
      "city": "City of the customer in this version of the row",
      "__START_AT": "Sequence number where this version starts",
      "__END_AT": "Sequence number where this version ends, empty for the current version"}),
    ("gold_shared", "dda_customer", "mv", tags("customer", "confidential", "true"),
     {"customer_id": "Customer number, unique per customer",
      "name": "Customer name (synthetic)",
      "city": "Current city of the customer"}),
    ("gold_sales", "dda_order_fact", "mv", tags("sales", "internal", "false"),
     {"order_id": "Order number, unique per order",
      "customer_id": "Customer who placed the order",
      "order_date": "Day the order was placed",
      "product": "Product sold",
      "quantity": "Units sold",
      "amount": "Order total in euro: quantity times unit price",
      "status": "Order state: paid, shipped or cancelled"}),
    ("gold_sales", "dda_daily_revenue", "mv", tags("sales", "internal", "false"),
     {"order_date": "Day",
      "orders": "Number of orders that day, cancelled orders excluded",
      "revenue": "Sum of order amounts that day in euro, cancelled orders excluded"}),
    ("gold_sales", "dda_revenue_by_city", "mv", tags("sales", "internal", "false"),
     {"city": "Current city of the customer",
      "orders": "Number of orders, cancelled orders excluded",
      "revenue": "Sum of order amounts in euro, cancelled orders excluded"}),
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
    p.add_argument("--gold-shared-schema", required=True)
    a = p.parse_args()
    schemas = {"silver": a.silver_schema, "gold_sales": a.gold_sales_schema, "gold_shared": a.gold_shared_schema}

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
