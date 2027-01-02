"""The App routes with a fake GitHub and a fake model: no network. Skipped when fastapi is not installed."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402

pytest.importorskip("fastapi")
pytest.importorskip("uvicorn")
from fastapi.testclient import TestClient  # noqa: E402

import catalog_cases as K  # noqa: E402
import catalog_lib as CL  # noqa: E402
import doc_lib as DOC  # noqa: E402
import main as M  # noqa: E402

REQ = {"id": "req-20261230-orders", "status": "approved", "requested_by": "a@x.it", "created": "2026-12-30T10:00:00Z", "business_request": "ordini",
       "source": {"name": "orders", "title": "Ordini", "owner": "o", "description": "d", "rows": 5, "key": "id", "contains_personal_data": False,
                  "columns": [{"name": "id", "type": "int"}]}, "approval": {"by": "a@x.it", "at": "t"}}


class FakeGH:
    def __init__(self, ref="agent/req-20261230-orders", files=None):
        self.ref, self.files = ref, files if files is not None else [("A", "docs/requests/req-20261230-orders.md")]
        self.writes = []

    def catalog(self):
        return CL.build_index(K.real_cards())

    def source_cards(self):
        return {c["name"]: c for c in K.real_cards()["table"].values()}

    def pr(self, n):
        if n == 404:
            raise RuntimeError("boom")
        return {"state": "open", "merged": False, "head_ref": self.ref, "head_sha": "abcdef1234", "base_sha": "b"}

    def pr_files(self, n):
        return self.files

    def file_at(self, path, ref):
        assert ref == "abcdef1234"
        return DOC.render(REQ)

    def comments(self, n):
        return ["**Test environment run (role 4): PASSED**\n`abcdef1`"]

    def rules_state(self, sha):
        return "success"

    def comment(self, *a):
        self.writes.append(a)

    def put_file(self, *a):
        self.writes.append(a)


@pytest.fixture()
def client(monkeypatch):
    gh = FakeGH()
    monkeypatch.setattr(M, "github", lambda: gh)
    monkeypatch.setattr(M, "ask_model", lambda text, system=None, max_tokens=400: "{}")
    M.SESSIONS.clear()
    c = TestClient(M.app)
    c.gh = gh
    return c


def test_story_composes_the_document_live_and_writes_nothing(client):
    r = client.get("/doc/7")
    assert r.status_code == 200
    t = r.json()["markdown"]
    assert "req-20261230-orders" in t and "Controllo delle regole: superato" in t and "Test environment run (role 4): PASSED" in t
    assert client.gh.writes == []


def test_story_refuses_human_prs_and_old_prs_without_a_document(monkeypatch):
    for gh in (FakeGH(ref="feature/x"), FakeGH(files=[("A", "sources/orders.yml")])):
        monkeypatch.setattr(M, "github", lambda gh=gh: gh)
        assert TestClient(M.app).get("/doc/7").status_code == 404


def test_story_github_failure_is_not_a_bare_500(client):
    assert client.get("/doc/404").status_code == 502


def test_intake_start_reports_a_similar_card_and_riusa_closes(client):
    r = client.post("/intake/start", json={"text": "una tabella delle vendite del negozio"}).json()
    assert r["status"] == "similar" and r["similar"]["name"] == "sales"
    r2 = client.post("/intake/answer", json={"session": r["session"], "value": "riusa"}).json()
    assert r2["status"] == "closed" and "request" not in r2


def test_new_request_keeps_the_words_and_catalog_outage_is_reported(client, monkeypatch):
    r = client.post("/intake/start", json={"text": "una tabella dei negozi con indirizzo"}).json()
    assert r["status"] == "collecting" and "similar" not in r
    assert M.SESSIONS[r["session"]]["business_request"] == "una tabella dei negozi con indirizzo"

    def down():
        raise RuntimeError("github down")

    monkeypatch.setattr(client.gh, "catalog", down)
    r = client.post("/intake/start", json={"text": "una tabella delle vendite del negozio"}).json()
    assert r["status"] == "collecting" and r["catalog_unavailable"] is True


def test_page_has_the_new_pieces():
    p = M.PAGE
    assert "Documento" in p and "openStory" in p and "riusa" in p.lower() and "id=story" in p
