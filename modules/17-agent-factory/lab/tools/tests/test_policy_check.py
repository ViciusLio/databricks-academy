import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from policy_check import check_diff, check_paths  # noqa: E402


def test_code_and_tests_are_allowed():
    assert check_paths(["agent_project/agent.py", "agent_project/tests/test_agent.py", "agent_project/eval_dataset.jsonl"]) == []


def test_workflows_and_policy_are_forbidden():
    bad = check_paths([".github/workflows/deploy.yml", "AGENTS.md", "CODEOWNERS", "lab/policy/CODEOWNERS.template"])
    assert len(bad) == 4  # the last one is caught by the policy/ folder glob


def test_policy_folder_is_forbidden():
    assert check_paths(["lab/policy/AGENTS.template.md"]) != []


def test_windows_separators():
    assert check_paths([".github\\workflows\\x.yml"]) != []


def test_risky_added_lines():
    diff = "+++ b/resources/job.yml\n+  permissions:\n+  run_as:\n+    service_principal_name: x\n-  level: CAN_VIEW\n+  name: ok\n"
    assert len(check_diff(diff)) == 3


def test_plain_change_passes():
    assert check_diff("+++ b/x.py\n+print('hi')\n") == []
