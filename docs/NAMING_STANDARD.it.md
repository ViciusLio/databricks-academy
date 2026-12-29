# Standard dei nomi degli schemi dell'Academy

Stato: **una nostra convenzione, non una regola di Databricks.** La fase 1 (i nomi nel bundle unico) è fatta; la fase 2 (i lab scrivono negli schemi per livello) è pianificata. Chi scrive questa pagina non ha eseguito nulla: il primo deploy l'ha fatto il proprietario (vedi `docs/LAB_TEST_LOG.md`).

## Perché

Il primo deploy del bundle unico (2026-12-29) ha mostrato due problemi:

1. Due regole di nome insieme: gli schemi dichiarati dal bundle ricevevano il prefisso di sviluppo della CLI (`dev_<utente>_...`), quelli creati dai job no.
2. Un nome come `m02` non dice cosa c'è dentro. La governance deve leggersi dal nome.

## Lo standard

Un solo catalogo (variabile `catalog`). Gli schemi seguono il **livello del dato**, non il numero del modulo:

| Schema | Ruolo |
|---|---|
| `landing` | file grezzi (volumi, una cartella per fonte) |
| `bronze` | dato grezzo, una tabella per entità della fonte, solo append |
| `silver` | la visione business: entità pulite con nomi di business (`customer`, `order`), singolare, snake_case |
| `gold_<dominio>` | prodotti di dato condivisi per dominio (un "mercato della frutta": prendi quello che ti serve). Proposti: `gold_shared`, `gold_sales`, `gold_customer`, `gold_finance`, `gold_ops` |
| `sandbox_mNN` | ciò che produce il lab del modulo NN; si può cancellare |

Ambiente: `dev_` come variabile del bundle `env_prefix` (vuota in prod), **senza** il nome utente. Sulle tabelle silver e gold ci aspettiamo commenti di tabella e di colonna e tag (dominio, proprietario, classificazione, PII). I nomi dei tag e dei gruppi di accesso sono decisioni aperte, da chiudere prima della fase 2.

## Fase 1: cosa è fatto

- `scripts/build_academy_bundle.py`: ogni modulo scrive in `${var.env_prefix}sandbox_mNN` (dev: `dev_sandbox_m03`, prod: `sandbox_m03`). Il bundle imposta `experimental.skip_name_prefix_for_schema: true` ([riferimento della configurazione](https://docs.databricks.com/aws/en/dev-tools/bundles/reference), letto il 2026-12-29, "Added in Databricks CLI version 0.255.0"), così gli schemi dichiarati dal bundle e quelli usati dai job hanno lo stesso nome. La chiave è `experimental`: va confermata in un deploy vero.
- La build fallisce se uno schema dichiarato dal bundle ha un nome fuori standard.
- Il catalogo di default del bundle unico è `workspace` (quello in cui il proprietario ha potuto scrivere su Free Edition; `main` lì non esisteva).

## Fase 2: pianificata

Oggi i lab tengono i livelli dentro un solo schema (`bronze_orders`, `silver_orders`, `gold_fact_orders`). Spostarli in `bronze`, `silver` e `gold_<dominio>` vuol dire cambiare SQL e Python dei moduli 04, 05, 06, 08, 15 e 99. Servono la sintassi di tabelle e tag verificata sulle pagine ufficiali e una prova vera su un workspace, quindi si fa modulo per modulo dopo i test del proprietario, non in un colpo solo.
