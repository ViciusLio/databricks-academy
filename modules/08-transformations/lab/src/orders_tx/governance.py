"""Comments and tags for the lab tables. Pure Python: it only builds SQL text, so it can be unit tested without Spark.

Syntax used (official pages, checked 2026-12-29, see sources.yml of the module):
  COMMENT ON TABLE <table> IS '<text>'
  COMMENT ON COLUMN <table>.<column> IS '<text>'
  ALTER TABLE <table> SET TAGS ('k' = 'v', ...)  and  ALTER TABLE <table> UNSET TAGS ('k', ...)
Tag names are PROPOSED, not decided (docs/NAMING_STANDARD.md): domain, owner, classification, pii.
Tags are stored as plain text: never put personal or secret values in a tag.
"""
OWNER = "academy_team"  # a team label, not a person

# Business table names (singular, snake_case). The prefix `pos_` is the source system, so that two labs never write the same table.
BRONZE_TABLE = "pos_orders"
SILVER_TABLE = "pos_order"
GOLD_TABLE = "pos_daily_revenue"

TAGS = {"domain": "sales", "owner": OWNER, "classification": "internal", "pii": "false"}

ORDER_COLUMNS = {
    "order_id": "Order number from the source system",
    "customer": "Customer code (synthetic)",
    "product": "Product sold",
    "amount": "Order total in euro",
    "order_date": "Day the order was placed",
}

# layer key -> (table, table comment, {column: comment})
TABLES = {
    "bronze": (BRONZE_TABLE, "Raw synthetic orders as received, with the dirt on purpose (missing and negative amounts, duplicates)",
               {**ORDER_COLUMNS, "amount": "Order total in euro, may be missing or negative in raw data"}),
    "silver": (SILVER_TABLE, "Clean orders: product names normalized, positive amounts only, one row per order id", ORDER_COLUMNS),
    "gold_sales": (GOLD_TABLE, "Revenue per day, built from the clean orders",
                   {"order_date": "Day", "orders": "Number of orders that day", "revenue": "Sum of order amounts that day in euro"}),
}


def lit(text: str) -> str:
    """A SQL string literal. Quotes and backslashes are refused: no escaping logic to get wrong."""
    if "'" in text or "\\" in text:
        raise ValueError(f"quote or backslash not allowed in this text: {text!r}")
    return f"'{text}'"


def full_name(catalog: str, schema: str, table: str) -> str:
    return f"`{catalog}`.`{schema}`.`{table}`"


def statements(catalog: str, schemas: dict[str, str]) -> list[tuple[str, str]]:
    """(statement, description) pairs for every table. `schemas` maps the layer key to the real schema name."""
    out: list[tuple[str, str]] = []
    for layer, (table, comment, columns) in TABLES.items():
        fq = full_name(catalog, schemas[layer], table)
        out.append((f"COMMENT ON TABLE {fq} IS {lit(comment)}", f"table comment on {fq}"))
        for column, text in columns.items():
            out.append((f"COMMENT ON COLUMN {fq}.`{column}` IS {lit(text)}", f"column comment on {fq}.{column}"))
        # SET TAGS raises if a key already exists (SET TAG page), so our own keys are cleared first by the caller (UNSET is allowed to fail).
        out.append((f"ALTER TABLE {fq} SET TAGS ({', '.join(f'{lit(k)} = {lit(v)}' for k, v in TAGS.items())})", f"tags on {fq}"))
    return out


def unset_statement(catalog: str, schema: str, table: str) -> str:
    return f"ALTER TABLE {full_name(catalog, schema, table)} UNSET TAGS ({', '.join(lit(k) for k in TAGS)})"
