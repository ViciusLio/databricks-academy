import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "src"))

import yaml  # noqa: E402

import doc_lib as DOC  # noqa: E402
import policy_check as P  # noqa: E402

SOURCE = {
    "name": "orders", "owner": "sales", "description": "d", "rows": 50, "key": "order_id", "contains_personal_data": False,
    "columns": [{"name": "order_id", "type": "int"}, {"name": "city", "type": "string"}],
}
REQ = {"id": "req-20261230-orders", "status": "approved", "requested_by": "a", "created": "t", "source": SOURCE, "approval": {"by": "a", "at": "t"}}
GOOD = [("A", "sources/orders.yml"), ("A", "requests/req-20261230-orders.yml"), ("A", "docs/requests/req-20261230-orders.md")]
REF = "agent/req-20261230-orders"


def reader(card=SOURCE, req=REQ, doc=None):
    files = {"sources/orders.yml": yaml.safe_dump(card), "requests/req-20261230-orders.yml": yaml.safe_dump(req),
             "docs/requests/req-20261230-orders.md": doc if doc is not None else DOC.render(REQ)}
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
    assert P.evaluate([GOOD[0], GOOD[2]], reader(), REF)


def test_the_document_is_required_and_checked():
    assert P.evaluate(GOOD[:2], reader(), REF), "no document"
    assert P.evaluate(GOOD[:2], reader(), REF, require_doc=False) == [], "merged before the rule: tolerated"
    assert P.evaluate(GOOD + [("A", "docs/requests/req-20261230-other.md")], reader(), REF), "two documents"
    assert any("cite the request id" in v for v in P.evaluate(GOOD, reader(doc="---\ntitle: orders\n---\nniente id qui, ma orders"), REF))
    assert P.evaluate(GOOD, reader(doc="  "), REF)
    wrong_path = [GOOD[0], GOOD[1], ("A", "docs/requests/req-20261230-altro.md")]
    assert P.evaluate(wrong_path, lambda p: reader()("docs/requests/req-20261230-orders.md") if p.startswith("docs") else reader()(p), REF)
    assert P.evaluate(GOOD[:2] + [("A", "docs/other.md")], reader(), REF), "path not allowed"
    assert P.evaluate(GOOD[:2] + [("M", GOOD[2][1])], reader(), REF), "a document must be added, not modified"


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
