# Riepilogo teoria: Trasformazioni e test

Come organizzare il codice di trasformazione SQL e PySpark perché sia testabile, deployabile con un bundle ed eseguibile in dev e prod. Ogni affermazione rimanda alla pagina ufficiale da cui viene. Controllato il 2026-12-22. Bozza: non ancora rivista da una seconda persona.

## Concetti chiave

- **Logica fuori dai notebook.** Databricks dice di non trattare i notebook come contenitore principale della business logic: la logica Python va in moduli `.py` importabili (per esempio `src/`), l'SQL in file `.sql` (per esempio `src/sql/`) e i notebook restano uno strato sottile di orchestrazione e visualizzazione. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Migrazione incrementale.** In un progetto pieno di notebook, estrai un modulo riusabile o un file SQL alla volta e portalo nello stesso flusso di deploy e test del bundle. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Funzioni testabili.** Una funzione deve restituire un solo risultato prevedibile di un solo tipo (per esempio true/false per un controllo, o un numero intero non negativo per un conteggio). [Unit testing for notebooks](https://docs.databricks.com/aws/en/notebooks/testing)
- **Dove tenere le funzioni.** Per Python e R, Databricks consiglia di salvare funzioni e unit test fuori dai notebook. Per i notebook SQL, salva le funzioni come SQL user-defined function negli schemi. [Unit testing for notebooks](https://docs.databricks.com/aws/en/notebooks/testing)
- **Tre livelli di test.** Unit test (business logic in `src/`, pytest, a ogni pull request, i fallimenti bloccano il merge); validazione del bundle (`bundle validate` in locale, deploy su un workspace non di produzione in CI); test di integrazione in staging (job end-to-end con controlli di completamento e asserzioni critiche sulla qualità dei dati, come numero di righe o schema). "Tutti i test passano su main e in staging" è il cancello per la produzione. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Scoperta dei test con pytest.** File `test_*.py` o `*_test.py`; funzioni con prefisso `test`, o metodi in classi con prefisso `Test`. Il workspace mostra un pannello Tests e pulsanti di esecuzione inline. [Python unit tests nel workspace](https://docs.databricks.com/aws/en/files/python-unit-tests)
- **Forma del progetto.** Il template `default-python` crea `databricks.yml`, una risorsa job, `src/`, `tests/` e un README, con le impostazioni di build della whl; `uv` serve per eseguire i test e installare le dipendenze da un IDE. [Build di una Python wheel con i bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel)
- **Job con wheel.** Il `python_wheel_task` richiede un `entry_point`; un job serverless può elencare `../dist/*.whl` nelle `dependencies` di un environment. [Job task types](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **dbt.** dbt trasforma istruzioni select in tabelle e viste, le compila in SQL e le esegue su Databricks. Fa solo la trasformazione ("transform after load"); non estrae e non carica. I docs dicono che la dbt CLI è gratuita e open source. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
- **dbt in un bundle.** Il template `dbt-sql` usa dbt-core per lo sviluppo locale e i bundle per il deploy, con un job che ha un dbt task e i profili dbt per i job deployati. [Bundle templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates) Il `dbt_task` di un bundle accetta `commands` (obbligatorio, fino a 10), `project_directory`, `profiles_directory`, `warehouse_id`, `catalog`, `schema`, `source`. [Job task types](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **Performance.** Raccomandazioni per la maggior parte dei carichi: liquid clustering, tabelle managed di Unity Catalog, compute con Photon, deletion vectors (da abilitare esplicitamente sulle tabelle Delta), un Databricks Runtime recente. Adaptive query execution, disk caching, dynamic file pruning e predictive optimization sono automatici; il cost-based optimizer ha bisogno di statistiche aggiornate. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)

## Best practice

- Tieni la logica in moduli `src/` e file SQL; tieni i notebook sottili. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Lancia gli unit test a ogni pull request, così i fallimenti bloccano il merge. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Aggiungi `bundle validate` e un controllo di integrazione dopo il deploy, non solo unit test. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Per le pipeline, testa con dataset piccoli e rappresentativi che includano record con errori e usa la development mode prima di toccare le tabelle di produzione. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Usa uno schema personale per sviluppatore fuori dalla produzione, per esempio `dev_${user_name}`. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Non committare artefatti di build come `.whl` o `.jar`, token o credenziali, né file con dati personali. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Tratta i commenti di tabelle e colonne come codice: tienili in file `.sql` accanto al bundle e deployali con un job. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Fissa la versione di `dbt-databricks` nei dbt task, così sviluppo e produzione usano la stessa. [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
- Autentica dbt con OAuth; niente segreti in `profiles.yml`. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
- Meglio le higher order function integrate delle user-defined function. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)
- Se una query è lenta, usa la Spark UI per trovare il collo di bottiglia prima di cambiare configurazioni. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)
- Meglio bundle piccoli e mirati; usa il compute serverless; usa service principal per l'automazione fuori dallo sviluppo. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)

## Strumenti e connettori

| Strumento | Uso | Fonte |
|---|---|---|
| pytest | unit test per Python | [notebooks testing](https://docs.databricks.com/aws/en/notebooks/testing) |
| Databricks Connect + `DatabricksSession` | sessione Spark per i test dal tuo IDE (come nel `conftest.py` del template `default-python`) | [template](https://github.com/databricks/cli/tree/main/libs/template/templates/default) |
| Pannello Tests del workspace | trova ed esegue i test pytest nel workspace | [workspace tests](https://docs.databricks.com/aws/en/files/python-unit-tests) |
| GitHub Actions | esegue i test a ogni modifica del codice | [notebooks testing](https://docs.databricks.com/aws/en/notebooks/testing) |
| adapter `dbt-databricks` | esegue dbt su Databricks | [dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt) |
| dbt task (Lakeflow Jobs) | esegue progetti dbt come task di un job | [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt) |
| `databricks bundle init dbt-sql` | progetto di partenza con dbt e un job | [templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates) |

## Trappole comuni

- **La logica resta in un notebook gigante**, quindi niente si può importare o testare. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Solo unit test.** Mapping delle risorse rotto o dati sbagliati li trovano validate e i controlli di integrazione. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Deriva della versione di dbt.** I docs consigliano di fissarla. Attenzione: i docs non concordano sul minimo: la pagina dbt Core dice 1.8.0 o superiore, quella del dbt task dice 1.6.0 o superiore; il template `dbt-sql` fissa `>=1.8.0,<2.0.0`. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt), [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt), [template dbt-sql](https://github.com/databricks/cli/tree/main/libs/template/templates/dbt-sql)
- **Aspettarsi che dbt faccia ingestion.** Presume che i dati siano già caricati. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
- **Permessi del dbt task.** Il principal Run As ha bisogno di CAN USE sullo SQL warehouse e dei privilegi Unity Catalog richiesti dai modelli. [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
- **Runtime vecchi e wheel.** I docs dicono che una wheel su Databricks Runtime 12.2 LTS o inferiore richiede l'impostazione extra `experimental: python_wheel_wrapper: true`. [Build di una Python wheel con i bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel)
- **Free Edition.** I docs non dicono nulla su CLI, bundle o Databricks Connect (UNVERIFIED); i limiti documentati (solo serverless, uno SQL warehouse 2X-Small) sono compatibili con il lab. [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 domande, risposte in fondo)

1. Secondo le developer best practices, dove deve stare la business logic e a cosa servono i notebook?
2. Nomina i tre livelli di test e dì quale gira a ogni pull request.
3. Cosa fa dbt e cosa non fa?
4. Il tuo job dbt passa in dev e fallisce in prod dopo il rilascio di una nuova versione dell'adapter. Quale raccomandazione dei docs è stata ignorata?
5. Una query è lenta. Cosa dice la pagina di ottimizzazione di fare prima di cambiare configurazione?

**Risposte**

1. In moduli `.py` importabili e file `.sql`; i notebook servono per esplorazione, visualizzazione e orchestrazione sottile. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
2. Unit test (a ogni pull request), validazione del bundle, test di integrazione in staging. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
3. Trasforma istruzioni select in tabelle e viste ed esegue l'SQL compilato; fa solo la trasformazione, non estrae e non carica. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
4. Fissare la versione di `dbt-databricks` per il task. [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
5. Usare la Spark UI per trovare il collo di bottiglia. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)

## Fonti ufficiali

- [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- [Unit testing for notebooks](https://docs.databricks.com/aws/en/notebooks/testing)
- [Python unit tests nel workspace](https://docs.databricks.com/aws/en/files/python-unit-tests)
- [Build di una Python wheel con i bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel)
- [Bundle templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates) e il [template dbt-sql](https://github.com/databricks/cli/tree/main/libs/template/templates/dbt-sql)
- [Add tasks to jobs in bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt) e [dbt task per i job](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
- [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)
