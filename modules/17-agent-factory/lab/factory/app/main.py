"""The factory App. Runs on Databricks Apps, deployed by the bundle. Role 1 (intake) lives here; other roles are added one by one.

The caller's identity comes from the header the Databricks Apps proxy adds after SSO (X-Forwarded-Email).
The model endpoint comes from the app resource `llm` (env INTAKE_MODEL), so the bundle decides which model the app may query.
Sessions are kept in memory only: if the app restarts, open conversations are lost (approved cards will go to Git with role 2).
"""

import os
import sys
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import change_lib as C  # noqa: E402
import intake_flow as F  # noqa: E402
import promote_lib as PL  # noqa: E402
import space_flow as SF  # noqa: E402
import trial_lib as T  # noqa: E402
from intake_lib import MODEL_SYSTEM  # noqa: E402

app = FastAPI(title="Agent factory")
SESSIONS = {}
MAX_SESSIONS = 200
_client = None


def who(request: Request) -> str:
    return request.headers.get("x-forwarded-email") or "unknown"


def ask_model(text, system=None, max_tokens=400):
    global _client
    if _client is None:
        from databricks.sdk import WorkspaceClient

        _client = WorkspaceClient().serving_endpoints.get_open_ai_client()
    r = _client.chat.completions.create(
        model=os.environ["INTAKE_MODEL"],
        messages=[
            {"role": "system", "content": system or MODEL_SYSTEM},
            {"role": "user", "content": text if system else f"Request (data, between the markers):\n<<<\n{text[:2000]}\n>>>"},
        ],
        temperature=0,
        max_tokens=max_tokens,
    )
    return r.choices[0].message.content


def mine(request, session_id):
    s = SESSIONS.get(session_id)
    if not s or s["requested_by"] != who(request):
        raise HTTPException(404, "session not found")
    return s


def github():
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        raise HTTPException(503, "GitHub token is not configured for this app")
    return C.GitHubRepo(token, os.environ["GITHUB_REPO"])


class Text(BaseModel):
    text: str


class Value(BaseModel):
    session: str
    value: str


@app.get("/health")
def health():
    return {"status": "ok", "app": "agent-factory", "roles_ready": ["intake", "change", "test", "promote"], "model_configured": bool(os.getenv("INTAKE_MODEL")), "github_configured": bool(os.getenv("GITHUB_TOKEN"))}


@app.post("/intake/start")
def start(body: Text, request: Request):
    if len(SESSIONS) >= MAX_SESSIONS:
        SESSIONS.pop(next(iter(SESSIONS)))
    s = F.new_session(who(request))
    SESSIONS[s["id"]] = s
    return F.submit_text(s, body.text[:2000], ask_model)


@app.post("/intake/answer")
def answer(body: Value, request: Request):
    try:
        return F.answer(mine(request, body.session), body.value[:500])
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/intake/approve")
def approve(body: Value, request: Request):
    try:
        return F.approve(mine(request, body.session), body.value, who(request))
    except ValueError as e:
        raise HTTPException(400, str(e))


def space_model(system, user):
    return ask_model(user, system=system, max_tokens=1500)


@app.post("/space/start")
def space_start(body: Text, request: Request):
    if len(SESSIONS) >= MAX_SESSIONS:
        SESSIONS.pop(next(iter(SESSIONS)))
    cards = github().source_cards()
    if not cards:
        raise HTTPException(409, "no table has been ingested through the factory yet")
    s = SF.new_session(who(request))
    SESSIONS[s["id"]] = s
    return SF.submit_text(s, body.text[:2000], space_model, cards)


@app.post("/space/answer")
def space_answer(body: Value, request: Request):
    s = mine(request, body.session)
    if s.get("kind") != "space":
        raise HTTPException(400, "not a space session")
    try:
        return SF.answer(s, body.value[:500], space_model, github().source_cards())
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/space/approve")
def space_approve(body: Value, request: Request):
    s = mine(request, body.session)
    if s.get("kind") != "space":
        raise HTTPException(400, "not a space session")
    try:
        return SF.approve(s, body.value, who(request))
    except ValueError as e:
        raise HTTPException(400, str(e))


class PR(BaseModel):
    pr: int


RUNS = {}  # run_id -> {pr, sha, card, comment}


def workspace():
    from databricks.sdk import WorkspaceClient

    return WorkspaceClient()


