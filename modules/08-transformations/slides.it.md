<!-- slide title | eyebrow: 08 - Build -->
# Trasformazioni e <span class="accent">test</span>

Come cambiare una riga di codice senza un alert alle 3 di notte.

Note: Circa 55 minuti. Tutto usa dati sintetici e un placeholder esplicito per il profilo. Usiamo il layout del lab del modulo 09 (databricks.yml, resources, src, target dev e prod). I fatti vengono dai docs live, controllati il 2026-12-22; ciò che i docs non dicono è segnato UNVERIFIED in sources.yml.

<!-- slide dark | eyebrow: Purgatorio - Canto 3 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_XXVII -->
<p class="canto-verse">Poscia "Più non si va, se pria non morde,<br>anime sante, il foco: intrate in esso,</p>

<small>Dante, Purgatorio XXVII, vv. 10-11</small>

**Rifacimento:** Prima del prod, due volte morde il fuoco:<br>sul main e in staging, se cede, si ferma;<br>ed è un controllo serio, non un gioco.

<small>*In breve: Il test è il nostro fuoco: morde due volte, sul main e in staging; se cede, si ferma. Un controllo serio, non un gioco.*</small>

Albedo, l’imbiancamento: trasformazioni e test.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/developers/best-practices -->
## La missione di Sara: il notebook che nessuno osa aprire

<p class="mission">Il notebook dei ricavi di DataDevilAngel ha 600 celle. L'ha scritto Gigi, lo script antichissimo che nessuno osa toccare. Sara deve correggere una join senza rompere tre report.</p>

<div class="joke" markdown="1">
Gigi ha superato quattro riorganizzazioni e un trasloco d'ufficio. Nessuno sa come.
</div>

Note: Sara e Gigi sono di fantasia. Chiedi chi ha un notebook così. I docs lo dicono chiaramente: non trattare i notebook come contenitore principale della business logic, usali per esplorazione e visualizzazione. Il modulo rende pratica questa frase.

<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/developers/best-practices -->
## La logica nei moduli, non nei notebook

La pagina delle developer best practices dice:

- La logica Python va in moduli `.py` importabili (per esempio in `src/`), chiamati dai notebook.
- Le query SQL stanno in file `.sql` (per esempio in `src/sql/`) richiamati da job e pipeline.
- I notebook restano sottili: orchestrazione e visualizzazione.
- Progetto pieno di notebook? Estrai un modulo o un file SQL alla volta.

<div class="joke" markdown="1">
La cella 212 non è mai stata testata. La cella 212 ne va fiera.
</div>

<div class="callout tip" markdown="1">
Perché conta: il codice in un modulo si importa, si testa e si riusa. Quello nella cella 212 no.
</div>

Note: È l'idea più importante del modulo. Anche i docs consigliano la migrazione incrementale: un modulo riusabile o un file SQL alla volta, portati nello stesso flusso di deploy e test con un bundle.

<!-- slide light | eyebrow: 03 - Struttura | src: https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel, https://github.com/databricks/cli/tree/main/libs/template/templates/default -->
## Un progetto che si può testare

```
lab/
  databricks.yml          # bundle: variabili, target dev/prod, build della whl
  pyproject.toml          # pacchetto + dipendenze di sviluppo (pytest)
  resources/
    orders_tx.job.yml     # job con due task: transform, check
  src/orders_tx/          # il codice: importabile, senza notebook
    data.py               # Python puro: righe sintetiche
    transforms.py         # DataFrame in, DataFrame out
    main.py               # entry point della wheel
  tests/
    conftest.py           # fixture di pytest
    test_*.py
```

Il template `default-python` ha la stessa idea: `src/`, `resources/`, `tests/` e una wheel costruita da `pyproject.toml` (richiede `uv`).

Note: La pagina docs sulla Python wheel elenca databricks.yml, resources/sample_job.job.yml, src/, tests/ e README come file principali del template default-python, e dice che uv serve per eseguire i test e installare le dipendenze da un IDE. Il nostro lab è una versione più piccola della stessa forma.

<!-- slide light | eyebrow: 04 - Scrivere per testare | src: https://docs.databricks.com/aws/en/notebooks/testing -->
## Funzioni piccole con una risposta chiara

Il consiglio dei docs per funzioni testabili: ognuna restituisce un solo risultato prevedibile, di un solo tipo.

