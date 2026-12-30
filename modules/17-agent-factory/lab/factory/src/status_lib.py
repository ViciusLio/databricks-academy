"""Where is each request? Derived from GitHub only (pull request, rules check, comments of roles 4 and 5), so it survives an App restart.
Pure logic: the caller passes the facts read from GitHub."""

PASSED = "Test environment run (role 4): PASSED"
FAILED = "Test environment run (role 4): FAILED"
PROMOTED = "Production run (role 5): PROMOTED"


def kind_of_title(title: str) -> str:
    t = title or ""
    if t.startswith("Create dashboard"):
        return "dashboard"
    if t.startswith("Create Genie space"):
        return "space"
    return "table"


def stage(pr: dict, rules, comments) -> dict:
    """pr: {state, merged, head_sha}; rules: 'success'|'failure'|None (no result yet); comments: list of comment bodies.
    Returns {stage, label, action} where action is None, 'test', 'promote' or 'open'."""
    sha7 = pr["head_sha"][:7]
    passed = any(PASSED in c and f"`{sha7}`" in c for c in comments)
    failed = any(FAILED in c and f"`{sha7}`" in c for c in comments)
    if any(PROMOTED in c for c in comments):
        return {"stage": "promoted", "label": "In produzione", "action": None}
    if pr["merged"]:
        if passed:
            return {"stage": "merged", "label": "Unita. Aspetta la tua frase di promozione", "action": "promote"}
        return {"stage": "merged_untested", "label": "Unita senza un test passato: la promozione è bloccata", "action": None}
    if pr["state"] != "open":
        return {"stage": "closed", "label": "Chiusa senza unione", "action": None}
    if rules == "failure":
        return {"stage": "rules_failed", "label": "Controllo delle regole fallito: guarda la pull request", "action": "open"}
    if rules != "success":
        return {"stage": "rules_pending", "label": "In attesa del controllo delle regole su GitHub", "action": None}
    if passed:
        return {"stage": "tested", "label": "Testata. Aspetta che una persona la unisca su GitHub", "action": "open"}
    if failed:
        return {"stage": "test_failed", "label": "Test fallito: guarda il commento sulla pull request", "action": "test"}
    return {"stage": "ready_to_test", "label": "Regole superate. Pronta per il test", "action": "test"}
