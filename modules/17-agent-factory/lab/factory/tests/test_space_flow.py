import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import space_flow as F  # noqa: E402

CARDS = {
    "sales": {"description": "sales", "columns": [{"name": "sale_id", "type": "int"}, {"name": "amount", "type": "double"}, {"name": "city", "type": "string"}]},
    "product_stock": {"description": "stock", "columns": [{"name": "sku", "type": "string"}, {"name": "quantity", "type": "int"}]},
}
GOOD_ANSWER = {
    "title": "Sales and stock", "description": "Sales and stock of the shop", "instructions": "amount is euro", "tables": ["sales", "product_stock", "ghost"],
    "questions": [
        {"question": "Sales by city", "sql": "SELECT city, sum(amount) FROM {schema}.sales GROUP BY city"},
        {"question": "Biggest sales", "sql": "SELECT sale_id, amount FROM {schema}.sales ORDER BY amount DESC LIMIT 10"},
        {"question": "Low stock", "sql": "SELECT sku, quantity FROM {schema}.product_stock ORDER BY quantity LIMIT 10"},
    ],
}


def model_returning(d):
    return lambda system, user: "Sure!\n" + json.dumps(d)


def test_model_proposal_is_filtered_and_only_owner_is_asked():
    s = F.new_session("u@example.org")
    v = F.submit_text(s, "I want sales and stock", model_returning(GOOD_ANSWER), CARDS)
    assert s["draft"]["tables"] == ["product_stock", "sales"]  # the invented table is dropped
    assert v["question"]["field"] == "owner"
    v = F.answer(s, "business team", None, CARDS)
    assert v["status"] == "draft" and v["request"]["space"]["name"] == "sales_and_stock"
    assert v["approval_phrase"] == "approvo " + v["request"]["id"]


def test_wrong_phrase_does_not_approve_right_one_does():
    s = F.new_session("u")
    F.submit_text(s, "x", model_returning(GOOD_ANSWER), CARDS)
    F.answer(s, "team", None, CARDS)
    assert "error" in F.approve(s, "approvo req-20260101-other", "u")
    assert s["status"] == "draft"
    v = F.approve(s, "approvo " + s["request"]["id"], "boss")
    assert v["status"] == "approved" and v["request"]["approval"]["by"] == "boss"


def test_unsafe_sql_from_the_model_is_dropped_and_user_is_asked_again():
    evil = json.loads(json.dumps(GOOD_ANSWER))
    evil["questions"][0]["sql"] = "SELECT * FROM {schema}.sales; DROP TABLE {schema}.sales"
    s = F.new_session("u")
    v = F.submit_text(s, "x", model_returning(evil), CARDS)
    assert "questions" not in s["draft"] and v["question"]["field"] == "describe"


def test_model_down_still_asks_what_is_needed():
    def boom(system, user):
        raise RuntimeError("down")
    s = F.new_session("u")
    v = F.submit_text(s, "x", boom, CARDS)
    assert v["question"]["field"] == "describe"
    v = F.answer(s, "use sales", model_returning(GOOD_ANSWER), CARDS)
    assert v["question"]["field"] == "owner"


def test_prompt_injection_text_cannot_add_unknown_tables():
    bad = {"tables": ["secret"], "questions": GOOD_ANSWER["questions"]}
    assert F.parse(json.dumps(bad), CARDS) == {}


@pytest.mark.parametrize("t,expected", [("Sales & Stock!", "sales_stock"), ("123 sales", "space_123_sales")])
def test_slug(t, expected):
    assert F.slug(t) == expected