```python
# src/orders_tx/transforms.py
def clean_orders(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("product", F.lower(F.trim("product")))
        .filter(F.col("amount").isNotNull() & (F.col("amount") > 0))
        .dropDuplicates(["order_id"])
    )
```

- Ingresso e uscita sono DataFrame. Niente lettura o scrittura dentro.
- Niente stato globale. La sessione Spark è un parametro o una fixture, non un globale nascosto.
- Lettura e scrittura stanno in `main.py`, lo strato esterno e sottile.

Note: La pagina sul testing dei notebook usa l'esempio "restituisci true o false" per un controllo, "un numero intero non negativo" per un conteggio. La nostra funzione segue lo stesso spirito: una forma in ingresso, una in uscita. "Niente stato globale" e "niente I/O dentro" sono una scelta nostra per la testabilità, non un'affermazione dei docs: dillo se te lo chiedono.

<!-- slide light | eyebrow: 05 - SQL | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/optimizations/ -->
## SQL: stesse regole, file diversi

- Le query stanno in file `.sql` nel repository, richiamati da job e pipeline.
- Per i notebook SQL i docs consigliano di salvare le funzioni come **SQL user-defined function** negli schemi e di testarle da SQL.
- Commenti di tabelle e colonne sono parte del codice: tienili in file `.sql` accanto al bundle e deployali con un job.
- Meglio le higher order function integrate delle user-defined function: i docs dicono che vanno meglio.

Note: Tre affermazioni diverse dei docs, tutte linkate. L'idea dei commenti come codice viene dalla pagina developer best practices: i commenti dicono cosa rappresenta una riga, le unità, i valori validi, non ripetono il nome della colonna. Non promettere strumenti di unit test per SQL oltre ai test delle SQL UDF: è ciò che descrivono i docs.

<!-- slide light | eyebrow: 06 - Livelli di test | src: https://docs.databricks.com/aws/en/developers/best-practices -->
## Tre livelli di test

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1. Unit
La business logic in `src/` coperta da pytest. Gira a ogni pull request; se fallisce, blocca il merge.
</div>
<div class="card" markdown="1">
#### 2. Validazione del bundle
`bundle validate` in locale. In CI, deploy su un workspace non di produzione per scoprire errori di YAML e di mapping delle risorse.
</div>
<div class="card" markdown="1">
#### 3. Integrazione
Dopo il deploy in staging: job end-to-end con controlli di completamento e asserzioni critiche, come numero di righe o schema.
</div>
</div>

Il cancello dei docs per promuovere in produzione: tutti i test passano sul branch main e in staging.

Note: È l'elenco "tre livelli" dei docs. Per le pipeline i docs aggiungono: testa su dataset piccoli e rappresentativi che includano record con errori, e usa la development mode prima di toccare le tabelle di produzione.

<!-- slide light | eyebrow: 07 - Unit test | src: https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/files/python-unit-tests -->
## pytest in due gusti

Python puro, senza Spark (veloce, gira ovunque):

```python
def test_deterministic():
    assert make_orders(50, seed=1) == make_orders(50, seed=1)
```

Con Spark (una fixture ti dà la sessione):

```python
def test_clean_orders_drops_bad_rows(spark):
    df = spark.createDataFrame([(1, "c1", "  MUG ", 10.0, d), (2, "c2", "pen", None, d)], SCHEMA)
    out = clean_orders(df).collect()
    assert [(r.order_id, r.product) for r in out] == [(1, "mug")]
```

pytest trova i file `test_*.py` o `*_test.py` e le funzioni che iniziano con `test_`.

<div class="joke" markdown="1">
Un test che non può mai fallire è solo un soprammobile.
</div>

Note: pytest è il framework che i docs usano per Python. La regola sui nomi è nella pagina dei Python unit test nel workspace. Spingi più logica possibile nello strato Python puro: quei test girano in millisecondi.

<!-- slide light | eyebrow: 08 - Dove girano i test | src: https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/files/python-unit-tests, https://github.com/databricks/cli/tree/main/libs/template/templates/default -->
## Tre posti dove eseguirli

- **In locale**: il `conftest.py` del template `default-python` crea la sessione Spark con Databricks Connect (`DatabricksSession`) e ripiega sul serverless.
- **Nel workspace**: un pannello Tests e pulsanti inline scoprono i test pytest. In uno spazio bundle o Git folder con compute collegato, la ricerca copre tutta la cartella.
- **In CI**: la pagina sul testing dei notebook dice che puoi usare un sistema CI/CD come GitHub Actions per lanciare i test a ogni modifica (modulo 11).

