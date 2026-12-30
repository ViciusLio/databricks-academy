import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "src"))

import yaml  # noqa: E402

import policy_check as P  # noqa: E402

SOURCE = {
    "name": "orders", "owner": "sales", "description": "d", "rows": 50, "key": "order_id", "contains_personal_data": False,
    "columns": [{"name": "order_id", "type": "int"}, {"name": "city", "type": "string"}],
}
REQ = {"id": "req-20261230-orders", "status": "approved", "requested_by": "a", "created": "t", "source": SOURCE, "approval": {"by": "a", "at": "t"}}
GOOD = [("A", "sources/orders.yml"), ("A", "requests/req-20261230-orders.yml")]
REF = "agent/req-20261230-orders"


def reader(card=SOURCE, req=REQ):
    files = {"sources/orders.yml": yaml.safe_dump(card), "requests/req-20261230-orders.yml": yaml.safe_dump(req)}
    return lambda path: files[path]


def test_good_agent_pr_passes():
    assert P.evaluate(GOOD, reader(), REF) == []


def test_human_pr_is_out_of_scope():
    assert P.evaluate([("M", "databricks.yml")], lambda p: "", "feature/anything") == []


def test_agent_touching_other_files_fails():
    for extra in (("A", ".github/workflows/pr-rules.yml"), ("M", "databricks.yml"), ("A", "tools/policy_check.py"), ("A", "resources/app.yml")):
        assert P.evaluate(GOOD + [extra], reader(), REF), extra


def test_modification_or_deletion_of_an_existing_card_fails():
    assert P.evaluate([("M", "sources/orders.yml"), GOOD[1]], reader(), REF)
    assert P.evaluate([("D", "sources/orders.yml"), GOOD[1]], reader(), REF)


def test_missing_second_file_fails():
    assert P.evaluate(GOOD[:1], reader(), REF)


def test_unapproved_or_mismatched_requests_fail():
    draft = copy.deepcopy(REQ)
    draft["status"] = "draft"
    assert P.evaluate(GOOD, reader(req=draft), REF)
    other = copy.deepcopy(REQ)
    other["source"]["rows"] = 51
    assert P.evaluate(GOOD, reader(req=other), REF)
    assert P.evaluate(GOOD, reader(), "agent/req-20261230-other")


def test_invalid_card_fails():
    bad = copy.deepcopy(SOURCE)
    bad["rows"] = 0
    req = copy.deepcopy(REQ)
    req["source"] = bad
    assert P.evaluate(GOOD, reader(card=bad, req=req), REF)


def test_garbage_files_fail_cleanly():
    assert P.evaluate(GOOD, lambda p: ":\n  - [", REF)
    assert P.evaluate(GOOD, lambda p: "- just\n- a list", REF)
