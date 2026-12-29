# Percorso pilota (primo gruppo di studenti)

Stato: **un primo percorso prudente, non una promessa.** È costruito solo su ciò che è stato eseguito davvero il 2026-12-29 (vedi `docs/LAB_TEST_LOG.md`) e dichiara cosa non è ancora provato. Ciò che è "non eseguito" può fallire. Segnalaci cosa vedi.

## Prima di cominciare (ognuno, sul proprio account)

1. Crea il tuo workspace **Databricks Free Edition** (non uno aziendale: uno aziendale ha rifiutato la creazione del job nella nostra prima prova, errore 403). La Free Edition è per uso non commerciale: se il gruppo è di lavoro, controlla le condizioni ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Installa la CLI di Databricks, Python 3.10+ e `uv`, e controlla che **`uv` sia nel PATH** del terminale da cui fai il deploy (un deploy è fallito su `uv build --wheel` quando mancava).
3. Crea il tuo profilo CLI (modulo 00) e usa il tuo nome di profilo al posto di `<your-profile>`.
4. Il catalogo scrivibile su Free Edition era **`workspace`** (`main` non esisteva). Controlla il tuo con `databricks catalogs list --profile <your-profile>` e passalo con `--var="catalog=<your-catalog>"`.
5. La CLI può non stampare `Deployment complete!`. Un deploy che finisce senza errori va bene.

## Il percorso

| Passo | Moduli | Stato |
|---|---|---|
| 1. Subito | 00 Welcome, 01 Platform, 03 Delta, 09 DABs 101, 10 DABs advanced | il job a catena del bundle unico è finito con successo per il proprietario (nessun dettaglio per modulo registrato); il 00 anche da solo |
| 2. Subito | 02 Unity Catalog | deploy e grant (`account users`) riusciti; il lab non è stato percorso passo per passo |
| 3. Aspetta qualche giorno | 04 Ingestion, 08 Transformations, 15 Sharing | sono girati nella catena **prima** che la fase 2 dei nomi cambiasse i loro schemi: da allora non eseguiti |
| 4. Parti dopo l'unione della correzione | 05 Pipelines, 06 Medallion, 07 Orchestration | 05 e 06 sono girati il 2026-12-29 dopo la correzione dei nomi (pipeline COMPLETED; job 06 due volte); 07 non eseguito; 05 e 07 restano fuori dalla catena di proposito |
| 5. Solo lettura | 11, 12, 13 (CI/CD, audit, sicurezza e costi) | richiedono funzioni da account (service principal, system tables); la Free Edition non ha la console account |
| 6. Solo lettura | 14 Genie, 16 Governance, 17 Fabbrica agentica | mai eseguiti; `genie_agents` richiede la CLI 1.29.0 o successiva; Genie è gratuito per gli utenti fino al 31 gennaio 2027, il prezzo dopo non è dichiarato; il 17 ha una parte offline (passi 1-4) |
| 7. Più avanti | 99 Capstone | richiede lo slot della pipeline e i nomi della fase 2 |

## Come lavorare

- Un modulo alla volta: leggi slide e pagina di teoria, poi `lab/README.md`.
- Fai il deploy solo su `-t dev`. Mai `prod` su un workspace condiviso.
- Finito un modulo, esegui `databricks bundle destroy -t dev --profile <your-profile>` (con lo stesso `--var` del deploy). Cancella job, pipeline, schemi e volumi dichiarati, e **i dati dentro possono andare persi**.

## Cosa rimandarci

Per ogni comando che fallisce o ti sorprende: il comando (senza host, token o mail), il testo **esatto** dell'errore, la versione della CLI (`databricks -v`) e cosa ti aspettavi. Anche i successi servono: "eseguito, finito in circa N secondi" conta. Il proprietario li raccoglie in `docs/LAB_TEST_LOG.md`; solo lui segna un modulo come provato.
