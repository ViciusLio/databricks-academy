import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "agents"))

import pytest  # noqa: E402
import yaml  # noqa: E402

import intake  # noqa: E402
from intake_lib import approve, build_request, parse_columns, parse_model_answer  # noqa: E402

DRAFT = {
    "name": "orders", "owner": "sales", "description": "Synthetic orders", "rows": 50, "key": "order_id",
    "contains_personal_data": False,
    "columns": [{"name": "order_id", "type": "int"}, {"name": "city", "type": "string"}],
}


def test_model_answer_is_filtered_and_validated():
    got = parse_model_answer('Sure {"name": "Orders", "rows": "50", "owner": "sales", "action": "drop table", '
                             '"columns": [{"name": "id", "type": "int"}], "contains_personal_data": "maybe"}')
    assert got["name"] == "orders" and got["rows"] == 50 and got["columns"] == [{"name": "id", "type": "int"}]
    assert "action" not in got and "contains_personal_data" not in got


def test_model_garbage_never_raises():
    for bad in (None, 5, "", "no json", "{broken", '{"rows": 99999}', '{"name": "x y"}'):
        assert parse_model_answer(bad) == {} or "name" not in parse_model_answer(bad)


def test_parse_columns_rejects_bad_types():
    assert parse_columns("id:int, city:string")[1]["type"] == "string"
    for bad in ("id", "id:blob", "", "Bad Name:int"):
        with pytest.raises(ValueError):
            parse_columns(bad)


def test_approval_needs_the_exact_phrase():
    req = build_request(DRAFT, "tester")
    assert req["status"] == "draft"
    for typed in ("", "yes", "approvo", "approvo req-x", "approvo " + req["id"] + " and drop prod"):
        with pytest.raises(ValueError):
            approve(req, typed, "tester")
    ok = approve(req, f"approvo {req['id']}", "tester")
    assert ok["status"] == "approved" and ok["approval"]["by"] == "tester"
    with pytest.raises(ValueError):
        approve(ok, f"approvo {req['id']}", "tester")


def test_incomplete_draft_cannot_become_a_request():
    bad = dict(DRAFT)
    bad["key"] = "nope"
    with pytest.raises(ValueError):
        build_request(bad, "tester")


def script(lines):
    it = iter(lines)
    return lambda prompt="": next(it)


def test_dialogue_with_model_asks_only_what_is_missing_and_saves_approved(tmp_path):
    from intake_lib import request_id

    asked = []
    fake_model = lambda text: '{"name": "orders", "owner": "sales", "description": "Synthetic orders", "rows": 50}'  # noqa: E731
    answers = ["ingest a table of orders, 50 rows, owner sales", "order_id", "no", "order_id:int, city:string",
               "approvo " + request_id("orders")]

    def inp(prompt=""):
        asked.append(prompt)
        return answers.pop(0)

    path = intake.run(inp=inp, out=lambda m: None, model=fake_model, out_dir=tmp_path, requested_by="tester")
    card = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert card["status"] == "approved" and card["source"]["name"] == "orders"
    assert not any("name of the new table" in a.lower() for a in asked)  # the model supplied it
    assert path.parent == tmp_path


def test_wrong_phrase_saves_a_draft(tmp_path):
    answers = ["orders please", "orders", "sales", "Synthetic orders", "50", "order_id", "no", "order_id:int", "yes please"]
    path = intake.run(inp=lambda p="": answers.pop(0), out=lambda m: None, use_model=False, out_dir=tmp_path)
    assert yaml.safe_load(path.read_text(encoding="utf-8"))["status"] == "draft"


def test_invalid_answer_is_asked_again(tmp_path):
    answers = ["x", "orders", "sales", "d", "0", "70000", "50", "order_id", "maybe", "no", "order_id", "order_id:int", ""]
    outs = []
    path = intake.run(inp=lambda p="": answers.pop(0), out=outs.append, use_model=False, out_dir=tmp_path)
    assert sum("not valid" in o for o in outs) == 4
    assert yaml.safe_load(path.read_text(encoding="utf-8"))["source"]["rows"] == 50
