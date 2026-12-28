# Mappa dei fatti: capitolo 1 (modello per tutti i capitoli)

Capitolo: `book/chapters/01-nel-mezzo-del-cammin.md`. Ogni riga è una affermazione fattuale del capitolo.

Colonne:
- **Nota**: chiave della nota a piè di pagina nel file del capitolo (la numerazione stampata è per ordine di apparizione).
- **Fonte**: voce di `modules/*/sources.yml` (modulo, numero d'ordine del `claim` nel file) e/o URL ufficiale.
- **Controllato**: data dell'ultima lettura della pagina ufficiale per il libro. "2026-12-28 (rilettura)" significa che una persona o un agente ha riaperto la pagina per questo capitolo (via un agente di fetch, risposta registrata sotto); "2026-12-22 (ereditata)" significa che si fida del lavoro del modulo e che il capitolo non l'ha riaperta.
- **Stato**: `riletto` (confermato oggi, parola per parola sul senso), `ereditato` (confermato dal modulo, non riletto), `non verificato` (il modulo o la pagina non lo confermano; il testo lo dice), `nostro` (analogia o finzione, non porta fatti).

Stato complessivo del capitolo: nessuna revisione indipendente ancora (Fase 2).

## Tabella

| # | Affermazione nel capitolo | Nota | Fonte | Controllato | Stato |
|---|---|---|---|---|---|
| 1 | L'account è il livello più alto; vi si gestiscono identità e accessi, workspace, metastore, utilizzo | account | 01 #1; https://docs.databricks.com/aws/en/getting-started/overview | 2026-12-28 (rilettura) | riletto |
| 2 | Un account può contenere più workspace e più metastore | account | 01 #1; stessa pagina | 2026-12-28 (rilettura) | riletto |
| 3 | Il workspace è l'ambiente di collaborazione (ingestion, esplorazione, job, ML) | workspace | 01 #2; stessa pagina | 2026-12-22 (ereditata) | ereditato |
| 4 | Un metastore può essere collegato a più workspace della stessa region | metastore | 01 #3; stessa pagina | 2026-12-28 (rilettura) | riletto |
| 5 | Indirizzo a tre livelli `catalog.schema.oggetto` | tre-livelli | 01 #3; stessa pagina | 2026-12-28 (rilettura) | riletto |
| 6 | Il control plane è fatto dei servizi gestiti da Databricks nel suo account; l'app web ne fa parte | control | 01 #4; stessa pagina | 2026-12-28 (rilettura) | riletto |
| 7 | Serverless compute plane nell'account Databricks; classic compute plane nell'account cloud del cliente | plane | 01 #5; stessa pagina | 2026-12-28 (rilettura) | riletto. Nota: la pagina letta è quella AWS; Azure e GCP non controllate |
| 8 | Con il serverless nulla è provisionato nell'account cloud del cliente; risorse gestite da Databricks | serverless-no-prov | 01 #11; https://docs.databricks.com/aws/en/compute/serverless/ | 2026-12-28 (rilettura) | riletto |
| 9 | Storage del workspace in due famiglie (file del workspace; dati di sistema), separate dai dati del cliente | storage | 01 #6; stessa pagina overview | 2026-12-28 (rilettura) | riletto |
| 10 | I volume organizzano e governano i dati non tabellari | volumi | 01 #9; https://docs.databricks.com/aws/en/getting-started/concepts | 2026-12-22 (ereditata) | ereditato |
| 11 | DBFS root e mount: pattern deprecato | dbfs | 01 #9; stessa pagina concepts | 2026-12-22 (ereditata) | ereditato |
| 12 | Non cancellare né modificare lo storage di un workspace classic: non è recuperabile | no-delete | 01 #7; overview | 2026-12-22 (ereditata) | ereditato |
| 13 | Il serverless è versionless e gira sull'ultimo runtime | serverless | 01 #11; compute/serverless | 2026-12-28 (rilettura) | riletto |
| 14 | Il serverless è disponibile di default nella maggior parte dei workspace | serverless | 01 #11; compute/serverless | 2026-12-22 (ereditata) | ereditato |
| 15 | Per i job Databricks raccomanda il serverless per tutti i task | job-serverless | 01 #17; https://docs.databricks.com/aws/en/jobs/run-serverless-jobs | 2026-12-22 (ereditata) | ereditato |
| 16 | Sul classic si raccomanda la modalità standard salvo funzioni non supportate | access-mode | 01 #14, #34; compute/configure; compute/use-compute | 2026-12-22 (ereditata) | ereditato |
| 17 | SQL warehouse serverless: avvio tipico 2-6 secondi; pro e classic: circa 4 minuti | warehouse | 01 #16; https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types | 2026-12-28 (rilettura) | riletto |
| 18 | Il lakehouse unisce i vantaggi di data lake e data warehouse; Delta Lake e Unity Catalog come tecnologie chiave | lakehouse | 01 #8; https://docs.databricks.com/aws/en/lakehouse/ | 2026-12-28 (definizione) / 2026-12-22 (tecnologie) | riletto / ereditato |
| 19 | La piattaforma serve più carichi (BI, data engineering, ML) su dati governati; "una sola copia dei dati" NON è sulla pagina | lakehouse-correct | 01 #30 (`corrected`) | 2026-12-22 (ereditata) | ereditato (correzione dichiarata nel testo) |
| 20 | Free Edition: senza costi, per studenti, docenti, hobbisti | free | 00 #1; https://docs.databricks.com/aws/en/getting-started/free-edition | 2026-12-22 (ereditata) | ereditato |
| 21 | Free Edition: solo serverless, compute personalizzato non supportato, uso non commerciale | free-limits | 00 (limiti); https://docs.databricks.com/aws/en/getting-started/free-edition-limitations | 2026-12-28 (rilettura) | riletto |
| 22 | La pagina dei limiti non nomina CLI, bundle né catalogo `samples` (quindi non si sa se funzionano) | free-unknown | 00 (`unchecked`), 01 #28 (`unchecked`) | 2026-12-28 (rilettura) | **non verificato** (dichiarato nel testo) |
| 23 | Costo serverless: stimabile con `system.billing.usage`; ritardo fino a 24 ore | billing | 01 #12; compute/serverless | 2026-12-28 (rilettura) | riletto. Sfumatura: la pagina dice "analyze/see cost", la parola "estimate" è nel titolo della FAQ |
| 24 | Limiti serverless: R non supportato; solo Spark Connect (niente RDD); niente Scala/R nei notebook; niente Spark UI né log Spark; ANSI di default; fuso UTC di default | limiti | 01 #13; compute/serverless/limitations | 2026-12-22 (ereditata) | ereditato |
| 25 | Streaming su serverless: `AvailableNow` e `Once` (deprecato) sì; `ProcessingTime` e `Continuous` no | streaming | 01 #35; stessa pagina | 2026-12-22 (ereditata) | ereditato |
| 26 | Access mode classic: standard (isolamento Lakeguard) e dedicated; ML runtime o GPU portano a dedicated con la scelta automatica | access-mode | 01 #14, #34 | 2026-12-22 (ereditata) | ereditato |
| 27 | `samples.nyctaxi.trips` è l'esempio della documentazione; `DESCRIBE TABLE` con `DESC` abbreviazione | samples, describe | 01 #24, #40 | 2026-12-22 (ereditata) | ereditato. Non eseguito; disponibilità nel tuo workspace non verificata |
| 28 | Declarative Automation Bundles ex Databricks Asset Bundles, dal 16 marzo 2026 | rename | 01 #38; https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles | 2026-12-28 (rilettura) | riletto |
| 29 | Nessun lab è stato eseguito su un workspace | (testo) | stato noto al 2026-12-22, vedi `docs/VERIFICATION.md` e `module.yml` (`lab_tested: false`) | 2026-12-28 | dichiarato |
| 30 | Dante, Inferno I 1-3 e 13-15; terzine "Rifacimento" | dante1, dante2, canti | `docs/CANTI.md` (verso aperto su it.wikisource.org il 2026-12-22) | 2026-12-22 (ereditata) | ereditato; versi non riaperti in questa fase |
| 31 | Analogia plancia e sala macchine; "casa in affitto, casa di proprietà"; Gigi, il manager, `final_v2_DEFINITIVO` | (nessuna) | nostra | n/a | nostro (non porta fatti) |

## Rilettura del 2026-12-28 (registrata)

Pagine riaperte da un agente di fetch (non da chi ha scritto il capitolo), con richiesta di rispondere CONFIRMED / PARTLY / NOT FOUND citando al massimo 12 parole. Esito: tutte le richieste CONFIRMED; differenze solo di formulazione (benefici/vantaggi, "multiple" invece di "several", la pagina AWS nomina AWS dove noi scriviamo "account cloud", "estimate" solo nel titolo della FAQ, "only" non presente per l'uso non commerciale: la pagina dice che le Free Edition sono "meant for non-commercial use" e non devono essere usate per scopi commerciali). Pagine: overview (titolo attuale "Databricks high-level architecture"), compute/serverless, free-edition-limitations, lakehouse, sql-warehouse/warehouse-types, release-notes/dev-tools/bundles (aggiornata a novembre 2026 secondo l'intestazione).

Limite di questo controllo: l'agente è un lettore indipendente di una pagina ma non ha eseguito nulla; e noi non abbiamo confrontato testo per testo con il browser. Per le righe `ereditato` non c'è nuova lettura.

## Schema da copiare nei capitoli successivi
1. Scrivi il capitolo mettendo la nota accanto a ogni fatto.
2. Elenca ogni fatto in una riga come sopra, con il numero d'ordine del `claim` nel `sources.yml` del modulo.
3. Se la riga è `ereditata`, decidi se basta: i fatti che possono cambiare (nomi, limiti, anteprime) si rileggono sempre.
4. Un fatto senza fonte non esce: si toglie o si apre una pagina ufficiale nuova e si registra qui.
