"""Genie space requests through the existing roles: plan_files (role 2), evaluate (role 3), vet_pr / vet_promotion (roles 4, 5)."""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402
import yaml  # noqa: E402

import change_lib as C  # noqa: E402
import doc_lib as DOC  # noqa: E402
import policy_check as PC  # noqa: E402
import promote_lib as P  # noqa: E402
import trial_lib as T  # noqa: E402
from test_space_lib import GOOD  # noqa: E402

REQ = {"id": "req-20261230-sales_stock", "status": "approved", "requested_by": "a", "created": "t", "space": GOOD, "approval": {"by": "a", "at": "t"}}
SRC = {"name": "x", "owner": "o", "description": "d", "rows": 5, "key": "id", "contains_personal_data": False, "columns": [{"name": "id", "type": "int"}]}
FILES = {
    "spaces/sales_stock.yml": yaml.safe_dump(GOOD),
    "requests/req-20261230-sales_stock.yml": yaml.safe_dump(REQ),
    "sources/sales.yml": yaml.safe_dump(SRC),
    "sources/product_stock.yml": yaml.safe_dump(SRC),
    "docs/requests/req-20261230-sales_stock.md": DOC.render(REQ),
}
CHANGES = [("A", "spaces/sales_stock.yml"), ("A", "requests/req-20261230-sales_stock.yml"), ("A", "docs/requests/req-20261230-sales_stock.md")]
HEAD = "agent/req-20261230-sales_stock"


def read_with(files):
    def read(path):
        return files[path]
    return read


def test_plan_files_for_a_space():
    files = C.plan_files(REQ)
    assert sorted(files) == ["docs/requests/req-20261230-sales_stock.md", "requests/req-20261230-sales_stock.yml", "spaces/sales_stock.yml"]


def test_plan_files_refuses_unapproved_or_mixed():
    r = copy.deepcopy(REQ)
    r["status"] = "draft"
    with pytest.raises(C.Refused):
        C.plan_files(r)
    r = copy.deepcopy(REQ)
    r["source"] = SRC
    with pytest.raises(C.Refused):
        C.plan_files(r)


def test_rules_pass_for_a_good_space_pr():
    assert PC.evaluate(CHANGES, read_with(FILES), HEAD) == []


def test_rules_block_a_space_whose_table_was_never_ingested():
    files = dict(FILES)
    del files["sources/sales.yml"]
    assert any("no source card" in v for v in PC.evaluate(CHANGES, read_with(files), HEAD))


def test_rules_block_unsafe_sql_and_extra_files_and_wrong_branch():
    evil = copy.deepcopy(GOOD)
    evil["questions"][0]["sql"] = "SELECT * FROM {schema}.sales; DROP TABLE {schema}.sales"
    req = copy.deepcopy(REQ)
    req["space"] = evil
    files = dict(FILES)
    files["spaces/sales_stock.yml"] = yaml.safe_dump(evil)
    files["requests/req-20261230-sales_stock.yml"] = yaml.safe_dump(req)
    assert PC.evaluate(CHANGES, read_with(files), HEAD)
    assert PC.evaluate(CHANGES + [("A", "databricks.yml")], read_with(FILES), HEAD)
    assert PC.evaluate(CHANGES, read_with(FILES), "agent/req-20261230-other")
    assert PC.evaluate([("M", "spaces/sales_stock.yml"), ("A", "requests/req-20261230-sales_stock.yml"), CHANGES[2]], read_with(FILES), HEAD)


def test_space_card_differing_from_the_request_is_blocked():
    other = copy.deepcopy(GOOD)
    other["title"] = "Something else"
    files = dict(FILES)
    files["spaces/sales_stock.yml"] = yaml.safe_dump(other)
    assert any("differs" in v for v in PC.evaluate(CHANGES, read_with(files), HEAD))


class FakeGH:
    def __init__(self, merged=False):
        self.merged = merged

    def pr(self, n):
        return {"state": "closed" if self.merged else "open", "merged": self.merged, "head_ref": HEAD, "head_sha": "abcdef1234", "base_sha": "b"}

    def pr_files(self, n):
        return CHANGES

    def file_at(self, path, ref):
        return FILES[path]

    def exists(self, path):
        return True

    def comments(self, n):
        return ["**Test environment run (role 4): PASSED**\n`abcdef1`"]


def test_vet_pr_returns_the_space_card_and_kind():
    card, sha = T.vet_pr(FakeGH(), 7)
    assert T.kind_of(card) == "space" and card["name"] == "sales_stock" and sha == "abcdef1234"
    assert T.kind_of(SRC) == "table"


