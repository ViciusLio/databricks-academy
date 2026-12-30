"""Pure logic for a Genie space request (no network, no Spark). A space card says WHICH tables and WHICH 3 example questions.

The card is data; the example SQL uses the placeholder {schema} so the same card works in the test and the prod schema.
Safety rules (checked before a card can be proposed, again by the rules role, again by the test job):
 - only tables that have a source card (they were ingested through this factory), 1 to 5 of them;
 - exactly 3 example questions, each with ONE read-only SELECT that only reads those tables through {schema}.<table>.
"""

import hashlib
import json
import re

NAME = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
REQUIRED = ("name", "title", "owner", "description", "tables", "instructions", "questions")
BANNED = re.compile(
    r"\b(insert|update|delete|drop|create|alter|grant|revoke|merge|truncate|copy|call|set|use|optimize|vacuum|refresh|"
    r"declare|execute|exec|union|into|outfile)\b|--|/\*|;",
    re.IGNORECASE,
)
TARGET = re.compile(r"\b(?:from|join)\s+([^\s,)(]+)", re.IGNORECASE)


def check_sql(sql, tables) -> list:
    if not isinstance(sql, str) or not (10 <= len(sql) <= 1500):
        return ["sql must be text of 10 to 1500 characters"]
    problems = []
    if not re.match(r"^\s*select\b", sql, re.IGNORECASE):
        problems.append("sql must be a single SELECT")
    if BANNED.search(sql):
        problems.append("sql contains a forbidden word or character")
    if "`" in sql:
        problems.append("sql must not use backticks")
    targets = TARGET.findall(sql)
    if not targets:
        problems.append("sql must read from a table")
    for t in targets:
        m = re.fullmatch(r"\{schema\}\.([a-z][a-z0-9_]*)", t)
        if not m or m.group(1) not in tables:
            problems.append(f"table reference not allowed: {t}")
    if re.search(r"\b[a-z_]\w*\.[a-z_]\w*\.[a-z_]\w*", sql.replace("{schema}", "S"), re.IGNORECASE):
        problems.append("only {schema}.<table> references are allowed")
    return problems


def check_space(card, known_tables=None) -> list:
    """Problems of a space card (empty list = valid). known_tables: names that have a source card, if the caller can tell."""
    if not isinstance(card, dict):
        return ["card is not a mapping"]
    problems = [f"missing field: {f}" for f in REQUIRED if f not in card]
    if problems:
        return problems
    if not isinstance(card["name"], str) or not NAME.match(card["name"]):
        problems.append("name must be lowercase letters, digits, underscore")
    for f, limit in (("title", 80), ("owner", 80), ("description", 400), ("instructions", 800)):
        if not isinstance(card[f], str) or not (1 <= len(card[f].strip()) <= limit):
            problems.append(f"{f} must be text of 1 to {limit} characters")
    tables = card["tables"]
    if not isinstance(tables, list) or not (1 <= len(tables) <= 5) or len(set(map(str, tables))) != len(tables):
        return problems + ["tables must be a list of 1 to 5 different table names"]
    for t in tables:
        if not isinstance(t, str) or not NAME.match(t):
            problems.append(f"bad table name: {t!r}")
        elif known_tables is not None and t not in known_tables:
            problems.append(f"table {t} has no source card: ingest it through the factory first")
    qs = card["questions"]
    if not isinstance(qs, list) or len(qs) != 3:
        return problems + ["questions must be a list of exactly 3 items"]
    for i, q in enumerate(qs, 1):
        if not isinstance(q, dict) or not isinstance(q.get("question"), str) or not (5 <= len(q["question"]) <= 200):
            problems.append(f"question {i}: text of 5 to 200 characters needed")
            continue
        problems += [f"question {i}: {p}" for p in check_sql(q.get("sql"), set(map(str, tables)))]
    return problems


def render_sql(sql, catalog, schema) -> str:
    return sql.replace("{schema}", f"`{catalog}`.`{schema}`")


def _id(*parts) -> str:
    return hashlib.md5("|".join(parts).encode("utf-8")).hexdigest()


def serialize(card, catalog, schema) -> str:
    """The `serialized_space` JSON string of the Genie API (version 2, same shape as a space read back from the workspace)."""
    qs = sorted(
        ({"id": _id(card["name"], q["question"]), "question": [q["question"]], "sql": [render_sql(q["sql"], catalog, schema)]} for q in card["questions"]),
        key=lambda x: x["id"],
    )
    body = {
        "version": 2,
        "data_sources": {"tables": [{"identifier": f"{catalog}.{schema}.{t}"} for t in sorted(card["tables"])]},
        "instructions": {
            "text_instructions": [{"id": _id(card["name"], "instructions"), "content": [card["instructions"]]}],
            "example_question_sqls": qs,
        },
    }
    return json.dumps(body)


def space_title(card, target) -> str:
    return f"[{target}] {card['title']}"
