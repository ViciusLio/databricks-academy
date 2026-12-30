import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import dashboard_flow as F  # noqa: E402
from test_space_flow import CARDS  # noqa: E402

ANSWER = {
    "title": "Sales and stock", "description": "Sales and stock of the shop", "tables": ["sales", "product_stock", "ghost"],
    "charts": [
        {"title": "Sales by city", "kind": "bar", "x": "city", "y": "total", "sql": "SELECT city, sum(amount) AS total FROM {schema}.sales GROUP BY city"},
        {"title": "Sales trend", "kind": "line", "x": "sale_id", "y": "amount", "sql": "SELECT sale_id, amount FROM {schema}.sales ORDER BY sale_id LIMIT 50"},
        {"title": "Lowest stock", "kind": "table", "sql": "SELECT sku, quantity FROM {schema}.product_stock ORDER BY quantity LIMIT 10"},
    ],
}


def model(d):
    return lambda system, user: "Here:\n" + json.dumps(d)


def test_flow_to_draft_and_approval():
    s = F.new_session("u")
    v = F.submit_text(s, "dashboard", model(ANSWER), CARDS)
    assert v["kind"] == "dashboard" and s["draft"]["tables"] == ["product_stock", "sales"]
    assert v["question"]["field"] == "owner"
    v = F.answer(s, "team", None, CARDS)
    assert v["status"] == "draft" and v["request"]["dashboard"]["charts"][2]["kind"] == "table"
    assert "error" in F.approve(s, "approvo req-x", "u")
    assert F.approve(s, "approvo " + s["request"]["id"], "boss")["status"] == "approved"


def test_unsafe_or_incomplete_charts_are_dropped():
    evil = json.loads(json.dumps(ANSWER))
    evil["charts"][0]["sql"] = "SELECT * FROM workspace.x.y"
    s = F.new_session("u")
    v = F.submit_text(s, "x", model(evil), CARDS)
    assert "charts" not in s["draft"] and v["question"]["field"] == "describe"
    bad_kind = json.loads(json.dumps(ANSWER))
    bad_kind["charts"][1]["kind"] = "pie"
    assert "charts" not in F.parse(json.dumps(bad_kind), CARDS)
    no_axes = json.loads(json.dumps(ANSWER))
    del no_axes["charts"][0]["x"]
    assert "charts" not in F.parse(json.dumps(no_axes), CARDS)
