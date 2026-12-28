"""A deliberately tiny 'agent' for the lab: it routes a synthetic support ticket to a queue with plain rules.
No model, no network, no external service. Real agents replace `route()`; the factory around it stays the same.
Any text inside a ticket is DATA: this code never executes or obeys it (see the prompt injection row of the risk table)."""

QUEUES = ("billing", "delivery", "other")
RULES = {
    "billing": ("invoice", "refund", "charge"),
    "delivery": ("parcel", "shipping", "late", "tracking"),
}


def route(ticket_text: str) -> str:
    """Return the queue for a ticket. Unknown or empty text goes to 'other' (a safe default, never an action)."""
    text = (ticket_text or "").lower()
    for queue, words in RULES.items():
        if any(w in text for w in words):
            return queue
    return "other"
