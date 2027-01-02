"""Role 2 (change): turn an APPROVED request into a branch and a pull request. Pure logic plus an injected GitHub client.

What this code refuses, whatever the model or the caller says:
- a request that is not approved (status and approval block must be present);
- any file outside card folders, requests/<id>.yml and docs/requests/<id>.md (path allow-list, checked before ANY write);
- a table that already has a source card (no silent overwrite);
- a card that fails the same check_card the ingestion job uses.
It never merges and never touches workflows, bundle files or the rules.
"""

import re

import yaml

from sources_lib import check_card
from dashboard_lib import check_dashboard
from space_lib import check_space
from doc_lib import render as render_doc, doc_path
import catalog_lib as CL

BRANCH_PREFIX = "agent/"
ALLOWED = (re.compile(r"^sources/[a-z][a-z0-9_]{0,40}\.yml$"), re.compile(r"^spaces/[a-z][a-z0-9_]{0,40}\.yml$"), re.compile(r"^dashboards/[a-z][a-z0-9_]{0,40}\.yml$"), re.compile(r"^requests/req-\d{8}-[a-z][a-z0-9_]{0,40}\.yml$"),
           re.compile(r"^docs/requests/req-\d{8}-[a-z][a-z0-9_]{0,40}\.md$"))


class Refused(Exception):
    pass


def path_allowed(path: str) -> bool:
    return any(p.match(path) for p in ALLOWED)


def plan_files(request: dict) -> dict:
    """Return {path: text} for the change, or raise Refused. No network. A request carries either a `source` (new table)
    or a `space` (new Genie space), never both."""
    if not isinstance(request, dict) or request.get("status") != "approved" or not (request.get("approval") or {}).get("by"):
        raise Refused("the request is not approved")
    kinds = [k for k in ("source", "space", "dashboard") if k in request]
    if len(kinds) != 1:
        raise Refused("a request must carry exactly one of: source, space, dashboard")
    kind = kinds[0]
    folder = {"source": "sources", "space": "spaces", "dashboard": "dashboards"}[kind]
    card = request[kind]
    problems = {"source": check_card, "space": check_space, "dashboard": check_dashboard}[kind](card)
    if problems:
        raise Refused(f"{kind} card is not valid: {problems}")
    rid = request.get("id", "")
    if rid != f"req-{rid[4:12]}-{card['name']}":
        raise Refused("request id does not match the card name")
    files = {
        f"{folder}/{card['name']}.yml": yaml.safe_dump(card, sort_keys=False, allow_unicode=True),
        f"requests/{rid}.yml": yaml.safe_dump(request, sort_keys=False, allow_unicode=True),
        doc_path(rid): render_doc(request),
    }
    for path in files:
        if not path_allowed(path):
            raise Refused(f"path not allowed: {path}")
    return files


def pr_body(request: dict) -> str:
    head = (
        f"Change proposed by the factory agent (role 2) for request `{request['id']}`.\n\n"
        f"- Requested by: {request['requested_by']}\n- Approved by: {request['approval']['by']} at {request['approval']['at']}\n"
    )
    if "dashboard" in request:
        db = request["dashboard"]
        return (
            head + f"- New dashboard: `{db['name']}` \"{db['title']}\" on tables {', '.join('`'+t+'`' for t in db['tables'])}, with 3 charts\n\n"
            "Files: one dashboard card, the approved request card and the request document (docs/requests). Nothing else is touched.\n"
            "The agent does not merge. Next: rules check, test run (runs the 3 queries, builds and publishes the dashboard in the test schema), "
            "then a human approves and merges."
        )
    if "space" in request:
        sp = request["space"]
        return (
            head + f"- New Genie space: `{sp['name']}` \"{sp['title']}\" on tables {', '.join('`'+t+'`' for t in sp['tables'])}, with 3 example questions\n\n"
            "Files: one space card, the approved request card and the request document (docs/requests). Nothing else is touched.\n"
            "The agent does not merge. Next: rules check, test run (creates the space in the test schema and runs the 3 queries), "
            "then a human approves and merges."
        )
    s = request["source"]
    return (
        head + f"- New table: `{s['name']}` ({s['rows']} synthetic rows, key `{s['key']}`, personal data: {s['contains_personal_data']})\n\n"
        "Files: one source card, the approved request card and the request document (docs/requests). Nothing else is touched.\n"
        "The agent does not merge. Next: rules check, test run, then a human approves and merges."
    )


