"""Pure logic for a dashboard request (no network, no Spark). A dashboard card says WHICH tables and WHICH 3 charts.

Each chart is a title, a kind (bar, line or table), ONE read-only SELECT written as {schema}.<table>, and for bar and line the two
columns to draw (x, y). Same SQL safety rules as the Genie space card (space_lib.check_sql). The job that builds it also checks that
the columns exist in the result and that the query returns rows.
"""

import json

from space_lib import NAME, check_sql, render_sql

REQUIRED = ("name", "title", "owner", "description", "tables", "charts")
KINDS = ("bar", "line", "table")


def check_dashboard(card, known_tables=None) -> list:
    if not isinstance(card, dict):
        return ["card is not a mapping"]
    problems = [f"missing field: {f}" for f in REQUIRED if f not in card]
    if problems:
        return problems
    if not isinstance(card["name"], str) or not NAME.match(card["name"]):
        problems.append("name must be lowercase letters, digits, underscore")
    for f, limit in (("title", 80), ("owner", 80), ("description", 400)):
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
    charts = card["charts"]
    if not isinstance(charts, list) or len(charts) != 3:
        return problems + ["charts must be a list of exactly 3 items"]
    for i, c in enumerate(charts, 1):
        if not isinstance(c, dict) or not isinstance(c.get("title"), str) or not (3 <= len(c["title"]) <= 80):
            problems.append(f"chart {i}: title of 3 to 80 characters needed")
            continue
        if c.get("kind") not in KINDS:
            problems.append(f"chart {i}: kind must be one of {KINDS}")
            continue
        if c["kind"] != "table":
            for axis in ("x", "y"):
                if not isinstance(c.get(axis), str) or not NAME.match(c[axis]):
                    problems.append(f"chart {i}: {axis} must be a column name")
        problems += [f"chart {i}: {p}" for p in check_sql(c.get("sql"), set(map(str, tables)))]
    return problems


def _columns(chart):
    return [chart["x"], chart["y"]] if chart["kind"] != "table" else None


def serialize(card, catalog, schema, columns_by_chart=None) -> str:
    """The `serialized_dashboard` JSON string of the Lakeview API: one dataset per chart, one page, a bar/line/table widget each.
    `columns_by_chart` (list of column-name lists, read from the query results) is needed for table charts."""
    datasets, layout = [], []
    positions = [(0, 0, 3, 6), (3, 0, 3, 6), (0, 6, 6, 6)]
    for i, c in enumerate(card["charts"]):
        ds = f"d{i + 1}"
        datasets.append({"name": ds, "displayName": c["title"], "queryLines": [render_sql(c["sql"], catalog, schema)]})
        cols = _columns(c) or (columns_by_chart[i] if columns_by_chart else [])
        query = {"name": "main_query", "query": {"datasetName": ds, "fields": [{"name": f, "expression": f"`{f}`"} for f in cols], "disaggregated": True}}
        frame = {"title": c["title"], "showTitle": True}
        if c["kind"] == "table":
            spec = {"version": 2, "widgetType": "table", "encodings": {"columns": [{"fieldName": f, "displayName": f} for f in cols]}, "frame": frame}
        else:
            spec = {
                "version": 3, "widgetType": c["kind"], "frame": frame,
                "encodings": {
                    "x": {"fieldName": c["x"], "scale": {"type": "categorical"}, "displayName": c["x"]},
                    "y": {"fieldName": c["y"], "scale": {"type": "quantitative"}, "displayName": c["y"]},
                },
            }
        x, y, w, h = positions[i]
        layout.append({"widget": {"name": f"w{i + 1}", "queries": [query], "spec": spec}, "position": {"x": x, "y": y, "width": w, "height": h}})
    page = {"name": "p1", "displayName": card["title"], "pageType": "PAGE_TYPE_CANVAS", "layout": layout}
    return json.dumps({"datasets": datasets, "pages": [page]})


def dashboard_title(card, target) -> str:
    return f"[{target}] {card['title']}"
