import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402
import yaml  # noqa: E402

import change_lib as C  # noqa: E402
import doc_lib as DOC  # noqa: E402
import trial_lib as T  # noqa: E402

SOURCE = {
    "name": "orders", "owner": "sales", "description": "d", "rows": 50, "key": "order_id", "contains_personal_data": False,
    "columns": [{"name": "order_id", "type": "int"}, {"name": "city", "type": "string"}],
}
REQ = {"id": "req-20261230-orders", "status": "approved", "requested_by": "a", "created": "t", "source": SOURCE, "approval": {"by": "a", "at": "t"}}


class FakeGH:
    def __init__(self, state="open", merged=False, ref="agent/req-20261230-orders", files=None, contents=None):
        self.info = {"state": state, "merged": merged, "head_ref": ref, "head_sha": "abcdef1234", "base_sha": "b"}
        self.files = files or [("A", "sources/orders.yml"), ("A", "requests/req-20261230-orders.yml"), ("A", "docs/requests/req-20261230-orders.md")]
        self.contents = contents or {"sources/orders.yml": yaml.safe_dump(SOURCE), "requests/req-20261230-orders.yml": yaml.safe_dump(REQ),
                                     "docs/requests/req-20261230-orders.md": DOC.render(REQ)}

    def pr(self, n):
        return self.info

    def pr_files(self, n):
        return self.files

    def file_at(self, path, ref):
        assert ref == "abcdef1234"
        return self.contents[path]


def test_good_pr_is_vetted_and_card_returned():
    card, sha = T.vet_pr(FakeGH(), 5)
    assert card == SOURCE and sha == "abcdef1234"


def test_closed_merged_or_human_prs_are_refused():
    for gh in (FakeGH(state="closed"), FakeGH(merged=True), FakeGH(ref="feature/x")):
        with pytest.raises(C.Refused):
            T.vet_pr(gh, 5)


def test_pr_breaking_the_rules_is_refused_before_any_run():
    gh = FakeGH(files=FakeGH().files + [("M", "databricks.yml")])
    with pytest.raises(C.Refused) as e:
        T.vet_pr(gh, 5)
    assert "controllo delle regole fallito" in str(e.value)


def test_card_param_roundtrip():
    assert json.loads(base64.b64decode(T.card_param(SOURCE))) == SOURCE


def test_verdicts():
    assert T.verdict("RUNNING", None)[0] == "running"
    assert T.verdict("TERMINATED", "SUCCESS")[0] == "passed"
    assert T.verdict("TERMINATED", "FAILED")[0] == "failed"
    assert T.verdict("INTERNAL_ERROR", None)[0] == "failed"


def test_comment_says_test_only():
    text = T.comment_text(SOURCE, "abcdef1234", 7, "passed", "ok")
    assert "PASSED" in text and "abcdef1" in text and "Nothing was done in production" in text
