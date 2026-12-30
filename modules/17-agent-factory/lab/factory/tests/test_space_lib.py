import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import space_lib as S  # noqa: E402

GOOD = {
    "name": "sales_stock", "title": "Sales and stock", "owner": "business", "description": "Sales and stock of the shop",
    "tables": ["sales", "product_stock"], "instructions": "amount is the sale value in euro",
    "questions": [
        {"question": "Sales by month", "sql": "SELECT date_trunc('month', sale_date) AS m, sum(amount) AS total FROM {schema}.sales GROUP BY 1 ORDER BY 1"},
        {"question": "Sales by city", "sql": "SELECT city, sum(amount) AS total FROM {schema}.sales GROUP BY city"},
        {"question": "Products under stock", "sql": "SELECT sku, quantity FROM {schema}.product_stock ORDER BY quantity LIMIT 10"},
    ],
}


def bad(**kw):
    c = json.loads(json.dumps(GOOD))
    c.update(kw)
    return c


def test_good_card_is_valid():
    assert S.check_space(GOOD, {"sales", "product_stock"}) == []


@pytest.mark.parametrize("card", [
    bad(name="Bad Name"), bad(tables=[]), bad(tables=["sales"] * 2), bad(questions=GOOD["questions"][:2]),
    bad(title=""), bad(tables=["sales", "nope"]),
])
def test_bad_cards(card):
    assert S.check_space(card, {"sales", "product_stock"})


@pytest.mark.parametrize("sql", [
    "DROP TABLE {schema}.sales",
    "SELECT * FROM {schema}.sales; DROP TABLE x",
    "SELECT * FROM workspace.factory_prod.sales",
    "SELECT * FROM {schema}.secret_table",
    "SELECT * FROM {schema}.sales UNION SELECT * FROM {schema}.product_stock",
    "SELECT 1",
    "WITH x AS (SELECT 1) SELECT * FROM x",
    "SELECT * FROM {schema}.sales -- comment",
    "INSERT INTO {schema}.sales VALUES (1)",
    "SELECT * FROM `workspace`.`x`.`y`",
])
def test_unsafe_sql_is_rejected(sql):
    qs = [dict(q) for q in GOOD["questions"]]
    qs[0]["sql"] = sql
    assert S.check_space(bad(questions=qs), {"sales", "product_stock"})


def test_known_tables_check_only_when_asked():
    assert S.check_space(GOOD) == []  # without a list of known tables only the card itself is checked
    assert any("no source card" in p for p in S.check_space(GOOD, {"sales"}))


def test_serialize_shape_and_schema_substitution():
    d = json.loads(S.serialize(GOOD, "workspace", "factory_test"))
    assert d["version"] == 2
    assert [t["identifier"] for t in d["data_sources"]["tables"]] == ["workspace.factory_test.product_stock", "workspace.factory_test.sales"]
    sqls = [x["sql"][0] for x in d["instructions"]["example_question_sqls"]]
    assert all("`workspace`.`factory_test`." in s and "{schema}" not in s for s in sqls)
    assert all(len(x["id"]) == 32 for x in d["instructions"]["example_question_sqls"])
    assert S.serialize(GOOD, "workspace", "factory_test") == S.serialize(GOOD, "workspace", "factory_test")  # deterministic


def test_title_has_target():
    assert S.space_title(GOOD, "test") == "[test] Sales and stock"
