# Standard dei nomi degli schemi dell'Academy

Stato: **una nostra convenzione, non una regola di Databricks.** La fase 1 (i nomi nel bundle unico) è fatta; la fase 2 (i lab scrivono negli schemi per livello) è fatta nel codice per i moduli 04, 05, 06, 08, 15 e 99: la fase 2 è completa nel codice. Chi scrive questa pagina non ha eseguito nulla: il primo deploy l'ha fatto il proprietario (vedi `docs/LAB_TEST_LOG.md`).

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

Ambiente: `dev_` come variabile del bundle `env_prefix` (vuota in prod), **senza** il nome utente. Sulle tabelle silver e gold ci aspettiamo commenti di tabella e di colonna e tag (dominio, proprietario, classificazione, PII). I nomi dei tag e dei gruppi di accesso sono decisioni aperte (i lab usano le proposte, vedi fase 2).

## Fase 1: cosa è fatto

- `scripts/build_academy_bundle.py`: ogni modulo scrive in `${var.env_prefix}sandbox_mNN` (dev: `dev_sandbox_m03`, prod: `sandbox_m03`). Il bundle imposta `experimental.skip_name_prefix_for_schema: true` ([riferimento della configurazione](https://docs.databricks.com/aws/en/dev-tools/bundles/reference), letto il 2026-12-29, "Added in Databricks CLI version 0.255.0"), così gli schemi dichiarati dal bundle e quelli usati dai job hanno lo stesso nome. La chiave è `experimental`: va confermata in un deploy vero.
- La build fallisce se uno schema dichiarato dal bundle ha un nome fuori standard.
- Il catalogo di default del bundle unico è `workspace` (quello in cui il proprietario ha potuto scrivere su Free Edition; `main` lì non esisteva).

## Fase 2: schemi per livello, modulo per modulo

Stato per modulo (chi scrive non ha eseguito nulla; il proprietario prova su un workspace e solo dopo imposta `lab_tested`):

| Modulo | Stato | Scrive in (prefisso dev omesso) |
|---|---|---|
| 04 ingestion | **fatto nel codice, non provato** | volume `landing.partner_orders`, tabella `bronze.partner_orders` |
| 05 pipelines | **fatto nel codice, non provato** | volume `landing.web_feed`; `bronze.web_orders`, `bronze.web_customer_events`; `silver.web_order`, `silver.web_customer`; `gold_sales.web_revenue_by_city` |
| 06 medallion | **fatto nel codice, non provato** | volume `landing.shop_changes`; `bronze.orders`, `bronze.customers`; `silver.order`, `silver.order_event_checked`, `silver.order_rejected`, `silver.customer_history`; `gold_shared.customer`; `gold_sales.order_fact`, `gold_sales.daily_revenue`, `gold_sales.revenue_by_city` |
| 08 transformations | **fatto nel codice, non provato** | `bronze.pos_orders`, `silver.pos_order`, `gold_sales.pos_daily_revenue` (job con wheel, commenti e tag applicati dal terzo task) |
| 15 sharing | **fatto nel codice, non provato** | `gold_sales.store_order`, condivisa come `gold_sales.store_order` con `ADD TABLE ... AS` (il recipient non vede il prefisso dev; non provato) |
| 99 capstone | **fatto nel codice, non provato** | volume `landing.capstone_feed`; `bronze.dda_orders`, `bronze.dda_customers`; `silver.dda_order`, `silver.dda_order_event_checked`, `silver.dda_order_rejected`, `silver.dda_customer_history`; `gold_shared.dda_customer`; `gold_sales.dda_order_fact`, `dda_daily_revenue`, `dda_revenue_by_city`, metric view `gold_sales.dda_revenue_metric` |

Come funziona:

- Ogni lab dichiara come risorse del bundle gli schemi per livello che usa, con la chiave uguale al nome del livello e il nome `${var.env_prefix}<livello>`. Il lab singolo ha le sue variabili `catalog` (default `workspace`) ed `env_prefix` (default `dev_`, vuota nel target `prod`) e `experimental.skip_name_prefix_for_schema: true`.
- Il bundle unico (`scripts/build_academy_bundle.py`) dichiara ogni schema per livello **una sola volta**, in `resources/schemas.yml`, condiviso da tutti i moduli, e mantiene la chiave (`${resources.schemas.bronze.name}`). Se due moduli dichiarano lo stesso livello con catalogo o nome diversi la build fallisce. Il controllo accetta `landing`, `bronze`, `silver`, `gold_<dominio>` e `sandbox_mNN` dopo `${var.env_prefix}`.
- Un **volume di landing per sistema sorgente** (non un volume unico) e tabelle bronze col nome della fonte, così due lab non scrivono mai lo stesso percorso o la stessa tabella. Per questo il 05 usa nomi con `web_` (i suoi nomi silver e gold altrimenti collidono con il 06 se sono deployati insieme) e il 04 usa `partner_orders`. È una nostra scelta, non una regola di Databricks.
- `order` è una parola SQL. Lo standard chiede `silver.order`, quindi il lab la scrive con i backtick (`` silver.`order` ``) nell'SQL della pipeline e nelle query dei README.
- L'SQL della pipeline prende i nomi degli schemi dai **parametri** della pipeline e scrive i nomi come `IDENTIFIER(:silver_schema || '.web_customer')`, così lo stesso file scrive `dev_silver` in dev e `silver` in prod. Il codice Python della pipeline legge gli stessi valori da `configuration`. I nomi senza catalogo si risolvono nel catalogo di default della pipeline.
- I commenti di tabella stanno nella definizione della pipeline (`COMMENT`). I commenti di colonna e i **tag** li applica un piccolo script dopo ogni update della pipeline (`src/apply_governance.py`, un task del job nel 06, un job a parte nel 05), perché l'SQL delle pipeline non ha una clausola per i tag e una pipeline non può dichiarare i commenti delle colonne di una tabella di destinazione AUTO CDC.

### Tag proposti (DECISIONE APERTA: nomi e valori sono proposte, non decisi)

| Tag | Valori usati nei lab | Nota |
|---|---|---|
| `domain` | `sales`, `customer` | dominio di business della tabella |
| `owner` | `academy_team` | un'etichetta di team, mai una persona: i tag sono salvati in chiaro |
| `classification` | `internal`, `confidential` | scala proposta: `public`, `internal`, `confidential` |
| `pii` | `true`, `false` | `true` sulle tabelle cliente (hanno una colonna nome; i dati sono sintetici) |

### Cosa è stato verificato sulle pagine ufficiali (lette il 2026-12-29)

- [SET TAG](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-set-tag): `SET TAG ON TABLE <nome> <chiave> = <valore>`, DBR 16.1+; "If a tag assignment with the same key already exists an exception is raised". Per questo lo script prima toglie le proprie chiavi (`UNSET TAGS`, errori tollerati) e poi le imposta: **non provato**.
- [ALTER MATERIALIZED VIEW](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-alter-materialized-view) e [ALTER STREAMING TABLE](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-alter-streaming-table): `SET TAGS ( tag_name = tag_value [, ...] )` e `UNSET TAGS`, DBR 16.3+, serve `APPLY TAG`. Le pagine sono marcate "Databricks SQL"; eseguirle da un job serverless è **non provato**.
- [COMMENT ON](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-comment): `COMMENT ON COLUMN <relazione>.<colonna> IS '<testo>'`, DBR 16.1+, la relazione può essere una tabella, una streaming table, una vista o una materialized view; `COMMENT ON TABLE ... IS '<testo>'`.
- [CREATE MATERIALIZED VIEW (pipeline)](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view): clausola `COMMENT view_comment` e commenti di colonna solo dentro una lista di colonne con i tipi. Non c'è una clausola per i tag.
- [Pagina dei tag](https://docs.databricks.com/aws/en/database-objects/tags), vincoli: al massimo 50 tag per tabella o colonna, al massimo 1.000 tag di colonna per tabella, chiavi e valori fino a 256 caratteri, chiavi sensibili alle maiuscole e senza `. , - = / :`, niente spazi iniziali o finali; i tag sono testo in chiaro e "may be replicated globally": nessun dato personale o sensibile. Servono `APPLY TAG`, `USE SCHEMA`, `USE CATALOG` (o la proprietà). I tag governati richiedono `ASSIGN`: i nostri sono tag normali.
- [CREATE SCHEMA](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-schema): `CREATE SCHEMA [IF NOT EXISTS] nome [COMMENT ...]`. I lab creano gli schemi come risorse del bundle (con `comment`), non con SQL.
- [Imposta catalogo e schema di destinazione](https://docs.databricks.com/aws/en/ldp/target-schema): i nomi completi sono ammessi nell'SQL e nel Python delle pipeline (`@dp.materialized_view(name="main.stores.regional_sales")`); l'update crea lo schema se serve.
- [Parametri delle pipeline](https://docs.databricks.com/aws/en/ldp/parameters) e [clausola IDENTIFIER](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-names-identifier-clause): `IDENTIFIER(:p || '.nome')` è ammesso come nome soggetto di un CREATE e per una tabella in una query. Le pagine lo mostrano in `USE`, `CREATE TABLE` e `SELECT`; **non** lo mostrano in `CREATE OR REFRESH STREAMING TABLE`, `AUTO CDC INTO` o `STREAM(...)`. Quell'uso è **non provato** ed è la prima cosa da provare sul workspace (piano B: `USE SCHEMA IDENTIFIER(:schema)` per file, mostrato nella pagina dei parametri).
- [Inferenza parziale dello schema](https://docs.databricks.com/aws/en/ldp/developer/partial-schema-inference): `override_schema` è Beta, solo Python, e non vale per le tabelle AUTO CDC. Non usato.

### Cosa deve ancora decidere il proprietario

Nomi dei tag e dei loro valori, elenco finale dei domini gold, nomi dei gruppi di accesso, e se `order` resta come nome di tabella (richiede i backtick).
