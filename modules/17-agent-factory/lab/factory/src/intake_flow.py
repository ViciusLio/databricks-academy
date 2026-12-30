"""Role 1 as a step-by-step conversation (for the App). Pure logic: the model call is injected, nothing here touches the network.

A session is a plain dict. The model only proposes values (filtered by intake_lib); the code asks for what is missing,
decides when the card is complete, and only an exact typed phrase from a human approves.
"""

import uuid

import intake_lib as L


def new_session(requested_by):
    return {"id": uuid.uuid4().hex[:12], "requested_by": requested_by, "draft": {}, "request": None, "status": "collecting"}


def submit_text(sess, text, model):
    """First free-text message: ask the model for field values. `model(text)` returns raw model text. Failures are not fatal."""
    try:
        sess["draft"].update(L.parse_model_answer(model(text)))
    except Exception:  # noqa: BLE001 - the model is optional; the dialogue continues with plain questions
        pass
    return advance(sess)


def advance(sess):
    """Move the session forward and return what to show the human next."""
    if sess["status"] in ("draft", "approved"):
        return view(sess)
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
    sess["status"] = "draft"
    sess["question"] = None
    return view(sess)


def answer(sess, value):
    q = sess.get("question")
    if sess["status"] != "collecting" or not q:
        raise ValueError("no question is open")
    try:
        sess["draft"][q["field"]] = L.clean_value(q["field"], value)
    except (ValueError, TypeError, KeyError):
        sess["error"] = "That value is not valid, please try again."
        return view(sess)
    sess.pop("error", None)
    return advance(sess)


def approve(sess, phrase, approver):
    """Turns the draft into an approved request only with the exact phrase. Returns the view; sess['approved_ok'] tells the result."""
    if sess["status"] != "draft":
        raise ValueError("nothing to approve")
    try:
        sess["request"] = L.approve(sess["request"], phrase, approver)
        sess["status"] = "approved"
        sess.pop("error", None)
    except ValueError:
        sess["error"] = "Not approved: the phrase does not match."
    return view(sess)


def view(sess):
    out = {"session": sess["id"], "status": sess["status"], "draft": sess["draft"]}
    for k in ("question", "error", "problems"):
        if sess.get(k):
            out[k] = sess[k]
    if sess["request"]:
        out["request"] = sess["request"]
        if sess["status"] == "draft":
            out["approval_phrase"] = L.approval_phrase(sess["request"]["id"])
    return out
