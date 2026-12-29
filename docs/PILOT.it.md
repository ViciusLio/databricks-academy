# Percorso pilota (primo gruppo di studenti)

Stato: **un primo percorso prudente, non una promessa.** È costruito solo su ciò che è stato eseguito davvero il 2026-12-29 (vedi `docs/LAB_TEST_LOG.md`) e dichiara cosa non è ancora provato. Ciò che è "non eseguito" può fallire. Segnalaci cosa vedi.

## Prima di cominciare (ognuno, sul proprio account)

1. Crea il tuo workspace **Databricks Free Edition** (non uno aziendale: uno aziendale ha rifiutato la creazione del job nella nostra prima prova, errore 403). La Free Edition è per uso non commerciale: se il gruppo è di lavoro, controlla le condizioni ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Installa la CLI di Databricks, Python 3.10+ e `uv`, e controlla che **`uv` sia nel PATH** del terminale da cui fai il deploy (un deploy è fallito su `uv build --wheel` quando mancava).
3. Crea il tuo profilo CLI (modulo 00) e usa il tuo nome di profilo al posto di `<your-profile>`.
4. Il catalogo scrivibile su Free Edition era **`workspace`** (`main` non esisteva). Controlla il tuo con `databricks catalogs list --profile <your-profile>` e scrivilo nel file di configurazione (sezione seguente).
5. La CLI può non stampare `Deployment complete!`. Un deploy che finisce senza errori va bene.

## Da fare una volta: il file di configurazione e il bundle base

I moduli che usano la base (vedi la tabella sotto) condividono cinque schemi di livello che il bundle `base/` crea una sola volta. Compili un file, non una pila di flag `--var`.

1. Copia `academy.config.example.yml` in `academy.config.yml` (la copia è ignorata da git). Sostituisci i segnaposto: `<your-profile>`, `<your-name>` e il catalogo, se il tuo non è `workspace`. Il file contiene solo nomi: mai un host, un token o una password.
2. Esegui `python scripts/academy_config.py --apply`. Scrive dei file `variable-overrides.json` che la CLI legge in `validate`, `deploy` e `run` ([docs sulle variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)). Un `--var` sulla riga di comando vince sempre su quel file.
3. Il profilo **non** è nel file di configurazione: ogni comando porta ancora `--profile <your-profile>`. Invece di scriverlo ogni volta puoi impostare nel terminale la variabile d'ambiente `DATABRICKS_CONFIG_PROFILE` col nome del tuo profilo (provato, riga 33 del log). Non lanciare mai un comando senza nessuno dei due: la CLI usa allora il profilo predefinito della tua macchina, che può essere un altro workspace (riga 34 del log).
4. Fai prima il deploy di `base/`: `databricks bundle deploy -t dev --profile <your-profile>` dalla cartella `base/`. Poi i moduli che vuoi, uno alla volta, ciascuno dalla propria cartella `lab/`.

Due bundle che dichiarano lo stesso schema falliscono con `SCHEMA_ALREADY_EXISTS` (provato, riga 18 del log). Per questo solo `base/` dichiara gli schemi di livello.

## Quali moduli usano la base

| Gruppo | Moduli | Significato |
|---|---|---|
| Usano la base | 04, 08, 15, 05, 06, 99 | uniti, e ciascuno è stato eseguito su un workspace Free Edition dopo la modifica (righe 22-28 del log; i passi SQL di condivisione del 15 e il passo 8 e prod del 99 non sono stati eseguiti) |
| Autonomi | 00, 01, 02, 03, 07, 09, 10 | dichiarato dal lab stesso, come prima (schemi sandbox propri); non hanno bisogno di `base/` |

I moduli 11-14, 16 e 17 sono solo lettura nel pilota (vedi il percorso), quindi non rientrano in questa scelta.

## Il percorso

| Passo | Moduli | Stato |
|---|---|---|
| 1. Subito | 00 Welcome, 01 Platform, 03 Delta, 09 DABs 101, 10 DABs advanced | il job a catena del bundle unico è finito con successo per il proprietario (nessun dettaglio per modulo registrato); il 00 anche da solo |
| 2. Subito | 02 Unity Catalog | deploy e grant (`account users`) riusciti; il lab non è stato percorso passo per passo |
| 3. Dopo il deploy della base | 04 Ingestion, 08 Transformations, 15 Sharing | usano gli schemi della base per nome; ciascuno è stato eseguito da solo su Free Edition (righe 22-25 del log; i passi SQL di condivisione del 15 non sono stati eseguiti) |
| 4. Pipeline | 05 Pipelines, 06 Medallion, 07 Orchestration | 05 e 06 usano la base (righe 26, 27 del log: run finiti, poi pulizia). 07: autonomo, non eseguito. La Free Edition consente una sola pipeline attiva per tipo: fai 05, 06 o 99 uno alla volta e fai il destroy prima del successivo |
| 5. Solo lettura | 11, 12, 13 (CI/CD, audit, sicurezza e costi) | richiedono funzioni da account (service principal, system tables); la Free Edition non ha la console account |
| 6. Solo lettura | 14 Genie, 16 Governance, 17 Fabbrica agentica | mai eseguiti; `genie_agents` richiede la CLI 1.29.0 o successiva; Genie è gratuito per gli utenti fino al 31 gennaio 2027, il prezzo dopo non è dichiarato; il 17 ha una parte offline (passi 1-4) |
| 7. Più avanti | 99 Capstone | usa la base (riga 28 del log); richiede lo slot della pipeline, quindi prima il destroy di 05 o 06 |

## Come lavorare

- Un modulo alla volta: leggi slide e pagina di teoria, poi `lab/README.md`. Il README di un modulo che usa la base lo dice e ha il suo passo di pulizia.
- Fai il deploy solo su `-t dev`. Mai `prod` su un workspace condiviso.
- Finito un modulo, esegui `databricks bundle destroy -t dev --profile <your-profile>` dalla sua cartella `lab/` (con gli stessi `--var`, se ne hai usati). Per un modulo che usa la base, destroy toglie il job e il volume o il wheel ma **lascia le tabelle che ha scritto** negli schemi della base (provato, righe 20 e 23-25 del log). Per i moduli con pipeline (05, 06, 99) il destroy toglie la pipeline, i job e il volume ma lascia anche le tabelle e le viste della pipeline (righe 26-28 del log). Cancellale come le elenca il README del modulo (`DROP TABLE` nell'editor SQL; nei test si è usato `databricks tables delete`).
- Ordine di pulizia: prima i moduli, `base/` per ultimo. Il destroy di `base/` cancella i cinque schemi di livello **e ogni tabella dentro**.
- Moduli autonomi: destroy cancella gli schemi e i volumi che dichiarano, e **i dati dentro possono andare persi**. Gli schemi creati solo da uno script di job (per esempio `dev_sandbox_*`) restano: cancellali tu.
- Se un nuovo deploy dopo un destroy salta dei file (il job non legge un file di `src/`), cancella la cartella `.databricks/bundle/dev/sync-snapshots` in quel lab e rifai il deploy. Visto una volta (riga 22 del log), causa non provata oltre allo stato locale vecchio.

## Cosa rimandarci

Per ogni comando che fallisce o ti sorprende: il comando (senza host, token o mail), il testo **esatto** dell'errore, la versione della CLI (`databricks -v`) e cosa ti aspettavi. Anche i successi servono: "eseguito, finito in circa N secondi" conta. Il proprietario li raccoglie in `docs/LAB_TEST_LOG.md`; solo lui segna un modulo come provato.
