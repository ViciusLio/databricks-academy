"""Pure logic: validate a source card and build deterministic synthetic rows. No Spark, no network (tested on a laptop)."""

import datetime
import random
import re

TYPES = ("int", "string", "double", "date")
NAME = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
CITIES = ["Napoli", "Bologna", "Torino", "Palermo", "Genova", "Bari"]
REQUIRED = ("name", "owner", "description", "rows", "key", "contains_personal_data", "columns")


def check_card(card) -> list:
    """Return a list of problems (empty list = valid card)."""
    if not isinstance(card, dict):
        return ["card is not a mapping"]
    problems = [f"missing field: {f}" for f in REQUIRED if f not in card]
    if problems:
        return problems
    if not isinstance(card["name"], str) or not NAME.match(card["name"]):
        problems.append("name must be lowercase letters, digits, underscore")
    if not (isinstance(card["rows"], int) and not isinstance(card["rows"], bool) and 1 <= card["rows"] <= 10000):
        problems.append("rows must be an integer between 1 and 10000")
    if not isinstance(card["contains_personal_data"], bool):
        problems.append("contains_personal_data must be true or false")
    cols = card["columns"]
    if not isinstance(cols, list) or not cols:
        return problems + ["columns must be a non-empty list"]
    names = []
    for c in cols:
        if not isinstance(c, dict) or c.get("type") not in TYPES or not isinstance(c.get("name"), str) or not NAME.match(c["name"]):
            problems.append(f"bad column: {c!r}")
        else:
            names.append(c["name"])
    if len(set(names)) != len(names):
        problems.append("duplicate column names")
    if card["key"] not in names:
        problems.append("key must be one of the columns")
    return problems


def make_rows(card) -> list:
    """Deterministic rows (same card = same rows). The key column is unique (1..rows)."""
    rnd = random.Random(card["name"])
    rows = []
    for i in range(1, card["rows"] + 1):
        row = []
        for c in card["columns"]:
            if c["name"] == card["key"]:
                row.append(i if c["type"] == "int" else str(i))
            elif c["type"] == "int":
                row.append(rnd.randint(0, 1000))
            elif c["type"] == "double":
                row.append(round(rnd.uniform(0, 1000), 2))
            elif c["type"] == "date":
                row.append(datetime.date(2024, 1, 1) + datetime.timedelta(days=rnd.randint(0, 700)))
            else:
                row.append(rnd.choice(CITIES))
        rows.append(tuple(row))
    return rows
