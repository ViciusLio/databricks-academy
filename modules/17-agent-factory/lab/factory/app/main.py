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
import dashboard_flow as DF  # noqa: E402
import doc_lib as DOC  # noqa: E402
import status_lib as ST  # noqa: E402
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
        raise HTTPException(404, "sessione non trovata")
    return s


def github():
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if not token:
        raise HTTPException(503, "il token GitHub non è configurato per questa App")
    return C.GitHubRepo(token, os.environ["GITHUB_REPO"])


class Text(BaseModel):
    text: str


class Value(BaseModel):
    session: str
    value: str


@app.get("/health")
def health():
    return {"status": "ok", "app": "agent-factory", "roles_ready": ["intake", "change", "test", "promote"], "request_kinds": ["table", "space", "dashboard"], "model_configured": bool(os.getenv("INTAKE_MODEL")), "github_configured": bool(os.getenv("GITHUB_TOKEN"))}


def catalog():
    """The index of what already exists (cards and request documents on the default branch). If GitHub cannot be read the check is
    skipped and the answer says so: the intake must not stop because the catalogue is unavailable."""
    try:
        return github().catalog(), False
    except Exception:  # noqa: BLE001
        return [], True


def aux_model(system, user):
    """The model for the opinion on similar cards and the paragraph of the document (system and user text, both data for the model)."""
    return ask_model(user, system=system, max_tokens=700)


def with_note(view, unavailable):
    if unavailable:
        view["catalog_unavailable"] = True
    return view


@app.post("/intake/start")
def start(body: Text, request: Request):
    if len(SESSIONS) >= MAX_SESSIONS:
        SESSIONS.pop(next(iter(SESSIONS)))
    s = F.new_session(who(request))
    SESSIONS[s["id"]] = s
    index, unavailable = catalog()
    return with_note(F.submit_text(s, body.text[:2000], ask_model, index, aux_model), unavailable)


@app.post("/intake/answer")
def answer(body: Value, request: Request):
    try:
        return F.answer(mine(request, body.session), body.value[:500], catalog()[0], aux_model)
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
        raise HTTPException(409, "nessuna tabella è stata ancora caricata con la fabbrica")
    s = SF.new_session(who(request))
    SESSIONS[s["id"]] = s
    index, unavailable = catalog()
    return with_note(SF.submit_text(s, body.text[:2000], space_model, cards, index, aux_model), unavailable)


@app.post("/space/answer")
def space_answer(body: Value, request: Request):
    s = mine(request, body.session)
    if s.get("kind") != "space":
        raise HTTPException(400, "non è una sessione per un agente Genie")
    try:
        return SF.answer(s, body.value[:500], space_model, github().source_cards(), catalog()[0], aux_model)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/space/approve")
def space_approve(body: Value, request: Request):
    s = mine(request, body.session)
    if s.get("kind") != "space":
        raise HTTPException(400, "non è una sessione per un agente Genie")
    try:
        return SF.approve(s, body.value, who(request))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/dashboard/start")
def dashboard_start(body: Text, request: Request):
    if len(SESSIONS) >= MAX_SESSIONS:
        SESSIONS.pop(next(iter(SESSIONS)))
    cards = github().source_cards()
    if not cards:
        raise HTTPException(409, "nessuna tabella è stata ancora caricata con la fabbrica")
    s = DF.new_session(who(request))
    SESSIONS[s["id"]] = s
    index, unavailable = catalog()
    return with_note(DF.submit_text(s, body.text[:2000], space_model, cards, index, aux_model), unavailable)


@app.post("/dashboard/answer")
def dashboard_answer(body: Value, request: Request):
    s = mine(request, body.session)
    if s.get("kind") != "dashboard":
        raise HTTPException(400, "non è una sessione per una dashboard")
    try:
        return DF.answer(s, body.value[:500], space_model, github().source_cards(), catalog()[0], aux_model)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/dashboard/approve")
