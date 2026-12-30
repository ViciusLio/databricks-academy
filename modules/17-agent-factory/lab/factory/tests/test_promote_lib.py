import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402
import yaml  # noqa: E402

import change_lib as C  # noqa: E402
import promote_lib as P  # noqa: E402

SOURCE = {
    "name": "orders", "owner": "sales", "description": "d", "rows": 50, "key": "order_id", "contains_personal_data": False,
    "columns": [{"name": "order_id", "type": "int"}, {"name": "city", "type": "string"}],
}
REQ = {"id": "req-20261230-orders", "status": "approved", "requested_by": "a", "created": "t", "source": SOURCE, "approval": {"by": "a", "at": "t"}}
PHRASE = "promuovo req-20261230-orders"
OKC = ["**Test environment run (role 4): PASSED**\n- Commit tested: `abcdef1`; job run id `7`"]


class FakeGH:
    def __init__(self, merged=True, ref="agent/req-20261230-orders", comments=OKC, on_main=True, files=None):
        self.info = {"state": "closed", "merged": merged, "head_ref": ref, "head_sha": "abcdef1234", "base_sha": "b"}
        self._comments, self.on_main = comments, on_main
        self.files = files or [("A", "sources/orders.yml"), ("A", "requests/req-20261230-orders.yml")]
        self.contents = {"sources/orders.yml": yaml.safe_dump(SOURCE), "requests/req-20261230-orders.yml": yaml.safe_dump(REQ)}

    def pr(self, n):
        return self.info

    def pr_files(self, n):
        return self.files

    def file_at(self, path, ref):
        return self.contents[path]

    def exists(self, path):
        return self.on_main

    def comments(self, n):
        return self._comments


def test_everything_in_order_returns_the_card():
    card, rid, sha = P.vet_promotion(FakeGH(), 5, PHRASE)
    assert card == SOURCE and rid == "req-20261230-orders" and sha == "abcdef1234"


@pytest.mark.parametrize("gh,phrase", [
    (FakeGH(merged=False), PHRASE),                         # not merged yet
    (FakeGH(ref="feature/x"), PHRASE),                      # human branch
    (FakeGH(comments=[]), PHRASE),                          # never tested
    (FakeGH(comments=["**Test environment run (role 4): FAILED**\n`abcdef1`"]), PHRASE),
    (FakeGH(comments=["**Test environment run (role 4): PASSED**\n`1111111`"]), PHRASE),   # tested another commit
    (FakeGH(on_main=False), PHRASE),                        # card not on the default branch
    (FakeGH(), ""),                                         # no human phrase
    (FakeGH(), "promuovo req-x"),                           # wrong phrase
    (FakeGH(), "approvo req-20261230-orders"),              # the FIRST authorization phrase is not the second one
    (FakeGH(files=[("A", "sources/orders.yml"), ("A", "requests/req-20261230-orders.yml"), ("M", "databricks.yml")]), PHRASE),
])
def test_every_missing_condition_blocks_promotion(gh, phrase):
    with pytest.raises(C.Refused):
        P.vet_promotion(gh, 5, phrase)


def test_comment_mentions_prod_only_and_identity():
    t = P.comment_text(SOURCE, "req-20261230-orders", "abcdef1234", 9, "passed", "ok", "someone")
    assert "PROMOTED" in t and "prod schema only" in t and "someone" in t
