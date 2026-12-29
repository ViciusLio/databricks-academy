# Progetto: bundle modulari e un solo file di configurazione

Stato: **progetto, in parte provato.** Scritto il 2026-12-29 dopo la richiesta del proprietario di avere (1) un bundle per ogni modulo, usabile a pezzi, con il bundle completo alla fine, e (2) un solo file di configurazione generico che lo studente compila una volta. I nomi delle tabelle restano fissi dentro i moduli (decisione del proprietario).

## Perché

Oggi ogni lab è un bundle a sé e un generatore li unisce nel bundle grande. Lo studente deve passare a mano `--var`, profilo e catalogo a ogni comando, e il bundle grande si sceglie con i parametri del generatore. Gli schemi per livello (`bronze`, `silver`, `gold_*`) sono condivisi da più moduli, quindi non possono essere dichiarati da ciascun modulo.

## Provato su un workspace vero (2026-12-29, Free Edition, CLI 1.14.0)

| # | Prova | Esito |
|---|---|---|
| 1 | Un bundle di base dichiara `dev_landing` e `dev_bronze` | ok, 2 schemi creati |
| 2 | Il lab 04 standalone (che dichiara gli stessi schemi) viene distribuito sopra | **fallisce**: `SCHEMA_ALREADY_EXISTS` ("Schema 'dev_bronze' already exists"). Due bundle non possono dichiarare lo stesso schema |
| 3 | Modulo 04 senza dichiarazioni di schema, che usa i nomi `${var.env_prefix}landing` e `${var.env_prefix}bronze` | il deploy ha creato solo job e volume; il job è `TERMINATED SUCCESS` (circa 70 s) |
| 4 | `bundle destroy` solo del modulo | cancellati job e volume; gli schemi della base restano. **Resta anche la tabella scritta dal modulo (`dev_bronze.partner_orders`)** |
| 5 | `bundle destroy` della base | cancellati gli schemi (e la tabella dentro) |

Cosa stabilisce: un **bundle di base** deve possedere gli schemi condivisi e i moduli devono usarli **per nome**, non come risorse del bundle. Conseguenze: la base si distribuisce prima e si distrugge per ultima; un modulo distrutto lascia le sue tabelle nello schema condiviso, quindi ogni modulo ha bisogno di un passo di pulizia documentato (un job `cleanup` o un elenco di `DROP TABLE`).

## Forma

```
academy.config.yml            l'unico file che lo studente modifica (nella repo c'è un file di esempio con soli segnaposti)
base/                         bundle: catalogo, prefisso ambiente, schemi per livello (dichiarati una volta)
modules/NN-slug/lab/          bundle per modulo: usa gli schemi per nome, possiede job, pipeline e volumi
build/                        generato: il bundle completo (i moduli scelti), come oggi
scripts/academy_config.py     legge academy.config.yml e scrive ciò che serve a ogni bundle
```

### Il file di configurazione

Quattro blocchi, ciascuno già compilato con il valore consigliato e due righe di spiegazione che lo studente può cancellare:

1. `workspace`: profilo, catalogo (`workspace` su Free Edition), prefisso ambiente (`dev_`, vuoto in prod).
2. `schemas`: nomi dei livelli (`landing`, `bronze`, `silver`, `gold_<dominio>`). Rinomina o cancella un livello che non vuoi.
3. `governance`: nomi dei tag (`domain`, `owner`, `classification`, `pii`), proprietario, gruppo che può leggere il gold. `account users` esiste su Free Edition (i grant del modulo 02 sono riusciti); gli altri gruppi sono ignoti.
4. `modules`: quali moduli includere.

I nomi delle tabelle **non** stanno nel file.

### Come i valori arrivano ai bundle

La pagina delle variabili documenta due modi che non richiedono `--var` a ogni comando: il file `.databricks/bundle/<target>/variable-overrides.json` (letto da `validate`, `deploy` e `run`; la pagina dice di usare lo stesso metodo al deploy e all'esecuzione) e le variabili d'ambiente `BUNDLE_VAR_<nome>` ([Substitutions and variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables), letta il 2026-12-29). Lo script scrive il file di override in ogni cartella di bundle; è generato, ignorato da git e non contiene segreti. Il profilo non è una variabile: come impostarlo da file invece che con `--profile` è ancora da provare (candidati: `workspace.profile` nel target, oppure `DATABRICKS_CONFIG_PROFILE`).

## Ordine del lavoro

1. Formato del file di configurazione e `scripts/academy_config.py`, con un test che legge il file di esempio. Senza toccare i lab.
2. Bundle `base/` (schemi una volta). Prova: deploy e destroy. **Fatto il 2026-12-29**: cinque schemi creati con i nomi del file di configurazione e senza `--var`; il destroy li ha tolti (riga 21 del log).
3. Spostare i moduli su "usa gli schemi per nome", una PR per gruppo (**04, 08, 15, 05, 06 e 99 fatti il 2026-12-29**, righe 22-28 del log): prima 04, 08, 15 (provati oggi), poi 05 e 06 (pipeline: i nomi degli schemi vanno nella `configuration` della pipeline, come nella PR 18), poi 99.
4. Il generatore legge lo stesso file e costruisce il bundle completo; i vecchi parametri restano come ripiego finché il nuovo percorso non è provato.
5. Aggiornare la guida di deploy e la pagina pilota; aggiungere il passo di pulizia al README di ogni modulo.

## Da provare prima di scrivere codice

- Provato il 2026-12-29 (`bundle validate`, senza deploy): un `variable-overrides.json` nella cartella di un modulo prevale sui `variables` del target e sul default (catalogo e `env_prefix` risolti coi valori del file, schemi `zz_bronze` e `zz_landing`). Provato lo stesso giorno con `deploy` e `run` veri (riga 33 del log): lo leggono entrambi.
- Profilo: provato con la variabile d'ambiente `DATABRICKS_CONFIG_PROFILE` (citata nella [pagina di autenticazione unificata](https://docs.databricks.com/aws/en/dev-tools/auth/unified-auth), letta il 2026-12-29): deploy e run funzionano senza `--profile` (riga 33 del log). Senza alcun profilo la CLI ripiega sul profilo predefinito della macchina (riga 34): non lanciare mai comandi senza profilo. Il profilo non va in un file della repo.
- Due moduli distribuiti in sequenza sulla stessa base, poi distrutti nell'ordine sbagliato (prima la base): cosa resta?
- Un modulo con pipeline (06) con gli schemi che arrivano dalla base.