<div class="callout tip" markdown="1">
Dettaglio dei docs: la stessa pagina mostra anche come lanciare pytest da dentro un notebook con `pytest.main(...)`. Utile per un controllo rapido, non sostituisce la CI.
</div>

Note: Il comportamento del conftest è letto dal template nel repository della CLI, non da una pagina docs: dillo. Non abbiamo eseguito Databricks Connect nell'ambiente in cui è stato scritto il lab, quindi i test Spark sono segnati come non eseguiti in sources.yml.

<!-- slide light | eyebrow: 09 - Controllo di integrazione | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Un controllo di integrazione è solo un altro task

```yaml
tasks:
  - task_key: transform
    python_wheel_task:
      package_name: orders_tx
      entry_point: transform
  - task_key: check
    depends_on: [{task_key: transform}]
    python_wheel_task:
      package_name: orders_tx
      entry_point: check
```

`check` legge le tabelle vere e verifica: colonne attese, nessun importo errato, nessun id duplicato, totali coerenti. Se solleva un errore, la run fallisce e il job te lo dice.

Note: Lo strato di integrazione dei docs: job end-to-end con controlli di completamento e asserzioni critiche sulla qualità dei dati, come numero di righe o schema. Un python_wheel_task ha un entry_point obbligatorio; la wheel dichiara `transform` e `check` come script in pyproject.toml. Per le pipeline, le expectations (modulo 05) fanno questo lavoro dentro la pipeline.

<!-- slide dark | eyebrow: 10 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: dai test a un job deployato

<div class="flow" markdown="1">
<span class="step">pytest</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step">deploy (costruisce la whl)</span><span class="arrow">→</span><span class="step gold">run: transform, check</span>
</div>

<div class="terminal" markdown="1">
$ uv run pytest

*tutti i test passati*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev --profile <your-profile>

*Validation OK!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run orders_tx -t dev --profile <your-profile>

*transform, poi check: check OK*
</div>
{: .fragment }

Note: Segui il README del lab. `deploy` costruisce la wheel perché databricks.yml ha una voce `artifacts` (la stessa riga di build del template default-python). Il README del lab ha i passi numerati completi e gli output attesi; questi output sono scritti dai docs e dalla config, non copiati da una run vera.

<!-- slide light | eyebrow: 11 - dbt | src: https://docs.databricks.com/aws/en/partners/prep/dbt -->
## dbt su Databricks: cos'è

- dbt trasforma istruzioni `select` in tabelle e viste, le compila in SQL e le esegue su Databricks.
- Fa **solo la trasformazione**: non estrae e non carica, presume che i dati siano già lì.
- dbt Core gira da riga di comando nel tuo IDE; i docs dicono che la dbt CLI è gratuita e open source.
- Installa l'adapter `dbt-databricks` in un ambiente virtuale; su quella pagina i docs consigliano la versione 1.8.0 o superiore.
- Autenticati con OAuth (consigliato); niente segreti in `profiles.yml`.

<div class="callout tip" markdown="1">
Buona scelta: team SQL-first, modelli fatti soprattutto di select, controllo di versione, documentazione e test attorno.
</div>

Note: Tutto su questa slide è nella pagina "Connect to dbt Core". "Buona scelta" è la nostra lettura della descrizione dei docs (collaborazione, version control, documentazione, modularità), non un'affermazione dei docs. Nota sulle versioni: la pagina del dbt task dei job dice dbt-databricks 1.6.0 o superiore, questa pagina dice 1.8.0 o superiore; il template dbt-sql fissa >=1.8.0,<2.0.0. Usa il valore del template. Esiste anche dbt Cloud.

<!-- slide light | eyebrow: 12 - dbt e bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types, https://docs.databricks.com/aws/en/jobs/tasks/dbt -->
## dbt deployato da un bundle

```
databricks bundle init dbt-sql --profile <your-profile>
```

Il template `dbt-sql`: dbt-core per lo sviluppo locale, i bundle per il deploy, un job con un **dbt task** e i profili dbt per i job deployati.

```yaml
dbt_task:
  project_directory: ../
  profiles_directory: dbt_profiles/
  commands:
    - 'dbt deps --target=${bundle.target}'
    - 'dbt seed --target=${bundle.target}'
    - 'dbt run --target=${bundle.target}'
```

- Il task richiede uno SQL warehouse e `CAN USE` per il principal Run As.
- Fissa la versione di `dbt-databricks` così dev e prod coincidono.