def dashboard_approve(body: Value, request: Request):
    s = mine(request, body.session)
    if s.get("kind") != "dashboard":
        raise HTTPException(400, "non è una sessione per una dashboard")
    try:
        return DF.approve(s, body.value, who(request))
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/board")
def board():
    """One row per agent pull request, with its stage read from GitHub only (so it survives an App restart)."""
    gh = github()
    rows = []
    for p in gh.agent_pulls():
        try:
            comments = gh.comments(p["number"])
            rules = None if p["merged"] else gh.rules_state(p["head_sha"])
            st = ST.stage(p, rules, comments)
        except Exception as e:  # noqa: BLE001
            st = {"stage": "unknown", "label": f"could not read GitHub ({type(e).__name__})", "action": None}
        req_id = p["title"].rsplit("(", 1)[-1].rstrip(")") if "(" in p["title"] else ""
        rows.append({"pr": p["number"], "title": p["title"], "kind": ST.kind_of_title(p["title"]), "request_id": req_id, "url": p["url"], **st})
    return {"rows": rows}


@app.get("/doc/{pr}")
def story(pr: int):
    """The "Storia" of a request: the document at the head of the pull request plus the realization read live from GitHub (rules check,
    test and production comments). Read only: nothing is written anywhere, and nothing is pushed to the main branch."""
    gh = github()
    try:
        info = gh.pr(pr)
        if not info["head_ref"].startswith(C.BRANCH_PREFIX):
            raise HTTPException(404, "questa non è una pull request della fabbrica")
        path = next((p for _, p in gh.pr_files(pr) if DOC.DOC_RE.match(p)), None)
        if not path:
            raise HTTPException(404, "questa richiesta è più vecchia del documento: non ce n'è uno")
        text = gh.file_at(path, info["head_sha"])
        comments = gh.comments(pr)
        rules = None if info["merged"] else gh.rules_state(info["head_sha"])
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001
        code = getattr(getattr(e, "response", None), "status_code", None)
        raise HTTPException(404 if code == 404 else 502, f"non riesco a leggere la pull request da GitHub (stato {code}, {type(e).__name__})")
    meta = {"number": pr, "state": info["state"], "merged": info["merged"], "head_sha": info["head_sha"]}
    return {"pr": pr, "path": path, "markdown": DOC.compose(text, meta, rules, comments)}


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
        raise HTTPException(404 if code == 404 else 502, f"non riesco a leggere la pull request da GitHub (stato {code}, {type(e).__name__})")
    for rid, r in RUNS.items():
        if r["pr"] == body.pr and r["sha"] == sha:
            return {"run_id": rid, "reused": True}
    kind = T.kind_of(card)
    if kind == "dashboard":
        job_id, param = int(os.environ["TEST_DASHBOARD_JOB_ID"]), "dashboard_b64"
    elif kind == "space":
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
        raise HTTPException(404, "esecuzione sconosciuta")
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
        raise HTTPException(404 if code == 404 else 502, f"non riesco a leggere la pull request da GitHub (stato {code}, {type(e).__name__})")
    for rid, r in PROMOS.items():
        if r["pr"] == body.pr and r["sha"] == sha:
            return {"run_id": rid, "reused": True}
    kind = T.kind_of(card)
    if kind == "dashboard":
        job_id, param = int(os.environ["PROMOTE_DASHBOARD_JOB_ID"]), "dashboard_b64"
    elif kind == "space":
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
        raise HTTPException(404, "esecuzione sconosciuta")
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
        raise HTTPException(400, "la richiesta non è approvata")
    if s.get("change"):
        return s["change"]
    try:
        s["change"] = C.propose(s["request"], github())
    except C.Refused as e:
        raise HTTPException(409, str(e))
    return s["change"]


