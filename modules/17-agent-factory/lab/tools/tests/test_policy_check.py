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


def test_policy_folder_at_the_repository_root_is_forbidden():
    # the layout the README tells the learner to create: `**/policy/*` alone does not match a root `policy/`
    assert check_paths(["policy/AGENTS.template.md"]) != []


def test_the_check_and_the_bundle_root_are_forbidden():
    # an agent must not weaken the check, or change run_as and permissions, in the same PR
    bad = check_paths(["tools/policy_check.py", "tools/tests/test_policy_check.py", "databricks.yml", "lab/databricks.yml"])
    assert len(bad) == 4


def test_risky_lines_only_count_in_yaml_files():
    diff = "+++ b/README.md\n+  permissions: are described here\n+++ b/resources/job.yml\n+  run_as:\n"
    bad = check_diff(diff)
    assert len(bad) == 1 and "resources/job.yml" in bad[0]


def test_the_workflow_really_passes_the_diff():
    # the line rules only run with --diff; a workflow that forgets it silently turns them off
    wf = (Path(__file__).resolve().parents[2] / "ci" / "pr-validate.yml").read_text(encoding="utf-8")
    assert "policy_check.py --diff" in wf
