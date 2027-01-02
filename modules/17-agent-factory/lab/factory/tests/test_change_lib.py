import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402
import yaml  # noqa: E402

import change_lib as C  # noqa: E402

SOURCE = {
    "name": "orders", "owner": "sales", "description": "Synthetic orders", "rows": 50, "key": "order_id",
    "contains_personal_data": False, "columns": [{"name": "order_id", "type": "int"}, {"name": "city", "type": "string"}],
}
REQ = {
    "id": "req-20261230-orders", "status": "approved", "requested_by": "a@x", "created": "2026-12-30T10:00:00Z", "source": SOURCE,
    "approval": {"by": "a@x", "at": "2026-12-30T10:01:00Z"},
}


class FakeGH:
    def __init__(self, existing=()):
        self.existing, self.calls = set(existing), []

    def exists(self, path):
        return path in self.existing

    def default_sha(self):
        return "abc123"

    def create_branch(self, name, sha):
        self.calls.append(("branch", name, sha))

    def put_file(self, branch, path, text, message):
        self.calls.append(("put", branch, path))

    def open_pr(self, branch, title, body):
        self.calls.append(("pr", branch))
        return "https://example.test/pr/1"


def test_happy_path_writes_exactly_three_allowed_files_and_never_merges():
    gh = FakeGH()
    out = C.propose(copy.deepcopy(REQ), gh)
    assert out == {"branch": "agent/req-20261230-orders", "pr_url": "https://example.test/pr/1"}
    puts = [c[2] for c in gh.calls if c[0] == "put"]
    assert puts == ["sources/orders.yml", "requests/req-20261230-orders.yml", "docs/requests/req-20261230-orders.md"]
    assert all(c[0] in ("branch", "put", "pr") for c in gh.calls)


def test_draft_or_unapproved_is_refused_before_any_write():
    for change in ({"status": "draft"}, {"approval": {}}, {"approval": None}):
        req = copy.deepcopy(REQ)
        req.update(change)
        gh = FakeGH()
        with pytest.raises(C.Refused):
            C.propose(req, gh)
        assert gh.calls == []


def test_existing_table_is_not_overwritten():
    gh = FakeGH(existing={"sources/orders.yml"})
    with pytest.raises(C.Refused):
        C.propose(copy.deepcopy(REQ), gh)
    assert gh.calls == []


def test_invalid_card_or_mismatched_id_is_refused():
    bad = copy.deepcopy(REQ)
    bad["source"]["rows"] = 0
    with pytest.raises(C.Refused):
        C.plan_files(bad)
    bad = copy.deepcopy(REQ)
    bad["id"] = "req-20261230-other"
    with pytest.raises(C.Refused):
        C.plan_files(bad)


def test_path_allow_list():
    for ok in ("sources/orders.yml", "requests/req-20261230-orders.yml", "docs/requests/req-20261230-orders.md"):
        assert C.path_allowed(ok)
    for bad in ("databricks.yml", ".github/workflows/x.yml", "sources/../databricks.yml", "sources/a/b.yml", "src/ingest.py",
                "sources/Orders.yml", "requests/x.yml", "docs/requests/x.md", "docs/DESIGN.md", "docs/requests/../x.md", "docs/requests/req-20261230-orders.yml", "tools/policy_check.py", "resources/app.yml"):
        assert not C.path_allowed(bad)


def test_name_with_path_tricks_cannot_pass_the_card_check():
    req = copy.deepcopy(REQ)
    req["source"]["name"] = "../databricks"
    req["id"] = "req-20261230-../databricks"
    with pytest.raises(C.Refused):
        C.plan_files(req)


def test_written_source_file_is_the_card_itself():
    files = C.plan_files(copy.deepcopy(REQ))
    assert yaml.safe_load(files["sources/orders.yml"]) == SOURCE


def test_existing_request_card_is_not_overwritten_either():
    gh = FakeGH(existing={"requests/req-20261230-orders.yml"})
    with pytest.raises(C.Refused):
        C.propose(copy.deepcopy(REQ), gh)
    assert gh.calls == []
