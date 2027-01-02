"""Labelled requests for the duplicate check. The cards are the real ones in sources/ and spaces/ plus one dashboard fixture.
TUNING was used to pick the threshold; EVAL was written afterwards and never used to change it. Expected = (kind, name) of the
entry that must be the best match, or None when nothing must match."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import catalog_lib as CL  # noqa: E402

DASHBOARD = {
    "name": "dashboard_vendite_e_scorte", "title": "Dashboard vendite e scorte", "owner": "team vendite",
    "description": "Vendite per mese, vendite per citta e i 10 prodotti con meno scorta.", "tables": ["product_stock", "sales"],
    "charts": [
        {"title": "Vendite per mese", "kind": "line", "sql": "SELECT 1 FROM {schema}.sales", "x": "month", "y": "total"},
        {"title": "Vendite per citta", "kind": "bar", "sql": "SELECT 1 FROM {schema}.sales", "x": "city", "y": "total"},
        {"title": "I 10 prodotti con meno scorta", "kind": "table", "sql": "SELECT 1 FROM {schema}.product_stock"},
    ],
}


def real_cards():
    cards = {"table": {}, "space": {}, "dashboard": {"dashboard_vendite_e_scorte.yml": DASHBOARD}}
    for kind, folder in (("table", "sources"), ("space", "spaces")):
        for f in sorted((ROOT / folder).glob("*.yml")):
            cards[kind][f.name] = yaml.safe_load(f.read_text(encoding="utf-8"))
    return cards


# (text, kind of request, expected best match or None)
TUNING = [
    ("una dashboard con le vendite per mese, per citta e i prodotti con meno scorta", "dashboard", ("dashboard", "dashboard_vendite_e_scorte")),
    ("una tabella dei clienti con citta e saldo", "table", ("table", "customers")),
    ("vorrei una tabella delle vendite del negozio", "table", ("table", "sales")),
    ("una tabella con le scorte dei prodotti per il magazzino", "table", ("table", "product_stock")),
    ("una tabella dei negozi con indirizzo e responsabile", "table", None),
    ("un agente Genie per le domande sui fornitori e i loro ordini", "space", None),
    ("una dashboard sui dipendenti e le ferie", "dashboard", None),
    ("un agente Genie su vendite e magazzino", "space", ("space", "vendite_e_magazzino")),
]
EVAL = [
    ("mi serve una dashboard delle vendite mensili, vendite per citta e i 10 prodotti con la scorta piu bassa", "dashboard", ("dashboard", "dashboard_vendite_e_scorte")),
    ("vorrei un agente Genie per chiedere le vendite per mese e cosa c'e' in magazzino", "space", ("space", "vendite_e_magazzino")),
    ("una tabella dei clienti", "table", ("table", "customers")),
    ("carica una tabella con le vendite del negozio per citta", "table", ("table", "sales")),
    ("una tabella con lo stock dei prodotti del magazzino", "table", ("table", "product_stock")),
    ("una tabella dei negozi", "table", None),
    ("una tabella dei dipendenti con reparto e stipendio", "table", None),
    ("una dashboard con i resi dei clienti per motivo", "dashboard", None),
    ("un agente Genie sulle spedizioni e i ritardi dei corrieri", "space", None),
    ("una dashboard con il fatturato per regione e per anno", "dashboard", None),
    ("una dashboard con vendite per mese e scorte", "dashboard", ("dashboard", "dashboard_vendite_e_scorte")),
    ("una tabella dei fornitori con citta e nome", "table", None),
]
