"""Role 3 (rules): decides if a pull request from an agent branch is allowed to continue. No model, no network, no workspace.

Rules for a PR whose head branch starts with `agent/`:
 1. every changed file is ADDED (no edits, no deletions) and its path is on the allow-list (sources/<name>.yml, spaces/<name>.yml, requests/<id>.yml);
 2. exactly three files: one card (source, space or dashboard), one request card and one request document docs/requests/<id>.md,
    which must cite the request id and the card title (`require_doc=False` only for merged pull requests older than the rule);
 3. the request is approved (status + approval.by), its id matches the table name and the branch name;
 4. the source card in the request is the same as the file in sources/ and passes check_card (the job's own check).
PRs from other branches are human PRs: these rules do not apply (branch protection and CODEOWNERS are for them).

In the workflow this file is taken from the BASE branch (not from the PR) and it only reads the PR's files as data.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

NAME_OK = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from change_lib import BRANCH_PREFIX, path_allowed  # noqa: E402
from sources_lib import check_card  # noqa: E402
from dashboard_lib import check_dashboard  # noqa: E402
from doc_lib import check_doc  # noqa: E402
from space_lib import check_space  # noqa: E402


def evaluate(changes, read, head_ref, require_doc=True):
    """changes: list of (status, path); read(path) -> text of the file at the PR head. Returns a list of violations.
    require_doc=False tolerates a pull request without a document (merged before the documentation rule existed)."""
    if not head_ref.startswith(BRANCH_PREFIX):
        return []
    bad = []
    for status, path in changes:
        if status != "A":
            bad.append(f"{path}: only added files are allowed for agent PRs (status {status})")
        if not path_allowed(path):
            bad.append(f"{path}: path is not on the allow-list")
    docs = [p for _, p in changes if p.startswith("docs/")]
    core = [c for c in changes if not c[1].startswith("docs/")]
    bad += _evaluate_core(core, read, head_ref)
    if len(docs) > 1 or (require_doc and not docs):
        bad.append(f"expected exactly one request document under docs/requests/, got {docs}")
    elif docs and not bad:
        bad += _evaluate_doc(docs[0], core, read)
    return bad


def _evaluate_doc(doc, core, read):
    """The document exists, is on its allowed path, cites the request id and the card title."""
    try:
        request_path = next(p for _, p in core if p.startswith("requests/"))
        card_path = next(p for _, p in core if p.startswith(("sources/", "spaces/", "dashboards/")))
        request_id = request_path[len("requests/"):-len(".yml")]
        card = yaml.safe_load(read(card_path))
        title = str(card.get("title") or card.get("name"))
        text = read(doc)
    except Exception as e:  # noqa: BLE001
        return [f"cannot read the document and its card: {type(e).__name__}"]
    return check_doc(text, request_id, title, doc)


def _evaluate_core(changes, read, head_ref):
    bad = []
    if any(p.startswith("spaces/") for _, p in changes):
        return bad + evaluate_space(changes, read, head_ref)
    if any(p.startswith("dashboards/") for _, p in changes):
        return bad + evaluate_dashboard(changes, read, head_ref)
    sources = [p for _, p in changes if p.startswith("sources/")]
    requests_ = [p for _, p in changes if p.startswith("requests/")]
    if len(changes) != 2 or len(sources) != 1 or len(requests_) != 1:
        bad.append(f"expected exactly one source card and one request card, got {[p for _, p in changes]}")
    if bad:
        return bad
    try:
        card = yaml.safe_load(read(sources[0]))
        req = yaml.safe_load(read(requests_[0]))
    except Exception as e:  # noqa: BLE001
        return [f"cannot read the files as YAML: {type(e).__name__}"]
    if not isinstance(req, dict) or not isinstance(card, dict):
        return ["files are not YAML mappings"]
    if req.get("status") != "approved" or not (req.get("approval") or {}).get("by"):
        bad.append("the request is not approved")
    problems = check_card(card)
    if problems:
        bad.append(f"source card is not valid: {problems}")
    name = card.get("name")
    if sources[0] != f"sources/{name}.yml":
        bad.append("source file name does not match the table name")
    if requests_[0] != f"requests/{req.get('id')}.yml" or not str(req.get("id", "")).endswith(f"-{name}"):
        bad.append("request file name or id does not match the table name")
    if head_ref != BRANCH_PREFIX + str(req.get("id")):
        bad.append("branch name does not match the request id")
    if req.get("source") != card:
        bad.append("the source card differs from the one inside the approved request")
    return bad


def _evaluate_folder(changes, read, head_ref, folder, key, check):
    """Shared rules for a PR that adds one card of a table-based kind (Genie space, dashboard) plus its request card."""
    cards = [p for _, p in changes if p.startswith(folder + "/")]
    requests_ = [p for _, p in changes if p.startswith("requests/")]
    if len(changes) != 2 or len(cards) != 1 or len(requests_) != 1:
        return [f"expected exactly one {key} card and one request card, got {[p for _, p in changes]}"]
    try:
        card = yaml.safe_load(read(cards[0]))
        req = yaml.safe_load(read(requests_[0]))
    except Exception as e:  # noqa: BLE001
        return [f"cannot read the files as YAML: {type(e).__name__}"]
    if not isinstance(req, dict) or not isinstance(card, dict):
        return ["files are not YAML mappings"]
    bad = []
    if req.get("status") != "approved" or not (req.get("approval") or {}).get("by"):
        bad.append("the request is not approved")

    def has_source(t):
        try:
            return isinstance(yaml.safe_load(read(f"sources/{t}.yml")), dict)
        except Exception:  # noqa: BLE001
            return False

    known = {t for t in (card.get("tables") or []) if isinstance(t, str) and NAME_OK.match(t) and has_source(t)}
    problems = check(card, known)
    if problems:
        bad.append(f"{key} card is not valid: {problems}")
    name = card.get("name")
    if cards[0] != f"{folder}/{name}.yml":
        bad.append(f"{key} file name does not match the {key} name")
    if requests_[0] != f"requests/{req.get('id')}.yml" or not str(req.get("id", "")).endswith(f"-{name}"):
        bad.append(f"request file name or id does not match the {key} name")
    if head_ref != BRANCH_PREFIX + str(req.get("id")):
        bad.append("branch name does not match the request id")
    others = {"space", "source", "dashboard"} - {key}
    if req.get(key) != card or any(o in req for o in others):
        bad.append(f"the {key} card differs from the one inside the approved request")
    return bad


def evaluate_space(changes, read, head_ref):
    return _evaluate_folder(changes, read, head_ref, "spaces", "space", check_space)


def evaluate_dashboard(changes, read, head_ref):
    return _evaluate_folder(changes, read, head_ref, "dashboards", "dashboard", check_dashboard)


def git_changes(repo, base_sha, head_sha):
    out = subprocess.run(["git", "-C", str(repo), "diff", "--name-status", "--no-renames", f"{base_sha}...{head_sha}"],
                         capture_output=True, text=True, check=True).stdout
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if line.strip()]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pr-dir", required=True, help="checkout of the PR head (read as data)")
    p.add_argument("--base-sha", required=True)
    p.add_argument("--head-sha", required=True)
    p.add_argument("--head-ref", required=True)
    a = p.parse_args()
    pr = Path(a.pr_dir)
    violations = evaluate(git_changes(pr, a.base_sha, a.head_sha), lambda path: (pr / path).read_text(encoding="utf-8"), a.head_ref)
    if violations:
        print("RULES CHECK: FAILED")
        for v in violations:
            print(" -", v)
        sys.exit(1)
    print("RULES CHECK: passed" + ("" if a.head_ref.startswith(BRANCH_PREFIX) else " (human PR: agent rules not applied)"))


if __name__ == "__main__":
    main()
