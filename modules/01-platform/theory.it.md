# Teoria: Platform & Lakehouse

Come è organizzato Databricks, dove gira il tuo codice, quale compute scegliere e come lavora un data engineer ogni giorno.
Ogni affermazione rimanda alla pagina ufficiale da cui viene. Documentazione letta: la versione AWS di docs.databricks.com, verificata il 2026-12-22. Revisione indipendente 2026-12-22: vedi REVIEW.md. Le pagine Azure e GCP non sono state controllate e possono differire.

## Concetti chiave

- **Lakehouse.** Un sistema di gestione dei dati che "combina i vantaggi di data lake e data warehouse". Databricks è costruito su Apache Spark, con compute separato dallo storage, più due tecnologie chiave: Delta Lake (transazioni ACID, schema enforcement) e Unity Catalog (governance per dati e AI). [What is a data lakehouse?](https://docs.databricks.com/aws/en/lakehouse/)
- **Account.** Il costrutto di livello più alto. A livello di account gestisci identità e accessi, workspace, metastore di Unity Catalog e utilizzo (fatturazione, compliance, policy). Un account può contenere più workspace e più metastore. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Workspace.** L'ambiente di collaborazione dove gli utenti eseguono ingestion, esplorazione interattiva, job schedulati e training ML. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Metastore e namespace.** Un metastore può essere collegato a più workspace della stessa region, che vedono così gli stessi dati; i dati sono organizzati come `<catalog>.<schema>.<object>`. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Control plane.** I servizi backend che Databricks gestisce nell'account Databricks, compresa l'applicazione web. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Compute plane.** Dove i dati vengono elaborati. Il compute serverless gira in un serverless compute plane nell'account Databricks; il compute classic gira nel classic compute plane, nel tuo account cloud. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Storage del workspace.** Due categorie: workspace file system data (notebook, query e dashboard, alert, repo, librerie, piccoli file) e workspace system data (risultati delle query, risultati dei job, revisioni dei notebook, log dei cluster). Entrambe sono separate dalle tue tabelle e dai tuoi volume di Unity Catalog. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Volume e DBFS.** I volume organizzano e governano l'accesso ai dati non tabellari. Salvare dati in DBFS root o nei mount DBFS è un pattern deprecato. [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- **Famiglie di compute.** Compute serverless, compute classic (access mode standard e dedicated, instance pool) e SQL warehouse (serverless o classic). [Compute](https://docs.databricks.com/aws/en/compute/)
- **Cluster.** Un cluster all-purpose lo crei tu e lo puoi riavviare; un job cluster lo crea lo scheduler dei job e termina con il job. [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- **Compute serverless.** Databricks alloca e gestisce le risorse, non viene provisionato nulla nel tuo account cloud; è disponibile di default nella maggior parte dei workspace e quelli con Unity Catalog abilitato vi hanno accesso. È versionless: i carichi girano sempre sull'ultimo runtime. [Connect to serverless compute](https://docs.databricks.com/aws/en/compute/serverless/)
- **Limiti serverless (selezione).** R non supportato; solo API Spark Connect (niente API RDD); niente Scala né R nei notebook; Spark UI e log di Spark non disponibili; modalità ANSI attiva di default; fuso orario di sessione UTC di default; tra i trigger di streaming solo `Trigger.AvailableNow()` (e il deprecato `Trigger.Once()`); accesso a DBFS limitato. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Access mode classic.** Standard (multiutente, isolato da Lakeguard) e Dedicated (singolo utente o gruppo). Databricks raccomanda standard, salvo funzioni richieste non supportate. [Classic compute](https://docs.databricks.com/aws/en/compute/use-compute), [Compute configuration](https://docs.databricks.com/aws/en/compute/configure)
- **Tipi di SQL warehouse.** Serverless, pro e classic. Il serverless parte "tipicamente in 2-6 secondi"; pro e classic "tipicamente in circa 4 minuti". I livelli di compute di pro e classic stanno nel tuo account cloud. [SQL warehouse types](https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types)
- **Job serverless.** Supportati per task notebook, script Python, dbt, Python wheel e JAR; Databricks raccomanda serverless per tutti i task dei job. La modalità performance-optimized è quella di default; la modalità standard tollera un avvio tipico di 4-6 minuti e consuma meno DBU. [Serverless jobs](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)
- **Notebook.** Coauthoring in tempo reale in più linguaggi, versionamento automatico, visualizzazioni integrate. [Notebooks](https://docs.databricks.com/aws/en/notebooks/)
- **Notebook in formato sorgente.** Un file `.py`, `.r`, `.scala` o `.sql` è un notebook se la prima riga è un commento che contiene `Databricks notebook source`; le righe di commento `COMMAND ----------` definiscono le celle. [Import and export notebooks](https://docs.databricks.com/aws/en/notebooks/notebook-export-import)
- **Git folder.** Un client Git visuale e un'API dentro il workspace per notebook e file; prima si chiamavano Repos. [Git folders](https://docs.databricks.com/aws/en/repos/), [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- **Dati di esempio.** Unity Catalog mette a disposizione il catalogo `samples` con gli schemi `databricks`, `nyctaxi`, `tpcds_sf1`, `tpch` e `wanderbricks`; `SELECT * FROM samples.nyctaxi.trips LIMIT 10` è l'esempio della documentazione. [Sample datasets](https://docs.databricks.com/aws/en/discover/databricks-datasets)
- **Bundle su serverless.** I bundle possono definire job su compute serverless: per un task notebook si omette il cluster; per i task script Python, wheel e dbt `environment_key` è obbligatorio. [Resource examples](https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples)

## Buone pratiche

- Parti da serverless; passa a classic o a un warehouse pro solo per un motivo che sai nominare (una funzione non supportata, rete personalizzata). Databricks raccomanda serverless per tutti i task dei job. [Serverless jobs](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs), [SQL warehouse types](https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types)
- Leggi la pagina dei limiti prima di spostare notebook esistenti su serverless. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- Tieni i dati in tabelle e volume di Unity Catalog, non in DBFS root o nei mount. [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- Stima il costo serverless eseguendo un carico rappresentativo e analizzando `system.billing.usage`; l'uso può comparire con un ritardo fino a 24 ore. [Serverless FAQ](https://docs.databricks.com/aws/en/compute/serverless/)
- Installa le librerie dei job con gli environment, non in modo improvvisato. [Serverless FAQ](https://docs.databricks.com/aws/en/compute/serverless/)
- Usa Git (Git folder o un tuo repo) e i bundle per tutto ciò che va oltre l'esplorazione: la documentazione definisce i bundle l'approccio raccomandato per la CI/CD. [CI/CD on Databricks](https://docs.databricks.com/aws/en/dev-tools/ci-cd/)
- Usa percorsi assoluti su serverless: la working directory di notebook e task di job non è garantita. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- Solo dati di esempio nei repo pubblici e nelle demo, mai dati di clienti. (Regola dell'Academy, vedi `docs/VERIFICATION.md`.)

## Trappole

- **Abitudini classic su serverless.** RDD, `Trigger.ProcessingTime`, notebook Scala/R, percorsi di file relativi e global temporary view non funzionano o sono limitati. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Cercare la Spark UI.** Su serverless non è disponibile; usa il query profile. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Sorprese ANSI.** Cast non validi e overflow generano errori invece di restituire NULL. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Cancellare lo storage di un workspace classic.** Non cancellarlo né modificarlo: il workspace non si può recuperare. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Record di fatturazione inattesi.** Data quality monitoring e predictive optimization girano su infrastruttura serverless e sono fatturati sotto lo SKU dei job serverless. [Serverless FAQ](https://docs.databricks.com/aws/en/compute/serverless/)
- **Ipotesi sulla Free Edition.** Solo serverless, un SQL warehouse 2X-Small, 5 task di job concorrenti, niente R né Scala. La documentazione non dice se CLI, bundle o catalogo `samples` siano disponibili: prova prima di promettere. [Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz

1. Quale plane ospita l'applicazione web di Databricks, e in quale account sta?
2. Dove gira il compute classic e dove gira il serverless?
3. Nomina tre limiti del compute serverless.
4. Quale access mode classic raccomanda Databricks, e quando sceglieresti l'altro?
5. Dove devono stare le tue tabelle: workspace file, DBFS root o Unity Catalog?

### Risposte

1. Il control plane, nell'account Databricks. [Architecture](https://docs.databricks.com/aws/en/getting-started/overview)
2. Il classic gira nel classic compute plane, nel tuo account cloud; il serverless gira nel serverless compute plane, nell'account Databricks. [Architecture](https://docs.databricks.com/aws/en/getting-started/overview)
3. Per esempio: niente R, niente Scala/R nei notebook, niente API RDD, niente Spark UI, tra i trigger di streaming solo `Trigger.AvailableNow()` (ne bastano tre). [Limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
4. Standard, salvo funzioni necessarie non supportate. Dedicated è per un singolo utente o gruppo; con Auto, anche un runtime di machine learning o un'istanza GPU portano a Dedicated. [Compute configuration](https://docs.databricks.com/aws/en/compute/configure)
5. Unity Catalog. I workspace file contengono asset come i notebook, e DBFS root e mount sono un pattern deprecato. [Architecture](https://docs.databricks.com/aws/en/getting-started/overview), [Components](https://docs.databricks.com/aws/en/getting-started/concepts)

## Non verificato / escluso

- Se CLI, bundle e catalogo `samples` funzionino sulla Free Edition: la documentazione non lo dice.
- Prezzi e tariffe DBU: mai citati, vedi la [pagina dei prezzi](https://www.databricks.com/product/pricing).
- Le differenze tra Azure e GCP non sono state controllate.
