"""Shared steps of the three intake flows for the "already done?" check, the early duplicate-title check and the request extras.
Pure logic: the model calls are injected (`aux(system, user)`), nothing touches the network.

Status `similar`: the session waits for 'riusa' (it closes, no request is made) or one sentence on why the request is different
(stored as `differs_because` in the REQUEST, never in the card). Only a human answer moves it on; the model never decides.
"""

import catalog_lib as CL
import doc_lib as DOC

WORD_STOP = "riusa"
ASK_REASON_ERROR = "Scrivi 'riusa' per fermarti, oppure una frase (da 5 a 300 caratteri) su perché la richiesta è diversa."
TAKEN = {"table": "Esiste già una tabella con questo nome. Scegli un altro nome.",
         "space": "Esiste già un agente Genie con un titolo che diventa lo stesso nome di file. Scegli un altro titolo.",
         "dashboard": "Esiste già una dashboard con un titolo che diventa lo stesso nome di file. Scegli un altro titolo."}


def check_similar(sess, kind, text, tables, index, aux):
    """If a candidate passes the threshold, park the session in status `similar` and return True."""
    if not index:
        return False
    found = CL.review(text, tables, index, kind, judge=aux)
    if not found:
        return False
    c = found[0]
    e = c["entry"]
    sess["status"] = "similar"
    sess["question"] = None
    sess["similar"] = {"kind": e["kind"], "name": e["name"], "title": e["title"], "path": e["path"], "url": e.get("url", ""),
                       "score": c["score"], "verdict": c.get("verdict"), "reason": c.get("reason", ""), "message": CL.similar_message(c)}
    return True


def resolve_similar(sess, value):
    """The human's answer to the similar-found question. Returns 'closed' or 'continue'; raises ValueError for an unusable answer."""
    v = " ".join(str(value).split())
    if v.lower().strip(" .!") == WORD_STOP:
        sess["status"] = "closed"
        sess["question"] = None
        return "closed"
    if not 5 <= len(v) <= 300:
        raise ValueError("reason")
    sess["differs_because"] = v
    sess["status"] = "collecting"
    sess.pop("similar", None)
    return "continue"


def name_is_taken(index, kind, name) -> bool:
    return bool(index) and CL.name_taken(index, kind, name)


def taken_message(kind) -> str:
    return TAKEN[kind]


def decorate(sess, aux):
    """Add the request-level extras once the request exists: the user's words, the reason for a difference, the model paragraph."""
    rq = sess["request"]
    rq["business_request"] = (sess.get("business_request") or "")[:2000]
    if sess.get("differs_because"):
        rq["differs_because"] = sess["differs_because"]
    if aux is not None and "rationale_model" not in rq:
        try:
            text = DOC.clean_rationale(aux(DOC.RATIONALE_SYSTEM, DOC.rationale_prompt(rq)))
        except Exception:  # noqa: BLE001 - the model is optional: the document then says the paragraph is missing
            text = None
        if text:
            rq["rationale_model"] = text


def view_extra(sess, out):
    if sess.get("similar") and sess["status"] == "similar":
        out["similar"] = sess["similar"]
    if sess.get("differs_because"):
        out["differs_because"] = sess["differs_because"]
    return out