def test_promotion_of_a_space_needs_the_same_gates():
    card, rid, sha = P.vet_promotion(FakeGH(merged=True), 7, "promuovo req-20261230-sales_stock")
    assert T.kind_of(card) == "space" and rid == "req-20261230-sales_stock"
    with pytest.raises(C.Refused):
        P.vet_promotion(FakeGH(merged=False), 7, "promuovo req-20261230-sales_stock")
    with pytest.raises(C.Refused):
        P.vet_promotion(FakeGH(merged=True), 7, "approvo req-20261230-sales_stock")


def test_comments_describe_a_space():
    t = T.comment_text(GOOD, "abcdef1234", 1, "passed", "ok")
    assert "Genie space" in t and "test schema" in t
    p = P.comment_text(GOOD, "req-20261230-sales_stock", "abcdef1234", 2, "passed", "ok", "someone")
    assert "Genie space" in p and "PROMOTED" in p


# ---- dashboards use the same road
from test_dashboard_lib import GOOD as DGOOD  # noqa: E402

DREQ = {"id": "req-20261230-sales_stock", "status": "approved", "requested_by": "a", "created": "t", "dashboard": DGOOD, "approval": {"by": "a", "at": "t"}}
DFILES = {
    "dashboards/sales_stock.yml": yaml.safe_dump(DGOOD),
    "requests/req-20261230-sales_stock.yml": yaml.safe_dump(DREQ),
    "sources/sales.yml": yaml.safe_dump(SRC),
    "sources/product_stock.yml": yaml.safe_dump(SRC),
    "docs/requests/req-20261230-sales_stock.md": DOC.render(DREQ),
}
DCHANGES = [("A", "dashboards/sales_stock.yml"), ("A", "requests/req-20261230-sales_stock.yml"), ("A", "docs/requests/req-20261230-sales_stock.md")]


def test_dashboard_plan_rules_and_kind():
    assert sorted(C.plan_files(DREQ)) == ["dashboards/sales_stock.yml", "docs/requests/req-20261230-sales_stock.md", "requests/req-20261230-sales_stock.yml"]
    assert PC.evaluate(DCHANGES, read_with(DFILES), HEAD) == []
    assert T.kind_of(DGOOD) == "dashboard" and T.kind_of(GOOD) == "space"


def test_dashboard_rules_block():
    files = dict(DFILES)
    del files["sources/sales.yml"]
    assert any("no source card" in v for v in PC.evaluate(DCHANGES, read_with(files), HEAD))
    evil = copy.deepcopy(DGOOD)
    evil["charts"][0]["sql"] = "SELECT * FROM workspace.factory_prod.sales"
    req = copy.deepcopy(DREQ)
    req["dashboard"] = evil
    files = dict(DFILES)
    files["dashboards/sales_stock.yml"] = yaml.safe_dump(evil)
    files["requests/req-20261230-sales_stock.yml"] = yaml.safe_dump(req)
    assert PC.evaluate(DCHANGES, read_with(files), HEAD)
    both = copy.deepcopy(DREQ)
    both["space"] = GOOD
    files = dict(DFILES)
    files["requests/req-20261230-sales_stock.yml"] = yaml.safe_dump(both)
    assert PC.evaluate(DCHANGES, read_with(files), HEAD)
    r = copy.deepcopy(DREQ)
    r["status"] = "draft"
    with pytest.raises(C.Refused):
        C.plan_files(r)


def test_dashboard_comments():
    assert "Dashboard" in T.comment_text(DGOOD, "abcdef1234", 1, "passed", "ok")
    assert "Dashboard" in P.comment_text(DGOOD, "req-20261230-sales_stock", "abcdef1234", 2, "passed", "ok", "someone")


def test_document_must_cite_the_card_title_and_the_request_id():
    assert any("card title" in v for v in PC.evaluate(CHANGES, read_with(dict(FILES, **{"docs/requests/req-20261230-sales_stock.md": "req-20261230-sales_stock soltanto"})), HEAD))
    assert any("request id" in v for v in PC.evaluate(CHANGES, read_with(dict(FILES, **{"docs/requests/req-20261230-sales_stock.md": GOOD["title"]})), HEAD))
    assert PC.evaluate(DCHANGES[:2], read_with(DFILES), HEAD), "a dashboard PR without its document fails"
    assert PC.evaluate(DCHANGES[:2], read_with(DFILES), HEAD, require_doc=False) == []
