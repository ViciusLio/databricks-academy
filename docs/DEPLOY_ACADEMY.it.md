# Deploy dell'intera Academy su Databricks Free Edition

English: [DEPLOY_ACADEMY.md](DEPLOY_ACADEMY.md)

**Nulla di quanto scritto in questa guida, in `academy-bundle/` o in `scripts/build_academy_bundle.py` è stato eseguito su un workspace.** I comandi sono scritti dalle docs ufficiali
(riletta il 2026-12-28) e i file generati sono stati controllati solo offline contro lo schema JSON della CLI. Le righe "Atteso" sono ciò che le docs fanno prevedere, non output incollato.
Il tuo primo run vero e l'esperimento. Annota cosa succede in [LAB_TEST_LOG.md](LAB_TEST_LOG.md), bene o male che vada.

**L'avvertenza onesta.** Le pagine di Free Edition non dicono se la Databricks CLI e i bundle (Declarative Automation Bundles) funzionino su Free Edition
([Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition), [limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
Il passo 6, lo smoke test, è il modo per scoprirlo. Se fallisce, fermati li: il resto della guida non funzionerebbe nemmeno, e puoi aprire una issue con il testo dell'errore.

Se funziona ottieni un solo bundle che fa il deploy dei lab dell'Academy come job, pipeline, schemi e volumi, uno schema per modulo, con nomi che non si scontrano mai.
Com'e costruito e cosa cambia: [academy-bundle/README.md](../academy-bundle/README.md). Cosa ci sta e cosa no: [FREE_EDITION.md](FREE_EDITION.md) (sezione finale in italiano).

Ogni comando CLI qui sotto ha `--profile <your-profile>`: sostituisci il segnaposto con il nome del profilo che crei al passo 4. Mai token, host o nomi di profilo in un file del repository.
`<workspace-url>` e l'indirizzo del tuo workspace nel browser.

---

## 1. Iscriviti a Free Edition

1. Vai alla pagina di iscrizione indicata in [Sign up for Databricks Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) e scegli un metodo.
   La pagina dei limiti cita email OTP, Google e Microsoft ([limiti amministrativi](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#administrative-limitations)).
2. Free Edition è per uso non commerciale ([limiti aggiuntivi](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations#additional-limitations)). Studiare va bene; il lavoro per clienti no.
3. Apri il workspace e copia il suo indirizzo: è il tuo `<workspace-url>`.
4. Leggi una volta la [pagina dei limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations), con il caffe in mano. Le cinque righe che contano:
   solo serverless; un solo SQL warehouse (2X-Small); al massimo 5 task di job in parallelo per account; una sola pipeline attiva per tipo; nessuna console account.

## 2. Trova il catalogo dove scrivere

Serve **un catalogo esistente** in cui puoi creare schemi (`USE CATALOG` e `CREATE SCHEMA`). Il bundle unico usa `workspace` come default (il catalogo in cui abbiamo potuto scrivere nel primo test su Free Edition; le pagine che abbiamo letto non nominano i tuoi cataloghi, quindi controlla Catalog nel workspace). I lab singoli dei moduli 04, 05, 06, 08, 15 e 99 usano `workspace` come default; gli altri lab singoli usano ancora `main`.
Apri Catalog nel workspace, scegli un catalogo utilizzabile e annota il nome: lo passi come `catalog` al passo 7. Gli schemi sono creati dal bundle e dai job, uno per modulo:
I moduli 04, 05, 06, 08, 15 e 99 scrivono in schemi per livello, dichiarati una volta e condivisi: `<env_prefix>landing`, `<env_prefix>bronze`, `<env_prefix>silver`, `<env_prefix>gold_sales`, `<env_prefix>gold_shared` (per esempio `dev_bronze` nel target `dev`, `bronze` in `prod`). Gli altri moduli scrivono ancora in uno schema ciascuno, `<env_prefix>sandbox_mNN`, per esempio `dev_sandbox_m03`. I nomi seguono lo [standard dei nomi](NAMING_STANDARD.it.md).

## 3. Installa la CLI e il resto

Docs: [Install or update the Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install). Scegli il tuo sistema:

```powershell
winget install Databricks.DatabricksCLI
```
macOS (Homebrew, come da docs): `brew tap databricks/tap`, poi `brew trust databricks/tap` (Homebrew 6.0.0 e successivi), poi `brew install databricks`.
Linux o WSL: `curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh` (le docs consigliano di leggere prima lo script).

Apri un terminale **nuovo** e controlla:

```powershell
databricks -v
```
Atteso: un numero di versione. Usa una release recente: le docs citano chiavi e comandi che richiedono versioni più nuove del minimo per i bundle (v0.218.0), e il modulo 13 richiede la 1.14.0 o successiva.

Servono anche Python 3.10 o successivo con i requisiti del repo (per generatore e validatore) e `uv` per il modulo 08 (il lab costruisce la wheel con `uv build --wheel`; vedi il README di quel lab):

```powershell
pip install -r requirements.txt
```

## 4. Login con un profilo con nome

Docs: [Authentication for the Databricks CLI, OAuth user-to-machine](https://docs.databricks.com/aws/en/dev-tools/cli/authentication#oauth-user-to-machine-u2m-authentication).

```powershell
databricks auth login --host <workspace-url> --profile <your-profile>
```
Atteso: si apre il browser, fai il login, il terminale conferma. Potrebbe proporti un nome di profilo: accettalo o scrivi il tuo. Poi elenca i profili:

```powershell
databricks auth profiles -o text
```
Atteso: compare il nome del tuo profilo. Il token sta nell'archivio sicuro del sistema operativo, non in un file di questo repo (docs: "Token storage").
Non aprire né incollare `~/.databrickscfg` da nessuna parte. Se il browser non si apre, le docs descrivono un login con device code per macchine senza browser; richiede una CLI più nuova e un'impostazione da admin, quindi potrebbe non essere disponibile.

## 5. Costruisci il bundle

I lab restano in `modules/`; lo script li assembla in `academy-bundle/build/` (non committato). Nulla qui parla con Databricks.

```powershell
python scripts/build_academy_bundle.py --tier core --pipeline 05
```
Atteso: `built 11 modules into ...\academy-bundle\build (pipeline slot: 05)` e una riga che dice che il modulo 06 è stato saltato (una pipeline alla volta, vedi sotto).
Leggi `academy-bundle/build/BUILD_REPORT.md`: elenca, modulo per modulo, cosa è stato riusato, rinominato e scartato.

| Cosa vuoi | Comando |
|---|---|
| Moduli 00-10 e 15, pipeline del modulo 05 | `python scripts/build_academy_bundle.py --tier core --pipeline 05` |
| Come sopra, ma la pipeline medallion (06) al posto della 05 | `python scripts/build_academy_bundle.py --tier core --pipeline 06` |
| Moduli 11-14 (chiedono di più al workspace, vedi matrice) | `python scripts/build_academy_bundle.py --tier ops` |
| Il capstone | `python scripts/build_academy_bundle.py --tier capstone` (sceglie da solo la pipeline 99; `--pipeline 99` è facoltativo) |
| Tutto, per testare i limiti apposta | `python scripts/build_academy_bundle.py --tier all --pipeline all` |

Perche una pipeline sola di default: la pagina dei limiti dice "One active pipeline per pipeline type" e non definisce "active". Se una pipeline deployata ma ferma conti o no e **ignoto**.
Costruisci con `--pipeline all` più avanti per scoprirlo, e annotalo. Deploya un tier alla volta: i tier sono bundle diversi (`academy_core`, `academy_ops`, ...); costruire `all` dopo `core` proverebbe a ricreare gli stessi job.

### Costruisci dal file di configurazione

Se hai compilato `academy.config.yml` (copia di `academy.config.example.yml`, vedi `scripts/academy_config.py`), puoi saltare le scelte sopra:

```powershell
python scripts/build_academy_bundle.py --config academy.config.yml
```
- Il file è usato di default se esiste nella radice del repo; senza, la build funziona come prima.
- `modules` sceglie i moduli. Tra i moduli con pipeline (05, 06, 12, 99) solo il primo elencato prende l'unico slot pipeline di Free Edition; gli altri sono segnalati come saltati.
- `workspace.catalog`, `workspace.env_prefix` e i nomi in `schemas` diventano i default delle variabili del bundle (e del target `dev`). I valori di governance diventano default solo se un modulo costruito dichiara una variabile per loro; altrimenti `BUILD_REPORT.md` dice che sono stati ignorati.
- Se passi anche `--tier`, `--pipeline` o `--with-cluster-policy`, decidono i flag i moduli e `BUILD_REPORT.md` lo dice.
- Il profilo del file non viene mai scritto nel bundle. La build scrive anche `.databricks/bundle/dev/variable-overrides.json` (solo variabili dichiarate dal bundle; `--no-overrides` lo salta).
- Non viene deployato nulla: `bundle validate` e `bundle deploy` restano con `--profile <your-profile>`.

## 6. Smoke test: l'hello job del modulo 00 (qui scopri se la CLI funziona)

Usa il piccolo lab originale, non il bundle grande. Se qualcosa si rompe, vuoi il sospettato più piccolo possibile.

```powershell
cd modules/00-welcome/lab
```
```powershell
databricks bundle validate -t dev --profile <your-profile>
```
Atteso (docs: [bundle validate](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-validate)): riepilogo con nome, target, host, utente e percorso, poi `Validation OK!`.

```powershell
databricks bundle deploy -t dev --profile <your-profile>
```
Atteso: il deploy finisce senza errori. Le versioni più vecchie della CLI stampano `Deployment complete!`; nel nostro primo test con la CLI 1.14 non è comparso. Il job ha il prefisso di sviluppo `[dev <tuo nome breve>]` ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes#development-mode)).

```powershell
databricks bundle run hello_job -t dev --profile <your-profile>
```
Atteso: un URL di run, poi successo; il log del task stampa il saluto.

Se i tre passi sono andati: CLI e bundle funzionano sul tuo workspace Free Edition. Annotalo. Se uno e fallito: copia il testo **esatto** dell'errore nel log e fermati. Non indovinare una soluzione a memoria: la fonte sono le docs.

Pulisci lo smoke test (l'ambito di destroy e spiegato al passo 12):

```powershell
databricks bundle destroy -t dev --profile <your-profile>
```
```powershell
cd ../../..
```

## 7. Imposta il catalogo (e il resto) con le variabili

Le variabili sono valori di deploy ([Substitutions and variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables#set-a-variables-value)). Tre modi documentati: `--var="nome=valore"` sul comando,
una variabile d'ambiente `BUNDLE_VAR_<nome>`, oppure le `variables` di un target. Il bundle grande ha queste, tutte con default (vedi `academy-bundle/build/databricks.yml`):

| Variabile | Default | Significato |
|---|---|---|
| `catalog` | `workspace` | l'unico catalogo di tutti i moduli |
| `env_prefix` | `dev_` (dev) / vuoto (prod) | prefisso di ogni schema: schemi per livello (`dev_bronze`) e `<env_prefix>sandbox_mNN` per i moduli non ancora spostati; nessun nome utente |
| `m03_row_count`, `m08_row_count`, `m09_row_count`, `m10_rows` | `"1000"` (prod `"5000"`) | numero di righe sintetiche |
| `m02_reader_group` | `account users` | gruppo che riceve i grant di lettura nel modulo 02; su Free Edition potrebbe non esistere (ignoto), cambialo se il deploy si lamenta |
| `m07_alert_email` | `data-team@example.com` | non porta da nessuna parte; metti il tuo indirizzo |
| altre (`m00_greeting`, `m04_batch`, ...) | il default del lab | |

Esempio: `--var="catalog=<your-catalog>" --var="m07_alert_email=<your-email>"`. Nota: le variabili sono fissate al deploy; per cambiare un valore, rifai il deploy ([nota nelle docs](https://docs.databricks.com/aws/en/dev-tools/bundles/variables#set-a-variables-value)).
Tieni gli **stessi** flag `--var` su ogni comando (validate, deploy, run, destroy), oppure imposta una volta le variabili `BUNDLE_VAR_`.

## 8. Valida il bundle grande

```powershell
cd academy-bundle/build
```
```powershell
databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Atteso: riepilogo e `Validation OK!`. Avvisi su proprieta sconosciute vorrebbero dire che lo schema della tua CLI differisce da quello che abbiamo usato (v1.14.0): aggiorna prima la CLI.
Anteprima facoltativa di ciò che il deploy creerebbe (documentata, ma funzione più recente: controlla `databricks bundle plan -h` sulla tua versione):

```powershell
databricks bundle plan -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```

## 9. Deploy

```powershell
databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Cosa dicono le docs della modalita development: prefissa i nomi delle risorse deployate con `[dev <short_name>]`, mette in pausa schedule e trigger (i moduli 07 e 99 hanno comunque una schedule in pausa) e abilita run concorrenti.
Il modulo 08 costruisce prima una wheel sulla tua macchina (`uv build --wheel`): se manca `uv`, il deploy fallisce li. Il deploy crea soltanto, non avvia job: non può toccare il limite di 5 task.
Guarda cosa esiste:

```powershell
databricks bundle summary -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Atteso: nome del bundle, target, elenco di job, pipeline, schemi e volumi con link (docs: [bundle summary](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-summary)).

## 10. Lancia il primo job, poi gli altri, uno alla volta

```powershell
databricks bundle run m00_hello_job -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Atteso: un URL di run, poi successo. Le chiavi dei job seguono lo schema `mNN_<chiave del job nel lab>`. Nei lab singoli le chiavi restano senza prefisso (`hello_job`, `explore_trips`, `delta_lifecycle`, `land_and_ingest`, `build_gold`). Ordine suggerito (ognuno aspetta il precedente; è lo stile Free Edition: una cosa alla volta):

| Ordine | Run | Cosa produce (schema `<env_prefix>sandbox_mNN`, o gli schemi per livello per 04, 05, 06, 08, 15, 99) |
|---|---|---|
| 1 | `m00_hello_job` | stampa un saluto (lo stesso job dello smoke test, ora dal bundle grande) |
| 2 | `m01_explore_trips` | un riepilogo della tabella di esempio `samples.nyctaxi.trips` |
| 3 | `m03_delta_lifecycle` | una tabella Delta tra create, merge, evolve, inspect |
| 4 | `m04_land_and_ingest` | file JSON nel volume `landing.partner_orders`, poi `bronze.partner_orders` con Auto Loader |
| 5 | `m05_generate_landing`, poi `bundle run m05_orders_pipeline`, poi `m05_apply_governance` | file di landing in `landing.web_feed`, poi l'update della pipeline (bronze, silver, `gold_sales`; solo se lo slot pipeline è 05), poi commenti di colonna e tag |
| 5b | `m06_medallion_run` (parametro del job `batch`: 1, poi 2) | landing, bronze, silver, `gold_sales`, `gold_shared`, commenti e tag (solo se lo slot pipeline è 06, vedi `--pipeline 06`) |
| 6 | `m07_daily_orders` | ingest, ramo condizionale, for-each sulle regioni (concorrenza 2), publish |
| 7 | `m08_orders_tx` | job con wheel: transform (`bronze.pos_orders`, `silver.pos_order`, `gold_sales.pos_daily_revenue`), check, poi commenti e tag |
| 8 | `m09_generate_data` | tabella di ordini sintetici |
| 9 | `m10_orders_pipeline` | schema + volume + generate + summarise |
| 10 | `m15_build_gold` | tabella `gold_sales.store_order` per il lab di sharing |

Il modulo 02 non ha job: schema e volume esistono dopo il deploy. I moduli 06, 12, 99 (pipeline), 11, 13, 14 stanno in altri tier o chiedono un altro `--pipeline`.
Per lanciare i semplici in fila senza cliccare c'è un job generato che li chiama **uno dopo l'altro**:

```powershell
databricks bundle run academy_chain -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Anche questo non e testato. Salta 05 (passo manuale della pipeline) e 07 (fan-out). Passa i parametri con `--params` (docs: [bundle run](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-run)) dove un job li ha, per esempio `batch` dei moduli 06 o 99.

## 11. Leggi i risultati

- L'output di `bundle run` finisce con lo stato del run e un URL. Aprilo per vedere ogni task e il suo log.
- `databricks bundle summary` (passo 9) da i link diretti a ogni risorsa.
- Tabelle e volumi: Catalog nel workspace, `<your-catalog>`, schema `dev_bronze`, `dev_silver`, `dev_gold_sales` e così via (moduli 04, 05, 06, 08, 15, 99) o `dev_sandbox_mNN` (gli altri).
- Il README di ogni modulo (`modules/<NN>-.../lab/README.md`) dice cosa guardare e quale output aspettarsi.
- Un task che fallisce è un dato, non un verdetto su di te. Copia il testo dell'errore nel log. Le ipotesi sbagliate costano quota; le domande giuste sono gratis.

## Cosa aspettarsi quando si tocca un limite

Cosa dice la pagina dei limiti ([inizio pagina](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)): se superi la quota, le risorse di calcolo del workspace vengono spente e restano non disponibili per il resto della giornata
(nei casi estremi, per il resto del mese); dati e impostazioni non vengono cancellati; riprendi quando il limite si azzera.
Quindi: smetti di lanciare cose per oggi, non rifare il deploy in loop, torna domani. Gli altri limiti (5 task concorrenti, una pipeline attiva per tipo, un warehouse 2X-Small) non hanno un testo d'errore documentato in quella pagina.
Quando ne tocchi uno, **scrivi il messaggio esatto nel log**. È la documentazione che manca, e puoi scriverla tu.

## 12. Ferma e pulisci

```powershell
databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"
```
Cosa dicono le docs ([bundle destroy](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#databricks-bundle-destroy)): cancella in modo permanente job, pipeline e artefatti (e altre risorse) deployati di quel bundle, target e workspace, e non si può annullare.
Chiede conferma; `--auto-approve` salta la domanda (non usarlo mentre impari).

Attenzione ai dati:

- **Schemi e volumi definiti come risorse del bundle** (moduli 02, 04, 05, 06, 08, 10, 15, 16, 17 e 99; gli schemi per livello `landing`, `bronze`, `silver`, `gold_*` sono dichiarati una volta e condivisi da ogni modulo che li usa) sono risorse del bundle: la pagina di `bundle destroy` elenca job, pipeline e artefatti e non nomina né schemi né volumi, quindi `destroy` probabilmente li elimina, ma va verificato eseguendo. Le pagine che abbiamo letto non dicono cosa succede alle tabelle dentro. `DROP SCHEMA` rifiuta per default uno schema non vuoto (`RESTRICT`)
  ([DROP SCHEMA](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-drop-schema)); se il destroy fallisca o faccia cascade e **ignoto**. Guarda cosa c'è dentro prima di fare destroy.
- **Schemi creati dagli script dei job** (tutti gli altri moduli, cioè esclusi 02, 04, 05, 06, 08, 10, 15, 16, 17 e 99) **non** sono risorse del bundle: `destroy` li lascia, con le loro tabelle. Toglili tu nell'editor SQL a fine lavoro, per esempio
  `DROP SCHEMA IF EXISTS <your-catalog>.dev_sandbox_m03 CASCADE;` (secondo la pagina citata, CASCADE fa un soft delete dello schema e dei suoi oggetti; i dati di tabelle managed e volumi restano per un periodo di recupero, 7 giorni di default). Controlla il nome due volte. Poi ricontrolla.
- La cartella `.databricks/` accanto a `databricks.yml` è stato locale; sta dentro la cartella `build/`, ignorata da git.
- I file deployati stanno nel workspace sotto il root path del bundle (default `~/.bundle/<nome bundle>/<target>`, secondo le docs del deploy). La pagina di destroy parla di job, pipeline e artefatti: guarda quella cartella dopo e cancella ciò che resta.
- Cambiare nome del bundle, target o workspace fa dimenticare alla CLI il legame con le risorse deployate ([docs del deploy](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands#bundle-target-and-identity)): prima destroy, poi cambia.

## 13. Registra cosa è successo

Apri [LAB_TEST_LOG.md](LAB_TEST_LOG.md) e aggiungi una riga per modulo: data, versione CLI, comando, risultato, testo dell'errore. Prima le prove, poi le conclusioni.
Il campo `lab_tested: true` nel `module.yml` di un modulo lo imposta **solo il proprietario**, dopo un run vero con le prove nel log. Non uno script, non un assistente AI, non la speranza.

---

## Se qualcosa va storto (elenco breve, non sostituisce le docs)

| Sintomo | Cosa controllare |
|---|---|
| `bundle validate` si lamenta di catalogo o variabile | i flag `--var` su quel comando; il nome del catalogo in Catalog |
| Il deploy fallisce sui permessi del gruppo `users` (target prod) | il gruppo è un'ipotesi copiata dai lab; modifica `permissions` del target `prod` nel file generato, oppure resta su `dev` |
| Il deploy fallisce sui grant del modulo 02 | `m02_reader_group` (default `account users`) potrebbe non esistere per te; passa un altro gruppo |
| Il deploy fallisce nel modulo 08 | `uv` e installato ed e nel PATH? |
| File mancanti nel workspace dopo il deploy | la build tiene `sync.include` per `resources/**` e `mNN/**`, perché le regole di `.gitignore` possono nascondere file alla sync ([sync include ed exclude](https://docs.databricks.com/aws/en/dev-tools/bundles/reference#include-and-exclude)); controlla i `.gitignore` sopra la cartella build |
| Una pipeline non parte | lo slot unico di pipeline; ferma l'altra e annota cosa dice il messaggio |
| Tutto si è fermato per oggi | il comportamento della quota qui sopra; domani è un altro giorno |

Pensiero finale: un deploy che fallisce con un errore chiaro è un buon primo appuntamento. Ti dice qualcosa di vero sull'altra parte.

---

## Il percorso modulare (bundle base + un modulo alla volta)

È un secondo modo di fare il deploy, accanto al bundle grande qui sopra. Invece di un bundle generato, fai il deploy di `base/` una volta e poi di un bundle di modulo alla volta. È stato eseguito su un workspace Free Edition per i moduli 04, 08, 15, 05, 06 e 99 ([LAB_TEST_LOG.md](LAB_TEST_LOG.md), righe 21-28). Anche i moduli 05, 06 e 99 (pipeline) usano ora la base (righe 26-28). I moduli 00, 01, 02, 03, 07, 09 e 10 sono autonomi, dichiarato dal lab stesso. Disegno e motivi: [DESIGN_MODULAR_BUNDLES.it.md](DESIGN_MODULAR_BUNDLES.it.md).

**1. Compila una volta il file di configurazione.** Copia `academy.config.example.yml` (radice del repo) in `academy.config.yml`, sostituisci i `<segnaposto>` e controlla il catalogo (`workspace` su Free Edition). Solo nomi: niente host, token o password. Poi:

```powershell
python scripts/academy_config.py --apply
```

Scrive `.databricks/bundle/dev/variable-overrides.json` in ogni bundle che dichiara quelle variabili. La CLI lo legge in `validate`, `deploy` e `run` ([variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)). Se passi anche `--var`, vince `--var`. Il profilo **non** è nel file: ogni comando qui sotto tiene `--profile <your-profile>`.

**2. Fai il deploy della base una volta** (dalla cartella `base/`). Crea gli schemi di livello `landing`, `bronze`, `silver`, `gold_shared`, `gold_sales`, con il prefisso `dev_` in dev:

```powershell
databricks bundle deploy -t dev --profile <your-profile>
```

**3. Deploy e run di un modulo** (dalla sua cartella `lab/`, per esempio `modules/04-ingestion/lab`). Il modulo non dichiara gli schemi, li usa per nome. Segui i passi del suo `lab/README.md` per il comando di run e le variabili che servono:

```powershell
databricks bundle deploy -t dev --profile <your-profile>
```

Perché solo la base dichiara gli schemi: due bundle che dichiarano lo stesso schema falliscono con `SCHEMA_ALREADY_EXISTS` (riga 18 del log).

**4. Pulisci in quest'ordine.**

1. Fai il destroy di ogni modulo (`databricks bundle destroy -t dev --profile <your-profile>`, dalla sua cartella `lab/`). Toglie i job del modulo, il volume o il wheel e, per 05, 06 e 99, la pipeline. **Lascia le tabelle (e le viste) che il modulo ha scritto** negli schemi della base (righe 20, 23-28 del log).
2. Cancella quelle tabelle (il README del modulo le elenca; `DROP TABLE` nell'editor SQL, oppure `databricks tables delete`, usato nei test).
3. Fai il destroy della base **per ultimo**. Cancella i cinque schemi e **tutto quello che contengono** (righe 20, 21 del log).

**Due cose andate storte una volta.**

- Dopo un destroy, un nuovo deploy del modulo 04 ha caricato 4 file invece di 6 e il job non riusciva a leggere `src/land_files.py`. Cancellare la cartella locale `.databricks/bundle/dev/sync-snapshots` e rifare il deploy ha risolto (riga 22 del log). È stato osservato solo lo stato locale vecchio; la causa esatta non è provata.
- La Free Edition è per uso non commerciale e consente una sola pipeline attiva per tipo ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). I moduli con una pipeline (05, 06, 99) si contendono quello slot: eseguine uno alla volta e fai il destroy prima del successivo.

Non ancora provato: deploy di due moduli sulla stessa base e destroy nell'ordine sbagliato (prima la base); come impostare il profilo da un file.
