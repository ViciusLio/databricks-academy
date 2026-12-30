"""Role 4 (test), pure logic. The App starts the test job; this code decides WHETHER it may run and how the result is worded.

Before any compute is spent the pull request is vetted again with the same rules as role 3 (tools/policy_check.evaluate),
read from GitHub at the PR head. Only an open pull request from an `agent/` branch that passes can start a test run.
"""

import base64
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from change_lib import BRANCH_PREFIX, Refused  # noqa: E402
from policy_check import evaluate  # noqa: E402


def vet_pr(gh, number):
    """Return (card, head_sha) if the PR may be tested, else raise Refused with the reasons."""
    info = gh.pr(number)
    if info["state"] != "open" or info["merged"]:
        raise Refused("la pull request non è aperta")
    if not info["head_ref"].startswith(BRANCH_PREFIX):
        raise Refused("questo ruolo testa solo pull request degli agenti")
    changes = gh.pr_files(number)
    violations = evaluate(changes, lambda path: gh.file_at(path, info["head_sha"]), info["head_ref"])
    if violations:
        raise Refused("controllo delle regole fallito: " + "; ".join(violations))
    source_path = next(p for _, p in changes if p.startswith(("sources/", "spaces/", "dashboards/")))
    return yaml.safe_load(gh.file_at(source_path, info["head_sha"])), info["head_sha"]


def kind_of(card) -> str:
    """'dashboard' for a dashboard card, 'space' for a Genie space card, 'table' for a source card."""
    if isinstance(card, dict) and "tables" in card:
        if "charts" in card:
            return "dashboard"
        if "questions" in card:
            return "space"
    return "table"


def card_param(card) -> str:
    return base64.b64encode(json.dumps(card, sort_keys=True).encode("utf-8")).decode("ascii")


def verdict(life_cycle_state, result_state):
    """('running'|'passed'|'failed', text)."""
    if life_cycle_state not in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):
        return "running", f"state {life_cycle_state}"
    if life_cycle_state == "TERMINATED" and result_state == "SUCCESS":
        return "passed", "job finished SUCCESS (the job itself fails if the row count or the key is wrong)"
    return "failed", f"job ended {life_cycle_state} / {result_state}"


def what_line(card):
    if kind_of(card) == "dashboard":
        return f"- Dashboard `{card['name']}` on tables {', '.join('`'+t+'`' for t in card['tables'])}: its 3 queries were run, it was built and published in the test schema\n"
    if kind_of(card) == "space":
        return f"- Genie space `{card['name']}` on tables {', '.join('`'+t+'`' for t in card['tables'])}: created in the test schema, its 3 example queries were run\n"
    return f"- Table `{card['name']}`, {card['rows']} synthetic rows, key `{card['key']}`\n"


def comment_text(card, head_sha, run_id, status, detail, run_url=None):
    icon = {"passed": "PASSED", "failed": "FAILED"}.get(status, status.upper())
    return (
        f"**Test environment run (role 4): {icon}**\n\n"
        + what_line(card) +
        f"- Commit tested: `{head_sha[:7]}`; job run id `{run_id}`\n- Result: {detail}\n"
        + (f"- Run: {run_url}\n" if run_url else "")
        + "\nThe test target only. Nothing was done in production. A human decides the merge."
    )