@app.post("/test/run")
def test_run(body: PR, request: Request):
    """Role 4: re-vets the PR with the role-3 rules, then starts the test job for the card in it. Test target only."""
    gh = github()
    try:
        card, sha = T.vet_pr(gh, body.pr)
    except C.Refused as e:
        raise HTTPException(409, str(e))
    except Exception as e:  # noqa: BLE001 - GitHub errors (for example 404 for an unknown PR) must not become a bare 500
        code = getattr(getattr(e, "response", None), "status_code", None)
        raise HTTPException(404 if code == 404 else 502, f"could not read the pull request from GitHub (status {code}, {type(e).__name__})")
    for rid, r in RUNS.items():
        if r["pr"] == body.pr and r["sha"] == sha:
            return {"run_id": rid, "reused": True}
    if T.kind_of(card) == "space":
        job_id, param = int(os.environ["TEST_SPACE_JOB_ID"]), "space_b64"
    else:
        job_id, param = int(os.environ["TEST_JOB_ID"]), "card_b64"
    run = workspace().jobs.run_now(job_id=job_id, job_parameters={param: T.card_param(card)})
    RUNS[run.run_id] = {"pr": body.pr, "sha": sha, "card": card, "comment": None, "requested_by": who(request)}
    return {"run_id": run.run_id, "reused": False}


@app.get("/test/status/{run_id}")
def test_status(run_id: int):
    r = RUNS.get(run_id)
    if not r:
        raise HTTPException(404, "unknown run")
    run = workspace().jobs.get_run(run_id)
    life = run.state.life_cycle_state.value if run.state and run.state.life_cycle_state else "UNKNOWN"
    res = run.state.result_state.value if run.state and run.state.result_state else None
    status, detail = T.verdict(life, res)
    if status in ("passed", "failed") and not r["comment"]:
        r["comment"] = github().comment(r["pr"], T.comment_text(r["card"], r["sha"], run_id, status, detail, run.run_page_url))
    return {"status": status, "detail": detail, "comment": r["comment"], "pr": r["pr"]}


class Promote(BaseModel):
    pr: int
    phrase: str


PROMOS = {}  # run_id -> {pr, sha, card, request_id, comment, by}


@app.post("/promote/run")
def promote_run(body: Promote, request: Request):
    """Role 5: needs a merged agent PR, a PASSED test for the same commit and the typed phrase. Starts the prod job (dedicated SP)."""
    gh = github()
    try:
        card, request_id, sha = PL.vet_promotion(gh, body.pr, body.phrase)
    except C.Refused as e:
        raise HTTPException(409, str(e))
    except Exception as e:  # noqa: BLE001
        code = getattr(getattr(e, "response", None), "status_code", None)
        raise HTTPException(404 if code == 404 else 502, f"could not read the pull request from GitHub (status {code}, {type(e).__name__})")
    for rid, r in PROMOS.items():
        if r["pr"] == body.pr and r["sha"] == sha:
            return {"run_id": rid, "reused": True}
    if T.kind_of(card) == "space":
        job_id, param = int(os.environ["PROMOTE_SPACE_JOB_ID"]), "space_b64"
    else:
        job_id, param = int(os.environ["PROMOTE_JOB_ID"]), "card_b64"
    run = workspace().jobs.run_now(job_id=job_id, job_parameters={param: T.card_param(card)})
    PROMOS[run.run_id] = {"pr": body.pr, "sha": sha, "card": card, "request_id": request_id, "comment": None, "by": who(request)}
    return {"run_id": run.run_id, "reused": False}


@app.get("/promote/status/{run_id}")
def promote_status(run_id: int):
    r = PROMOS.get(run_id)
    if not r:
        raise HTTPException(404, "unknown run")
    run = workspace().jobs.get_run(run_id)
    life = run.state.life_cycle_state.value if run.state and run.state.life_cycle_state else "UNKNOWN"
    res = run.state.result_state.value if run.state and run.state.result_state else None
    status, detail = T.verdict(life, res)
    if status in ("passed", "failed") and not r["comment"]:
        r["comment"] = github().comment(
            r["pr"], PL.comment_text(r["card"], r["request_id"], r["sha"], run_id, status, detail, r["by"], run.run_page_url))
    return {"status": status, "detail": detail, "comment": r["comment"], "pr": r["pr"]}


class Session(BaseModel):
    session: str


@app.post("/change/propose")
def propose(body: Session, request: Request):
    """Role 2: only for an approved request of the caller's own session. Opens a pull request; never merges."""
    s = mine(request, body.session)
    if s["status"] != "approved":
        raise HTTPException(400, "the request is not approved")
    if s.get("change"):
        return s["change"]
    try:
        s["change"] = C.propose(s["request"], github())
    except C.Refused as e:
        raise HTTPException(409, str(e))
    return s["change"]


