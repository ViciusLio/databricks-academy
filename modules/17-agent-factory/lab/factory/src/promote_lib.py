"""Role 5 (promotion), pure logic. The App starts the production job; this code decides WHETHER it may.

All of these must hold, checked from GitHub at the moment of the request (not from memory):
 1. the pull request is MERGED (the human merge is authorization 2) and came from an `agent/` branch;
 2. the PR still passes the role-3 rules, read at its head commit, and the card is now on the default branch;
 3. role 4 left a PASSED comment for the SAME head commit (the change was tested in the test environment);
 4. a human typed the exact phrase `promuovo <request id>` (the second typed authorization, after the merge).
The production job itself runs as a dedicated service principal that has rights on the prod schema only.
"""

import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from change_lib import BRANCH_PREFIX, Refused  # noqa: E402
from policy_check import evaluate  # noqa: E402

PASSED_MARK = "Test environment run (role 4): PASSED"


def promotion_phrase(request_id: str) -> str:
    return f"promuovo {request_id}"


def tested_ok(comments, head_sha) -> bool:
    return any(PASSED_MARK in c and f"`{head_sha[:7]}`" in c for c in comments)


def vet_promotion(gh, number, phrase):
    """Return (card, request_id, head_sha) or raise Refused with the reason."""
    info = gh.pr(number)
    if not info["merged"]:
        raise Refused("la pull request non è stata unita: prima deve unirla una persona su GitHub")
    if not info["head_ref"].startswith(BRANCH_PREFIX):
        raise Refused("questo ruolo promuove solo pull request degli agenti")
    changes = gh.pr_files(number)
    violations = evaluate(changes, lambda path: gh.file_at(path, info["head_sha"]), info["head_ref"], require_doc=False)  # merged before the documentation rule: no document is tolerated, a present one is checked
    if violations:
        raise Refused("controllo delle regole fallito: " + "; ".join(violations))
    source_path = next(p for _, p in changes if p.startswith(("sources/", "spaces/", "dashboards/")))
    request_id = next(p for _, p in changes if p.startswith("requests/"))[len("requests/"):-len(".yml")]
    if not gh.exists(source_path):
        raise Refused("la scheda non è sul ramo principale")
    if not tested_ok(gh.comments(number), info["head_sha"]):
        raise Refused("nessun test PASSED per questo commit: prima esegui il test")
    if phrase.strip() != promotion_phrase(request_id):
        raise Refused(f"scrivi esattamente: {promotion_phrase(request_id)}")
    card = yaml.safe_load(gh.file_at(source_path, info["head_sha"]))
    return card, request_id, info["head_sha"]


def what(card, request_id, head_sha):
    if "charts" in card and "tables" in card:
        return f"- Dashboard `{card['name']}` on tables {', '.join('`'+t+'`' for t in card['tables'])}, request `{request_id}`, commit `{head_sha[:7]}`\n"
    if "questions" in card and "tables" in card:
        return f"- Genie space `{card['name']}` on tables {', '.join('`'+t+'`' for t in card['tables'])}, request `{request_id}`, commit `{head_sha[:7]}`\n"
    return f"- Table `{card['name']}` ({card['rows']} synthetic rows), request `{request_id}`, commit `{head_sha[:7]}`\n"


def comment_text(card, request_id, head_sha, run_id, status, detail, promoted_by, run_url=None):
    icon = {"passed": "PROMOTED to production", "failed": "PROMOTION FAILED"}.get(status, status.upper())
    return (
        f"**Production run (role 5): {icon}**\n\n"
        + what(card, request_id, head_sha)
        + f"- Authorized by: {promoted_by} (typed phrase after the merge); job run id `{run_id}`\n- Result: {detail}\n"
        + (f"- Run: {run_url}\n" if run_url else "")
        + "\nThe job ran as the dedicated production service principal, in the prod schema only."
    )
