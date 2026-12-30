import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import status_lib as S  # noqa: E402

OPEN = {"state": "open", "merged": False, "head_sha": "abcdef1234"}
MERGED = {"state": "closed", "merged": True, "head_sha": "abcdef1234"}
OK = ["**Test environment run (role 4): PASSED**\n`abcdef1`"]


@pytest.mark.parametrize("pr,rules,comments,stage,action", [
    (OPEN, None, [], "rules_pending", None),
    (OPEN, "failure", [], "rules_failed", "open"),
    (OPEN, "success", [], "ready_to_test", "test"),
    (OPEN, "success", OK, "tested", "open"),
    (OPEN, "success", ["**Test environment run (role 4): FAILED**\n`abcdef1`"], "test_failed", "test"),
    (OPEN, "success", ["**Test environment run (role 4): PASSED**\n`1111111`"], "ready_to_test", "test"),   # another commit
    (MERGED, "success", OK, "merged", "promote"),
    (MERGED, "success", [], "merged_untested", None),
    (MERGED, "success", OK + ["**Production run (role 5): PROMOTED to production**"], "promoted", None),
    ({"state": "closed", "merged": False, "head_sha": "abcdef1234"}, None, [], "closed", None),
])
def test_stage(pr, rules, comments, stage, action):
    r = S.stage(pr, rules, comments)
    assert r["stage"] == stage and r["action"] == action and r["label"]


def test_kind_of_title():
    assert S.kind_of_title("Create dashboard x (req-1)") == "dashboard"
    assert S.kind_of_title("Create Genie space x (req-1)") == "space"
    assert S.kind_of_title("Ingest new table x (req-1)") == "table"