Note: Il template e il suo file job sono stati letti dal repository della CLI (templates/dbt-sql). I comandi sono quelli del template (deps, seed, run; il template aggiunge anche una variabile dev_schema per gli schemi personali). Il dbt task accetta fino a 10 comandi. Pinning e CAN USE sono sulla pagina del dbt task dei job. Non eseguito nel lab di questo modulo: servono uno SQL warehouse e un profilo.

<!-- slide light | eyebrow: 13 - Performance | src: https://docs.databricks.com/aws/en/optimizations/ -->
## Basi di performance: misura, poi regola

Gran parte del lavoro è già fatto per te: adaptive query execution, disk caching, dynamic file pruning e predictive optimization sono attivi di default.

Cosa consigliano i docs per la maggior parte dei carichi:

- Liquid clustering per il layout delle tabelle.
- Tabelle managed di Unity Catalog.
- Compute con Photon, deletion vectors, un Databricks Runtime recente.
- Statistiche delle tabelle aggiornate: il cost-based optimizer le usa.

Query lenta? Apri la **Spark UI** per trovare il collo di bottiglia prima di cambiare configurazioni.

Note: Tutto dalla pagina delle raccomandazioni di ottimizzazione (aggiornata il 16 dic 2026). Alcune voci dipendono dal compute: i deletion vectors vanno abilitati esplicitamente per le tabelle Delta; Photon serve per alcune funzioni. Il modulo 03 copre il layout delle tabelle. Non citare numeri: i docs non ne danno.

<!-- slide light | eyebrow: 14 - Dove Sara si è scottata | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/jobs/tasks/dbt -->
## Trappole: dove Sara si è scottata

- **Business logic nella cella 212.** Spostala in un modulo prima di aggiungere un'altra cella.
- **Test che richiedono tutta la piattaforma.** Tieni uno strato Python puro; i test Spark solo per la logica sui DataFrame.
- **Solo unit test.** Codice giusto, YAML rotto o tabella sbagliata: aggiungi validate e un controllo di integrazione.
- **Versione di dbt non fissata.** Dev e prod divergono; fissa `dbt-databricks`.
- **Segreti in `profiles.yml`.** Usa OAuth o variabili d'ambiente.
- **Committare la wheel.** I docs dicono di non committare artefatti di build come `.jar` o `.whl`; mettili nel `.gitignore`.
- **Schema di dev condiviso.** Usa uno schema personale per sviluppatore.

<div class="joke" markdown="1">
L'alert delle 3 di notte arriva sempre il giorno in cui nessuno ha il portatile.
</div>

Note: Ogni trappola corrisponde a un'affermazione dei docs: logica nei notebook, livelli di test, pinning nella pagina del dbt task, niente segreti in profiles.yml (pagina dbt), niente artefatti di build in Git e schemi personali (pagina developer best practices).

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/partners/prep/dbt -->
## Mini quiz

1. Dove dicono i docs che deve stare la business logic?
2. Nomina i tre livelli di test.
3. Un collega chiede a dbt di caricare anche i file dallo storage cloud. Cosa rispondi?
4. Una query è lenta. Primo passo?

Note: Risposte. 1) In moduli .py importabili (src/) e file .sql, non nei notebook. 2) Unit test, validazione del bundle, test di integrazione in staging. 3) dbt fa solo la trasformazione e presume che i dati siano già caricati; l'ingestion si fa con un altro strumento (modulo 04). 4) Usare la Spark UI per trovare il collo di bottiglia prima di cambiare configurazioni.

<!-- slide dark | eyebrow: 16 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Collaudatore di Trasformazioni
- Sai organizzare il codice di trasformazione come un piccolo pacchetto Python testato.
- Sai eseguire unit test e un controllo di integrazione e deployarli con un bundle.
- Sai dire quando dbt su Databricks è la scelta giusta e come misurare prima di ottimizzare.
- Dopo: il lab (`modules/08-transformations/lab`), la pagina di teoria, poi il modulo 05 (pipeline) o 11 (CI/CD).
</div>

Aureola a Sara: l'alert delle 3 di notte stavolta ha dormito.

Note: Slide finale. Indica il README del lab. Ricorda di fare destroy dei deploy dev e prod e di eliminare gli schemi del lab. Riepilogo in un fiato: logica nei moduli, tre livelli di test, il bundle deploya wheel e check, dbt fa solo trasformazione, misura con la Spark UI.