def propose(request: dict, gh) -> dict:
    """Create branch, commit the two files, open the PR. `gh` offers: exists(path), default_sha(), create_branch(name, sha),
    put_file(branch, path, text, message), open_pr(branch, title, body). Returns {'branch', 'pr_url'}."""
    files = plan_files(request)
    for path in files:
        if gh.exists(path):
            raise Refused(f"{path} already exists on the main branch")
    branch = BRANCH_PREFIX + request["id"]
    gh.create_branch(branch, gh.default_sha())
    for path, text in files.items():
        gh.put_file(branch, path, text, f"agent: add {path} for {request['id']}")
    what = (f"Ingest new table {request['source']['name']}" if "source" in request
            else f"Create Genie space {request['space']['name']}" if "space" in request else f"Create dashboard {request['dashboard']['name']}")
    url = gh.open_pr(branch, f"{what} ({request['id']})", pr_body(request))
    return {"branch": branch, "pr_url": url}


class GitHubRepo:
    """Minimal GitHub REST client for ONE repository. Needs: Contents and Pull requests read/write on that repo only."""

    def __init__(self, token: str, repo: str, http=None):
        import httpx

        self.repo = repo
        self.http = http or httpx.Client(
            base_url="https://api.github.com",
            headers={"Authorization": f"Bearer {token.strip()}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"},
            timeout=30,
        )
        self._base = None

    def _r(self, method, path, **kw):
        r = self.http.request(method, f"/repos/{self.repo}{path}", **kw)
        return r

    def default_branch(self):
        if self._base is None:
            r = self._r("GET", "")
            r.raise_for_status()
            self._base = r.json()["default_branch"]
        return self._base

    def exists(self, path):
        r = self._r("GET", f"/contents/{path}", params={"ref": self.default_branch()})
        if r.status_code == 404:
            return False
        r.raise_for_status()
        return True

    def default_sha(self):
        r = self._r("GET", f"/git/ref/heads/{self.default_branch()}")
        r.raise_for_status()
        return r.json()["object"]["sha"]

    def create_branch(self, name, sha):
        r = self._r("POST", "/git/refs", json={"ref": f"refs/heads/{name}", "sha": sha})
        r.raise_for_status()

    def put_file(self, branch, path, text, message):
        import base64

        r = self._r("PUT", f"/contents/{path}", json={"message": message, "branch": branch, "content": base64.b64encode(text.encode()).decode()})
        r.raise_for_status()

    def open_pr(self, branch, title, body):
        r = self._r("POST", "/pulls", json={"title": title, "head": branch, "base": self.default_branch(), "body": body})
        r.raise_for_status()
        return r.json()["html_url"]

    # --- used by role 4 (read the PR, comment on it) ---
    def pr(self, number):
        r = self._r("GET", f"/pulls/{int(number)}")
        r.raise_for_status()
        j = r.json()
        return {"state": j["state"], "merged": bool(j.get("merged")), "head_ref": j["head"]["ref"], "head_sha": j["head"]["sha"], "base_sha": j["base"]["sha"]}

    def pr_files(self, number):
        code = {"added": "A", "modified": "M", "removed": "D", "renamed": "R", "changed": "M", "copied": "C"}
        out, page = [], 1
        while True:
            r = self._r("GET", f"/pulls/{int(number)}/files", params={"per_page": 100, "page": page})
            r.raise_for_status()
            batch = r.json()
            out += [(code.get(f["status"], "?"), f["filename"]) for f in batch]
            if len(batch) < 100:
                return out
            page += 1

    def file_at(self, path, ref):
        import base64

        r = self._r("GET", f"/contents/{path}", params={"ref": ref})
        r.raise_for_status()
        return base64.b64decode(r.json()["content"]).decode("utf-8")

    def comment(self, number, text):
        r = self._r("POST", f"/issues/{int(number)}/comments", json={"body": text})
        r.raise_for_status()
        return r.json()["html_url"]

    def comments(self, number):
        out, page = [], 1
        while True:
            r = self._r("GET", f"/issues/{int(number)}/comments", params={"per_page": 100, "page": page})
            r.raise_for_status()
            batch = r.json()
            out += [c["body"] for c in batch]
            if len(batch) < 100:
                return out
            page += 1

    def agent_pulls(self, limit=30):
        """The latest pull requests whose branch starts with the agent prefix: [{number, title, state, merged, head_sha, url}]."""
        r = self._r("GET", "/pulls", params={"state": "all", "per_page": 100, "sort": "created", "direction": "desc"})
        r.raise_for_status()
        out = []
        for j in r.json():
            if j["head"]["ref"].startswith(BRANCH_PREFIX):
                out.append({"number": j["number"], "title": j["title"], "state": j["state"], "merged": bool(j.get("merged_at")),
                            "head_sha": j["head"]["sha"], "url": j["html_url"]})
        return out[:limit]

    def rules_state(self, sha):
        """'success', 'failure' or None (not finished) for the GitHub check named `rules` on this commit."""
        r = self._r("GET", f"/commits/{sha}/check-runs", params={"per_page": 100})
        r.raise_for_status()
        for c in r.json().get("check_runs", []):
            if c["name"] == "rules":
                if c["status"] != "completed":
                    return None
                return "success" if c["conclusion"] == "success" else "failure"
        return None

    def source_cards(self):
        """{table name: card} for every card in sources/ on the default branch (read as data)."""
        import base64

        r = self._r("GET", "/contents/sources", params={"ref": self.default_branch()})
        r.raise_for_status()
        out = {}
        for item in r.json():
            if item["type"] == "file" and item["name"].endswith(".yml"):
                f = self._r("GET", f"/contents/{item['path']}", params={"ref": self.default_branch()})
                f.raise_for_status()
                card = yaml.safe_load(base64.b64decode(f.json()["content"]).decode("utf-8"))
                if isinstance(card, dict) and card.get("name") == item["name"][:-4]:
                    out[card["name"]] = card
        return out

    # --- the catalogue for the "already done?" check (read only, cached a minute) ---
    def catalog(self, max_age=60):
        """Index (catalog_lib) of the cards and the request documents on the default branch. Missing folders are empty."""
        import time

        cached = getattr(self, "_catalog", None)
        if cached and time.time() - cached[0] < max_age:
            return cached[1]
        branch = self.default_branch()
        cards, docs = {k: {} for k in CL.KINDS}, {}
        for kind in CL.KINDS:
            for item in self._list(CL.FOLDER[kind]):
                if item["name"].endswith(".yml"):
                    try:
                        card = yaml.safe_load(self.file_at(item["path"], branch))
                    except Exception:  # noqa: BLE001 - one unreadable card must not block the intake
                        continue
                    if isinstance(card, dict):
                        cards[kind][item["name"]] = card
        for item in self._list("docs/requests"):
            if item["name"].endswith(".md"):
                try:
                    docs[item["path"]] = self.file_at(item["path"], branch)
                except Exception:  # noqa: BLE001
                    continue
        index = CL.build_index(cards, docs)
        for e in index:
            e["url"] = f"https://github.com/{self.repo}/blob/{branch}/{e['path']}"
        self._catalog = (time.time(), index)
        return index

    def _list(self, folder):
        r = self._r("GET", f"/contents/{folder}", params={"ref": self.default_branch()})
        if r.status_code == 404:
            return []
        r.raise_for_status()
        return [i for i in r.json() if i.get("type") == "file"]
