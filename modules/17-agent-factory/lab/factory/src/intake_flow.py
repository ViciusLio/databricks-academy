"""Role 1 as a step-by-step conversation (for the App). Pure logic: the model call is injected, nothing here touches the network.

A session is a plain dict. The model only proposes values (filtered by intake_lib); the code asks for what is missing,
decides when the card is complete, and only an exact typed phrase from a human approves.
"""

import uuid

import dedupe_flow as DD
import intake_lib as L


def new_session(requested_by):
    return {"id": uuid.uuid4().hex[:12], "requested_by": requested_by, "draft": {}, "request": None, "status": "collecting"}


def submit_text(sess, text, model, index=None, aux=None):
    """First free-text message: ask the model for field values. `model(text)` returns raw model text. Failures are not fatal.
    `index` (catalog_lib) switches on the "already done?" check; `aux(system, user)` is the optional model for the opinion and the
    paragraph of the document."""
    sess["business_request"] = str(text)[:2000]
    try:
        sess["draft"].update(L.parse_model_answer(model(text)))
    except Exception:  # noqa: BLE001 - the model is optional; the dialogue continues with plain questions
        pass
    name = sess["draft"].get("name")
    if DD.check_similar(sess, "table", text, [name] if name else [], index, aux):
        return view(sess)
    return advance(sess, index, aux)


def advance(sess, index=None, aux=None):
    """Move the session forward and return what to show the human next."""
    if sess["status"] in ("draft", "approved", "similar", "closed"):
        return view(sess)
    if DD.name_is_taken(index, "table", sess["draft"].get("name")):
        sess["draft"].pop("name")
        sess["error"] = DD.taken_message("table")
    todo = L.missing(sess["draft"])
    if todo:
        sess["question"] = {"field": todo[0], "text": L.QUESTIONS[todo[0]]}
        return view(sess)
    problems = L.is_complete(sess["draft"])
    if problems:
        sess["status"] = "collecting"
        sess["question"] = None
        sess["problems"] = problems
        return view(sess)
    sess["request"] = L.build_request(sess["draft"], sess["requested_by"])
    DD.decorate(sess, aux)
    sess["status"] = "draft"
    sess["question"] = None
    return view(sess)


def answer(sess, value, index=None, aux=None):
    if sess["status"] == "similar":
        try:
            DD.resolve_similar(sess, value)
        except ValueError:
            sess["error"] = DD.ASK_REASON_ERROR
            return view(sess)
        sess.pop("error", None)
        return view(sess) if sess["status"] == "closed" else advance(sess, index, aux)
    q = sess.get("question")
    if sess["status"] != "collecting" or not q:
        raise ValueError("no question is open")
    try:
        sess["draft"][q["field"]] = L.clean_value(q["field"], value)
    except (ValueError, TypeError, KeyError):
        sess["error"] = "Valore non valido, riprova."
        return view(sess)
    sess.pop("error", None)
    return advance(sess, index, aux)


def approve(sess, phrase, approver):
    """Turns the draft into an approved request only with the exact phrase. Returns the view; sess['approved_ok'] tells the result."""
    if sess["status"] != "draft":
        raise ValueError("nothing to approve")
    try:
        sess["request"] = L.approve(sess["request"], phrase, approver)
        sess["status"] = "approved"
        sess.pop("error", None)
    except ValueError:
        sess["error"] = "Non approvato: la frase non coincide."
    return view(sess)


def view(sess):
    out = {"session": sess["id"], "kind": "table", "status": sess["status"], "draft": sess["draft"]}
    for k in ("question", "error", "problems"):
        if sess.get(k):
            out[k] = sess[k]
    if sess["request"]:
        out["request"] = sess["request"]
        if sess["status"] == "draft":
            out["approval_phrase"] = L.approval_phrase(sess["request"]["id"])
    return DD.view_extra(sess, out)