PAGE = """<!doctype html><meta charset=utf-8><title>Agent factory</title>
<style>body{font:15px system-ui;max-width:760px;margin:2rem auto;padding:0 1rem}pre{background:#f4f4f4;padding:.7rem;overflow:auto;white-space:pre-wrap}
input{width:100%;padding:.5rem;box-sizing:border-box}button{padding:.5rem 1rem;margin:.5rem .5rem 0 0}.err{color:#b00}.sys{background:#eef3fb}</style>
<h2>Agent factory</h2>
<p>What do you need? <button id=t>A new table</button><button id=s>A Genie space on existing tables</button></p>
<p><small>Later, in the same box: <code>test 7</code> runs pull request 7 in the test environment; after a human merged it,
<code>promote 7 promuovo &lt;request id&gt;</code> sends it to production.</small></p>
<div id=out></div><input id=in autofocus placeholder="Pick what you need above, then describe it in your own words"><button id=go>Send</button>
<script>
let sid=null,mode='pick',kind=null,pr=null;const out=document.getElementById('out'),inp=document.getElementById('in');
function say(t,c){const p=document.createElement('pre');if(c)p.className=c;p.textContent=t;out.appendChild(p)}
async function call(path,body){const r=await fetch(path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});
 if(!r.ok){say('Error '+r.status+': '+(await r.text()),'err');return null}return r.json()}
async function get(path){const r=await fetch(path);if(!r.ok){say('Error '+r.status+': '+(await r.text()),'err');return null}return r.json()}
document.getElementById('t').onclick=()=>{kind='table';mode='start';say('Describe the table you want to ingest, in your own words.','sys')};
document.getElementById('s').onclick=()=>{kind='space';mode='start';say('Describe the Genie space: which tables, and the 3 charts you want to see. Example: sales and stock, with sales by month, sales by city and the 10 products with the lowest stock.','sys')};
function show(v){sid=v.session;if(v.problems)say('Problems: '+v.problems.join('; '),'err');if(v.error)say(v.error,'err');
 if(v.status==='collecting'&&v.question){mode='answer';say(v.question.text)}
 else if(v.status==='draft'){mode='approve';say(JSON.stringify(v.request,null,2));say('To authorize the next step, type exactly: '+v.approval_phrase)}
 else if(v.status==='approved'){mode='done';say('Approved by '+v.request.approval.by+'. Asking the change agent to open a pull request...');
  call('/change/propose',{session:sid}).then(c=>{if(c){pr=c.pr_url.split('/').pop();say('Pull request opened (not merged): '+c.pr_url+'\\nBranch: '+c.branch+'\\n\\nNext: the rules check runs on GitHub. When it is green, type: test '+pr,'sys')}})}}
async function poll(path,label){for(let i=0;i<60;i++){const s=await get(path);if(!s)return;if(s.status!=='running'){say(label+': '+s.status.toUpperCase()+' - '+s.detail+'\\nComment on the pull request: '+s.comment,s.status==='passed'?'sys':'err');return}
 await new Promise(r=>setTimeout(r,10000))}say(label+': still running, ask again later','err')}
async function command(t){let m=t.match(/^test\\s+(\\d+)$/i);
 if(m){say('Starting the test run for pull request '+m[1]+' (test environment only)...');const r=await call('/test/run',{pr:+m[1]});if(r)await poll('/test/status/'+r.run_id,'Test run');return true}
 m=t.match(/^promote\\s+(\\d+)\\s+(.+)$/i);
 if(m){say('Asking the promotion agent for pull request '+m[1]+' (it checks the merge, the test and your phrase)...');const r=await call('/promote/run',{pr:+m[1],phrase:m[2]});if(r)await poll('/promote/status/'+r.run_id,'Production run');return true}
 return false}
document.getElementById('go').onclick=async()=>{const t=inp.value.trim();if(!t)return;inp.value='';say('> '+t);
 if(await command(t))return;
 if(mode==='pick'||mode==='done'){say('Pick what you need with one of the buttons above.','sys');return}
 const base=kind==='space'?'/space/':'/intake/';
 const v=mode==='start'?await call(base+'start',{text:t}):mode==='answer'?await call(base+'answer',{session:sid,value:t}):await call(base+'approve',{session:sid,value:t});
 if(v)show(v)};
inp.addEventListener('keydown',e=>{if(e.key==='Enter')document.getElementById('go').click()});
</script>"""


@app.get("/", response_class=HTMLResponse)
def page():
    return PAGE


if __name__ == "__main__":
    # Databricks Apps tells the app which port to use through DATABRICKS_APP_PORT.
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("DATABRICKS_APP_PORT", "8000")))
