import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import intake_flow as F  # noqa: E402

MODEL = lambda t: '{"name": "orders", "owner": "sales", "description": "Synthetic orders", "rows": 50}'  # noqa: E731


def test_full_conversation_to_approved():
    s = F.new_session("tester")
    v = F.submit_text(s, "orders please", MODEL)
    assert v["question"]["field"] == "key"
    v = F.answer(s, "order_id")
    v = F.answer(s, "no")
    v = F.answer(s, "order_id:int, city:string")
    assert v["status"] == "draft" and v["approval_phrase"].startswith("approvo req-")
    v = F.approve(s, "approvo nothing", "tester")
    assert v["status"] == "draft" and "non approvato" in v["error"].lower()
    v = F.approve(s, v["approval_phrase"], "tester")
    assert v["status"] == "approved" and v["request"]["approval"]["by"] == "tester"
    assert "approval_phrase" not in v


def test_model_failure_is_not_fatal():
    def boom(_):
        raise RuntimeError("endpoint down")

    s = F.new_session("tester")
    v = F.submit_text(s, "anything", boom)
    assert v["question"]["field"] == "name"


def test_invalid_answer_keeps_the_same_question():
    s = F.new_session("tester")
    F.submit_text(s, "x", lambda t: "{}")
    v = F.answer(s, "Bad Name!")
    assert v["question"]["field"] == "name" and "non valido" in v["error"]
    v = F.answer(s, "orders")
    assert v["question"]["field"] == "owner" and "error" not in v


def test_cannot_approve_or_answer_out_of_order():
    s = F.new_session("tester")
    F.submit_text(s, "x", lambda t: "{}")
    with pytest.raises(ValueError):
        F.approve(s, "approvo x", "tester")
    s2 = F.new_session("tester")
    with pytest.raises(ValueError):
        F.answer(s2, "orders")  # no question open before the first message
