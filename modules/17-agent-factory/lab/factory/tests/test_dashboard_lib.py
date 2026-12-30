import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import dashboard_lib as D  # noqa: E402

GOOD = {
    "name": "sales_stock", "title": "Sales and stock", "owner": "business", "description": "Sales and stock of the shop",
    "tables": ["sales", "product_stock"],
    "charts": [
        {"title": "Sales by city", "kind": "bar", "x": "city", "y": "total", "sql": "SELECT city, sum(amount) AS total FROM {schema}.sales GROUP BY city"},
        {"title": "Sales by month", "kind": "line", "x": "m", "y": "total", "sql": "SELECT date_trunc('month', sale_date) AS m, sum(amount) AS total FROM {schema}.sales GROUP BY 1 ORDER BY 1"},
        {"title": "Lowest stock", "kind": "table", "sql": "SELECT sku, quantity FROM {schema}.product_stock ORDER BY quantity LIMIT 10"},
    ],
}


def bad(**kw):
    c = json.loads(json.dumps(GOOD))
    c.update(kw)
    return c


def test_good_card_is_valid():
    assert D.check_dashboard(GOOD, {"sales", "product_stock"}) == []


def with_chart(i, **kw):
    ch = json.loads(json.dumps(GOOD["charts"]))
    ch[i].update(kw)
    return bad(charts=ch)


@pytest.mark.parametrize("card", [
    bad(name="Bad"), bad(tables=[]), bad(charts=GOOD["charts"][:2]), bad(title=""), bad(tables=["sales", "nope"]),
    with_chart(0, kind="pie"), with_chart(0, x="Bad Col"), with_chart(0, sql="DROP TABLE {schema}.sales"),
    with_chart(1, sql="SELECT * FROM {schema}.sales; SELECT 1"), with_chart(2, sql="SELECT * FROM {schema}.other_table"),
    with_chart(0, title="x"),
])
def test_bad_cards(card):
    assert D.check_dashboard(card, {"sales", "product_stock"})


def test_missing_source_card_is_reported():
    assert any("no source card" in p for p in D.check_dashboard(GOOD, {"sales"}))


def test_serialize_has_three_datasets_and_widgets():
    d = json.loads(D.serialize(GOOD, "workspace", "factory_test", [None, None, ["sku", "quantity"]]))
    assert [x["name"] for x in d["datasets"]] == ["d1", "d2", "d3"]
    assert all("`workspace`.`factory_test`." in x["queryLines"][0] for x in d["datasets"])
    widgets = [w["widget"]["spec"]["widgetType"] for w in d["pages"][0]["layout"]]
    assert widgets == ["bar", "line", "table"]
    table = d["pages"][0]["layout"][2]["widget"]
    assert [f["name"] for f in table["queries"][0]["query"]["fields"]] == ["sku", "quantity"]
    assert D.dashboard_title(GOOD, "prod") == "[prod] Sales and stock"