PAGE = r"""<!doctype html><html lang=it><meta charset=utf-8><title>Fabbrica di agenti</title>
<style>
:root{--dark:#030D1E;--mid:#071D38;--blue:#1A7EE0;--gold:#F5B200;--bg:#F3F8FE;--card:#E4EEF9;--gray:#50607A;--ok:#2E9A5A;--warn:#C0392B}
*{box-sizing:border-box}body{font:15px/1.45 system-ui,Segoe UI,sans-serif;margin:0;background:var(--bg);color:var(--dark)}
header{background:var(--dark);color:#fff;padding:1rem 1.2rem;border-bottom:4px solid var(--gold)}header h2{margin:0;font-size:1.35rem}header p{margin:.3rem 0 0;color:#b9c8dd;font-size:.85rem}
main{max-width:980px;margin:0 auto;padding:1rem 1.2rem 3rem}h3{margin:1.4rem 0 .5rem;color:var(--mid)}
.cards{display:flex;gap:.7rem;flex-wrap:wrap}.new{flex:1 1 200px;text-align:left;background:#fff;border:1px solid #c8d9ee;border-radius:.6rem;padding:.8rem 1rem;cursor:pointer;font:inherit;color:inherit;border-left:4px solid var(--blue)}
.new:hover{background:var(--card)}.new b{display:block}.new span{font-size:.82rem;color:var(--gray)}
button{font:inherit;cursor:pointer}.btn{white-space:nowrap;background:var(--blue);color:#fff;border:0;border-radius:.4rem;padding:.45rem .9rem;margin:.2rem .4rem .2rem 0}.btn:hover{background:#1565b8}
.btn.ghost{background:#fff;color:var(--blue);border:1px solid var(--blue)}
#wiz{display:none;background:#fff;border:1px solid #c8d9ee;border-radius:.6rem;padding:.9rem;margin:.8rem 0}
.msg{margin:.4rem 0;padding:.6rem .8rem;border-radius:.4rem;background:var(--card);white-space:pre-wrap}.me{background:#fff7dc;border-left:4px solid var(--gold);margin-left:2rem}
.sum{background:var(--card);border-radius:.4rem;padding:.7rem .9rem;margin:.4rem 0}.sum h4{margin:.1rem 0 .3rem}.sum .row{margin:.15rem 0}.sum code{display:block;background:#fff;border-radius:.3rem;padding:.3rem .5rem;margin:.2rem 0 .5rem;font-size:.8rem;white-space:pre-wrap}
.err{color:var(--warn)}input{width:100%;padding:.55rem;border:1px solid #9db6d6;border-radius:.4rem;margin:.4rem 0}
#bar{display:none;white-space:pre-wrap;margin:.8rem 0 0;padding:.6rem .9rem;border-radius:.4rem;font-size:.9rem}#bar.ok{display:block;background:#e3f4ea;border-left:4px solid var(--ok)}#bar.err{display:block;background:#fbe4e1;border-left:4px solid var(--warn);color:var(--dark)}#bar.k{display:block;background:var(--card)}
table{border-collapse:collapse;width:100%;background:#fff;border-radius:.5rem;overflow:hidden}th{background:var(--mid);color:#fff;font-size:.8rem;text-align:left;padding:.5rem .6rem}td{padding:.55rem .6rem;white-space:normal;border-bottom:1px solid #dde7f4;vertical-align:top}
.tag{display:inline-block;padding:.05rem .55rem;border-radius:1rem;background:var(--card);font-size:.78rem;color:var(--mid)}.tag.ok{background:#dff3e3;color:#1b6b3c}.tag.bad{background:#fbe0e0;color:#9a2a1e}.tag.wait{background:#fff1c9;color:#7a5a00}
.k{font-size:.8rem;color:var(--gray)}
#story{display:none;background:#fff;border:1px solid #c8d9ee;border-left:4px solid var(--gold);border-radius:.6rem;padding:.9rem;margin:.8rem 0}.sbar{display:flex;justify-content:space-between;align-items:center}
#sbody h4{margin:1rem 0 .3rem;color:var(--mid)}#sbody p{margin:.3rem 0}#sbody blockquote{margin:.3rem 0;padding:.4rem .7rem;background:var(--card);border-left:4px solid var(--blue);white-space:pre-wrap}#sbody pre{background:var(--card);padding:.4rem .6rem;border-radius:.3rem;white-space:pre-wrap;font-size:.8rem}a{color:var(--blue)}
</style>
<header><h2>Fabbrica di agenti</h2><p>Ogni richiesta passa da cinque ruoli: raccolta, modifica (pull request), regole, test, promozione. Una persona approva scrivendo una frase e unisce su GitHub.</p></header>
<main>
<h3>Nuova richiesta</h3>
<div class=cards>
<button class=new id=t><b>Una tabella</b><span>carica dati sintetici in una tabella nuova</span></button>
<button class=new id=s><b>Un agente Genie</b><span>una chat in linguaggio naturale sui dati</span></button>
<button class=new id=d><b>Una dashboard</b><span>3 grafici fissi sulle tabelle</span></button>
</div>
<div id=wiz><div id=out></div><input id=in placeholder=""><button class=btn id=go>Invia</button><button class="btn ghost" id=cancel>Chiudi</button></div>
<div id=bar></div>
<div id=story><div class=sbar><b id=stitle>Storia della richiesta</b><button class="btn ghost" id=sclose>Chiudi</button></div><div id=sbody></div></div>
<h3>Richieste <button class="btn ghost" id=refresh>Aggiorna</button></h3>
<table><thead><tr><th>PR</th><th>Cosa</th><th>A che punto è</th><th>Prossimo passo</th></tr></thead><tbody id=rows></tbody></table>
</main>
<script>
let sid=null,mode='idle',base=null;const out=document.getElementById('out'),inp=document.getElementById('in'),wiz=document.getElementById('wiz'),msg=document.getElementById('msg');
const INTRO={table:'Descrivi con parole tue la tabella che vuoi caricare.',
 space:'Descrivi l\'agente Genie: quali tabelle, e le domande che farà la gente. Esempio: vendite e magazzino, con le vendite per mese, le vendite per città e i 10 prodotti con meno scorta.',
 dashboard:'Descrivi la dashboard: quali tabelle e i 3 grafici che vuoi. Esempio: vendite e magazzino, con le vendite per mese, le vendite per città e i 10 prodotti con meno scorta.'};
const BASE={table:'/intake/',space:'/space/',dashboard:'/dashboard/'};
function say(t,c){const p=document.createElement('div');p.className='msg'+(c==='me'?' me':'')+(c==='err'?' err':'');p.textContent=t;out.appendChild(p);p.scrollIntoView({block:'nearest'});return p}
const bar=document.getElementById('bar');
function note(t,c){bar.textContent=t;bar.className=c||'k'}
function el(tag,cls,txt){const e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e}
function summary(rq){const box=el('div','sum');const c=rq.dashboard||rq.space||rq.source;const kind=rq.dashboard?'Dashboard':rq.space?'Agente Genie':'Tabella';
 box.appendChild(el('h4','',kind+': '+(c.title||c.name)));
 const row=(k,v)=>{const r=el('div','row');r.appendChild(el('b','',k+': '));r.appendChild(document.createTextNode(v));box.appendChild(r)};
 row('Responsabile',c.owner);row('A cosa serve',c.description);
 if(c.tables)row('Tabelle',c.tables.join(', '));
 if(rq.source){row('Righe sintetiche',String(c.rows));row('Chiave',c.key);row('Dati personali',c.contains_personal_data?'sì':'no');row('Colonne',c.columns.map(x=>x.name+':'+x.type).join(', '))}
 for(const ch of (c.charts||[])){const r=el('div','row');r.appendChild(el('b','',ch.title+' ('+({bar:'barre',line:'linea',table:'tabella'})[ch.kind]+')'));box.appendChild(r);box.appendChild(el('code','',ch.sql))}
 for(const q of (c.questions||[])){const r=el('div','row');r.appendChild(el('b','',q.question));box.appendChild(r);box.appendChild(el('code','',q.sql))}
 if(rq.differs_because)row('Perché è diversa',rq.differs_because);
 if(rq.business_request)row('Le tue parole',rq.business_request);
 if(rq.rationale_model){row('Perché questa soluzione',rq.rationale_model);box.appendChild(el('div','k','Testo scritto da un modello, da rivedere'))}
 box.appendChild(el('div','k','Richiesta '+rq.id+'. Insieme alla scheda finisce nella pull request anche un documento con questi dati.'));return box}
async function call(path,body){try{const r=await fetch(path,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});
 if(!r.ok){note('Errore '+r.status+': '+(await r.text()),'err');return null}return r.json()}catch(e){note('Errore di rete: '+e,'err');return null}}
async function get(path){try{const r=await fetch(path);if(!r.ok){note('Errore '+r.status+': '+(await r.text()),'err');return null}return r.json()}catch(e){note('Errore di rete: '+e,'err');return null}}
function begin(k){bar.className='';base=BASE[k];mode='start';sid=null;out.innerHTML='';wiz.style.display='block';inp.placeholder='La tua risposta';say(INTRO[k],'sys');inp.focus()}
document.getElementById('t').onclick=()=>begin('table');document.getElementById('s').onclick=()=>begin('space');document.getElementById('d').onclick=()=>begin('dashboard');
document.getElementById('cancel').onclick=()=>{wiz.style.display='none';mode='idle'};
function show(v){sid=v.session;if(v.catalog_unavailable)say('Non riesco a leggere l\'elenco di quello che esiste già: salto il controllo "già fatto?".','err');if(v.problems)say('Problemi: '+v.problems.join('; '),'err');if(v.error)say(v.error,'err');
 if(v.status==='similar'){mode='answer';if(!v.error){const m=say(v.similar.message.replace(/ \(https?:[^)]*\)/,''));if(v.similar.url){const a=link(v.similar.url,'Apri la scheda su GitHub');a.style.display='block';m.appendChild(a)}}inp.placeholder="Scrivi 'riusa' oppure perché è diversa"}
 else if(v.status==='closed'){mode='idle';say('Va bene, mi fermo qui: non ho creato nessuna richiesta.');inp.placeholder='';note('Richiesta chiusa: esiste già quello che serve. Nessuna pull request.','ok')}
 else if(v.status==='collecting'&&v.question){mode='answer';say(v.question.text)}
 else if(v.status==='draft'){mode='approve';out.appendChild(summary(v.request));say('Controlla la scheda qui sopra. Per autorizzare il passo successivo scrivi esattamente:\n'+v.approval_phrase);inp.placeholder='Scrivi qui la frase di approvazione'}
 else if(v.status==='approved'){mode='done';inp.disabled=true;say('Approvata da '+v.request.approval.by+'. Apro la pull request...');
  call('/change/propose',{session:sid}).then(c=>{inp.disabled=false;if(c){wiz.style.display='none';mode='idle';
   note('Pull request aperta (non unita): '+c.pr_url+'\nCompare nella tabella qui sotto: appena il controllo delle regole è verde premi "Esegui il test".','ok');load()}})}}
document.getElementById('go').onclick=async()=>{const t=inp.value.trim();if(!t||mode==='idle'||mode==='done')return;inp.value='';say(t,'me');
 const v=mode==='start'?await call(base+'start',{text:t}):mode==='answer'?await call(base+'answer',{session:sid,value:t}):await call(base+'approve',{session:sid,value:t});if(v)show(v)};
inp.addEventListener('keydown',e=>{if(e.key==='Enter')document.getElementById('go').click()});
async function poll(path,label){for(let i=0;i<90;i++){const s=await get(path);if(!s)return;if(s.status!=='running'){note(label+': '+(s.status==='passed'?'SUPERATO. Il risultato è anche scritto come commento sulla pull request.':'FALLITO. Guarda il commento sulla pull request.'),s.status==='passed'?'ok':'err');load();return}
 note(label+': in corso... (da pochi secondi a qualche minuto)');await new Promise(r=>setTimeout(r,8000))}note(label+': ancora in corso, premi Aggiorna più tardi','err')}
async function doTest(pr){note('Avvio il test della pull request '+pr+' (solo ambiente di test)...');const r=await call('/test/run',{pr});if(r)poll('/test/status/'+r.run_id,'Test')}
async function doPromote(pr,rid){const ph=prompt('Per promuovere in produzione scrivi esattamente:\npromuovo '+rid);if(!ph)return;note('Chiedo all\'agente di promozione (controlla unione, test e frase)...');
 const r=await call('/promote/run',{pr,phrase:ph});if(r)poll('/promote/status/'+r.run_id,'Produzione')}
function cell(t){const d=document.createElement('td');if(typeof t==='string')d.textContent=t;else d.appendChild(t);return d}
function btn(label,fn){const b=document.createElement('button');b.className='btn';b.textContent=label;b.onclick=fn;return b}
function link(url,label){const a=document.createElement('a');a.href=url;a.target='_blank';a.rel='noopener';a.textContent=label;return a}
async function load(){const d=await get('/board');if(!d)return;const tb=document.getElementById('rows');tb.innerHTML='';
 if(!d.rows.length){tb.appendChild(document.createElement('tr')).appendChild(cell('Ancora nessuna richiesta.'));return}
 for(const r of d.rows){const tr=document.createElement('tr');tr.appendChild(cell(link(r.url,'#'+r.pr)));
  const w=document.createElement('div');w.textContent=r.title.replace(/ \(req-.*\)$/,'').replace(/^(Create dashboard|Create Genie space|Ingest new table) /,'');w.style.fontWeight='600';const k=document.createElement('span');k.className='tag';k.textContent=({table:'tabella',space:'agente Genie',dashboard:'dashboard'})[r.kind]||r.kind;w.appendChild(document.createElement('br'));w.appendChild(k);tr.appendChild(cell(w));
  const s=document.createElement('span');s.className='tag '+(r.stage==='promoted'?'ok':/failed|untested/.test(r.stage)?'bad':/pending|merged$|tested$/.test(r.stage)?'wait':'');s.textContent=r.label;tr.appendChild(cell(s));
  const a=document.createElement('td');
  if(r.action==='test')a.appendChild(btn('Esegui il test',()=>doTest(r.pr)));
  else if(r.action==='promote')a.appendChild(btn('Promuovi in produzione',()=>doPromote(r.pr,r.request_id)));
  else if(r.action==='open')a.appendChild(link(r.url,'Apri su GitHub'));
  a.appendChild(btn('Documento',()=>openStory(r.pr,r.title)));
  tr.appendChild(a);tb.appendChild(tr)}}
function renderMd(text,box){box.innerHTML='';text=text.replace(/^---\n[\s\S]*?\n---\n/,'');let code=null,quote=null;
 for(const line of text.split('\n')){
  if(line.trim().startsWith('```')){if(code){box.appendChild(code);code=null}else{code=el('pre','','')}continue}
  if(code){code.textContent+=(code.textContent?'\n':'')+line.replace(/^ {3}/,'');continue}
  if(line.startsWith('>')){if(!quote){quote=el('blockquote','','');box.appendChild(quote)}quote.textContent+=(quote.textContent?'\n':'')+line.replace(/^>\s?/,'').replace(/\*\*/g,'');continue}
  quote=null;if(!line.trim())continue;
  if(line.startsWith('#'))box.appendChild(el(line.startsWith('# ')?'h3':'h4','',line.replace(/^#+\s*/,'')));
  else box.appendChild(el('p','',line.replace(/\*\*/g,'').replace(/`/g,'')))}}
async function openStory(pr,title){const d=await get('/doc/'+pr);if(!d)return;document.getElementById('stitle').textContent='Storia della richiesta #'+pr;renderMd(d.markdown,document.getElementById('sbody'));const s=document.getElementById('story');s.style.display='block';s.scrollIntoView({block:'nearest'})}
document.getElementById('sclose').onclick=()=>{document.getElementById('story').style.display='none'};
document.getElementById('refresh').onclick=load;load();
</script>"""


@app.get("/", response_class=HTMLResponse)
def page():
    return PAGE


if __name__ == "__main__":
    # Databricks Apps tells the app which port to use through DATABRICKS_APP_PORT.
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("DATABRICKS_APP_PORT", "8000")))
