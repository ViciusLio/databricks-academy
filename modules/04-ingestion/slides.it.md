<!-- slide dark | eyebrow: Inferno - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_III -->
<p class="canto-verse">Come d’autunno si levan le foglie<br>l’una appresso de l’altra, fin che ’l ramo<br>vede a la terra tutte le sue spoglie,</p>

<small>Dante, Inferno III, vv. 112-114</small>

**Rifacimento:** Cadono i file giù come le foglie,<br>ma il checkpoint tiene il conto di ciascuno:<br>una volta soltanto li raccoglie.

<small>*In breve: I file arrivano come foglie, ma il checkpoint ricorda quelli già visti: ogni file è elaborato una sola volta.*</small>

Nigredo, l’annerimento: ingestion e connettori.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/ingestion/ -->
## La missione di Sara: i file sono di nuovo in ritardo

<p class="mission">Lunedì, ore 8. DataDevilAngel riceve file ordini da un partner, un export Salesforce e un topic Kafka dello shop online. Gigi, lo script legacy antichissimo, rilegge ogni file ogni notte. Qualcuno ha rinominato una colonna e Gigi è morto alle 3. Nessuno sa se un file è stato caricato due volte.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🎯 Obiettivo
Ingestion incrementale, ripetibile, governata.
</div>
<div class="card" markdown="1">
#### 🧰 Metodo
Scegli lo strumento giusto. Niente cicli sulle cartelle.
</div>
</div>

<div class="joke" markdown="1">
Gigi non è mai stato in ritardo. Ma non ha mai avuto ragione.
</div>

Note: Chiedi chi ha scritto un ciclo "elenca la cartella e carica". Il modulo è prima una guida alla scelta, poi un lab. La storia è di fantasia.

<!-- slide light | eyebrow: 02 - Mappa | src: https://docs.databricks.com/aws/en/ingestion/, https://docs.databricks.com/aws/en/ingestion/overview -->
## La mappa: tre livelli

I docs dicono: parti dal livello più gestito.

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Connettori gestiti
Lakeflow Connect. Massima automazione, per le sorgenti supportate: database, app SaaS, file, stream.
</div>
<div class="card" markdown="1">
#### Lakeflow pipelines
Streaming table, `read_files`, Auto Loader dentro una pipeline.
</div>
<div class="card" markdown="1">
#### Structured Streaming
Il più personalizzabile. Il codice lo scrivi tu.
</div>
</div>

Non vuoi copiare i dati? Lakehouse Federation e OpenSharing sono le "alternative all'ingestion" citate nei docs.

Note: I livelli vanno dal più gestito al più personalizzabile. La pagina hub dice "Databricks recommends starting with the most managed layer". Non dire che il gestito vince sempre: dipende dalla sorgente.

<!-- slide light | eyebrow: 03 - File | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/, https://docs.databricks.com/aws/en/volumes/ -->
## File su cloud storage: Auto Loader

- Elabora in modo incrementale i file nuovi appena arrivano, con una sorgente Structured Streaming chiamata `cloudFiles`.
- Formati: JSON, CSV, XML, Parquet, Avro, ORC, text, binary.
- Legge da S3, ADLS, GCS e volumi Unity Catalog (`/Volumes/...`).
- Ricorda cosa ha visto nel **checkpoint**, quindi ogni file è elaborato una volta.

<div class="flow" markdown="1">
<span class="step">arriva un file</span><span class="arrow">→</span><span class="step">Auto Loader se ne accorge</span><span class="arrow">→</span><span class="step gold">il checkpoint ricorda</span><span class="arrow">→</span><span class="step">tabella bronze</span>
</div>

```python
spark.readStream.format("cloudFiles") \
  .option("cloudFiles.format", "json") \
  .option("cloudFiles.schemaLocation", state_path) \
  .load("/Volumes/<catalog>/<schema>/<volume>/orders")
```

Note: Il formato del path è /Volumes/<catalog>/<schema>/<volume>/<path>, uguale in Spark, SQL e Python. Il checkpoint conserva i metadati dei file scoperti, da cui l'elaborazione exactly-once secondo i docs.

<!-- slide light | eyebrow: 04 - File | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/ -->
## Auto Loader o COPY INTO?

| | `COPY INTO` | Auto Loader |
|---|---|---|
| Adatto a | migliaia di file nel tempo | milioni di file o più |
| Costo di scoperta | più operazioni | meno operazioni |
| Cambi di schema | meno forte (docs) | inferenza ed evoluzione migliori |
| Ricaricare un sottoinsieme di file | più facile | meno facile |

`COPY INTO` è retriable e idempotente: i file già caricati vengono saltati.

<div class="callout tip" markdown="1">
Oggi i docs dicono: chi usa SQL dovrebbe usare le **streaming table**. `CREATE STREAMING TABLE` è chiamata l'alternativa raccomandata a `COPY INTO`.
</div>

<div class="joke" markdown="1">
Scegliere lo strumento è come scegliere da che parte stare: angelo o diavolo, ma decidi prima dell'alert delle 3.
</div>

Note: Le righe parafrasano la sezione "When to use COPY INTO and when to use Auto Loader". "Migliaia" e "milioni" sono ordini di grandezza dei docs, non limiti rigidi. COPY INTO non risulta deprecato nelle pagine lette, ma la raccomandazione si è spostata.

<!-- slide light | eyebrow: 05 - SQL | src: https://docs.databricks.com/aws/en/ldp/dbsql/streaming, https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files -->
## Streaming table: Auto Loader in SQL

```sql
CREATE OR REFRESH STREAMING TABLE raw_orders
AS SELECT * FROM STREAM read_files(
  '/Volumes/<catalog>/<schema>/<volume>/source_data',
  format => 'json');
```

- `read_files` usa Auto Loader quando lo usi con `STREAM`.
- Un refresh elabora solo le righe arrivate dopo l'ultimo aggiornamento.
- `REFRESH STREAMING TABLE raw_orders;` lo lancia a mano; con `FULL` rielabora tutto.

<div class="callout warn" markdown="1">
Un full refresh su una sorgente che non conserva lo storico può far perdere dati. Controlla prima.
</div>

Note: Le streaming table standalone girano su una pipeline serverless dedicata secondo i docs. Non insegniamo i requisiti del warehouse perché quella pagina non è stata letta: rimanda ai docs.

<!-- slide light | eyebrow: 06 - Pipeline | src: https://docs.databricks.com/aws/en/ldp/load -->
## Dentro una pipeline

- I docs: Databricks consiglia Auto Loader nelle pipeline per la maggior parte dell'ingestion da cloud object storage o da file in un volume Unity Catalog.
- Inoltre: usa le streaming table per la maggior parte dei casi di ingestion.
- In una pipeline non imposti schema e checkpoint: li gestisce la pipeline.
- Con Unity Catalog, carica i file tramite external location.
- Message bus: `read_kafka`, `read_pubsub`, `read_sqs`.

Le pipeline arrivano nel modulo 05.

Note: Il prodotto è Lakeflow Spark Declarative Pipelines (titolo dei docs: Spark Declarative Pipelines on Lakeflow). Slide breve: le pipeline sono il modulo 05. `read_sqs` richiede un canale pipeline recente secondo la pagina: controllalo prima di insegnarlo.

<!-- slide light | eyebrow: 07 - Schema | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/patterns -->
## Inferenza ed evoluzione dello schema

- `cloudFiles.schemaLocation` attiva inferenza ed evoluzione. Campiona i primi 50 GB o 1000 file.
- Le colonne di JSON, CSV e XML tornano come **stringhe**, salvo `cloudFiles.inferColumnTypes` a `true`.
- Avro e Parquet mantengono i tipi scritti nel file.
- Fissa ciò che conosci con `cloudFiles.schemaHints`.

```python
.option("cloudFiles.schemaHints", "tags map<string,string>, version int")
```

Note: Stringhe di default è una sorpresa comune: gli importi arrivano come testo. La pagina sullo schema dice che JSON, CSV e XML sono inferiti come stringhe salvo `cloudFiles.inferColumnTypes` a true. Il lab lo mette a true. `read_files` (slide precedenti) inferisce di default i tipi esatti delle colonne, secondo la pagina dei pattern.

<!-- slide dark | eyebrow: 08 - Schema | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema -->
## Arriva una colonna nuova: quattro scelte

| `cloudFiles.schemaEvolutionMode` | Cosa succede |
|---|---|
| `addNewColumns` | Lo stream fallisce una volta, lo schema si aggiorna, il riavvio prosegue. Default senza schema. |
| `rescue` | Lo schema non cambia mai, lo stream continua, le colonne nuove finiscono nei rescued data. |
| `failOnNewColumns` | Lo stream fallisce finché non aggiorni lo schema o rimuovi il file. |
| `none` | Le colonne nuove sono ignorate. Default se fornisci uno schema. |

Una quinta, `addNewColumnsWithTypeWidening`, è in Public Preview (DBR 16.4+).

Note: Il fallimento in addNewColumns è voluto: il job va riavviato, quindi metti retry sul task. Type widening è Preview: citalo, non costruirci sopra.

<!-- slide light | eyebrow: 09 - Dati sporchi | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/patterns -->
## Rescued data: niente si perde in silenzio

Auto Loader aggiunge una colonna `_rescued_data` quando inferisce lo schema.

- Contiene colonne mancanti nello schema, tipi non corrispondenti e differenze di maiuscole.
- È un blob JSON con il **path del file sorgente**.
- Si rinomina con `rescuedDataColumn`.

```sql
SELECT order_id, _rescued_data
FROM <catalog>.dev_bronze.partner_orders
WHERE _rescued_data IS NOT NULL;
```

Note: È la rete di sicurezza del bronze: tieni i dati grezzi, correggi in silver (modulo 06). Interrogala spesso, altrimenti nasconde i problemi.

<!-- slide light | eyebrow: 10 - Rilevamento | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes -->
## Come trova i file nuovi?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📂 Directory listing
Il default. Elenca la cartella. Nessun permesso extra.
</div>
<div class="card" markdown="1">
#### 🔔 File notification
Usa i servizi di coda nel tuo account cloud. I docs consigliano i file events per la maggior parte dei carichi.
</div>
<div class="card" markdown="1">
#### 📦 Sui volumi
Il directory listing è supportato. La file notification senza file events no.
</div>
</div>

File events: S3, ADLS, GCS con DBR 14.3 LTS o superiore. I docs consigliano di passare dal directory listing ai file events.

Note: I docs dicono che Databricks consiglia la file notification con file events per la maggior parte dei carichi. Sui volumi nel lab restiamo col listing. Le due sotto-pagine con i passi di configurazione non sono state lette: rimanda lì.

<!-- slide light | eyebrow: 11 - Connect | src: https://docs.databricks.com/aws/en/ingestion/overview -->
## Lakeflow Connect: connettori per tipo di sorgente

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Database
MySQL, PostgreSQL, Oracle, SQL Server, con change data capture.
</div>
<div class="card" markdown="1">
#### SaaS
Salesforce, HubSpot, Jira, Workday.
</div>
<div class="card" markdown="1">
#### File e streaming
Cloud storage, Google Drive, SharePoint. Kafka, RabbitMQ.
</div>
</div>

Poi: connettori query-based (senza CDC), scrittura diretta con la Zerobus Ingest API, e community connector **senza SLA Databricks**.

<div class="callout warn" markdown="1">
Controlla la pagina dei connettori prima di promettere una sorgente.
</div>

Note: La pagina overview non indica etichette Beta o GA, quindi non le diamo. La Free Edition esclude i connettori database con CDC, perché il loro gateway richiede compute classico.

<!-- slide light | eyebrow: 12 - Sorgenti | src: https://docs.databricks.com/aws/en/ingestion/sftp, https://docs.databricks.com/aws/en/connect/streaming/kafka -->
## SFTP e Kafka come da documentazione

**SFTP**: un file connector che "estende Auto Loader". Servono Unity Catalog, una connection, DBR 17.3+.

```sql
CREATE OR REFRESH STREAMING TABLE sftp_bronze
AS SELECT * FROM STREAM read_files(
  "sftp://<user>@<host>:<port>/<path>", format => "csv")
```

Non supportato in `COPY INTO`, `spark.read` o `dbutils.ls`.

**Kafka**: sorgente Structured Streaming. Servono `kafka.bootstrap.servers` e una tra `subscribe`, `subscribePattern`, `assign`. Key e value arrivano come **binary**: fai il cast.

Per il caricamento batch incrementale i docs indicano Kafka con `Trigger.AvailableNow`.

Note: Nessuna delle due pagine mostra una etichetta di maturità, quindi non ne mostriamo. La chiave privata PEM è l'autenticazione SFTP raccomandata. L'autenticazione Kafka ha una pagina sua, non letta.

<!-- slide light | eyebrow: 13 - Federation | src: https://docs.databricks.com/aws/en/query-federation/ -->
## Lakehouse Federation: interroga i dati dove stanno

- Accesso governato e **in sola lettura** a dati esterni tramite foreign catalog di Unity Catalog.
- Query federation: JDBC con pushdown verso MySQL, PostgreSQL, SQL Server, Snowflake, BigQuery e altri.
- Catalog federation: le query girano su compute Databricks sull'object storage (per esempio Glue, metastore Hive).
- Passi: connection, foreign catalog, grant, query.

Ottima per report ad hoc e proof of concept. Per volumi alti o bassa latenza i docs indicano Lakeflow Connect.

Note: Il titolo della pagina è "Connect to external databases and catalogs". Il SQL esatto delle connection non è su quella pagina: leggi in aula le pagine collegate.

<!-- slide dark | eyebrow: 14 - Live | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog, https://docs.databricks.com/aws/en/volumes/utility-commands -->
## Lab: dai file al bronze

<div class="flow" markdown="1">
<span class="step">batch 1</span><span class="arrow">→</span><span class="step">Auto Loader</span><span class="arrow">→</span><span class="step">batch 2 (colonna nuova)</span><span class="arrow">→</span><span class="step gold">rescue</span><span class="arrow">→</span><span class="step">batch 3: errore, rilancio</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle run land_and_ingest -t dev --profile <your-profile>

*Landed 3 files (150 rows) for batch 1*

*Rows now in ...bronze.partner_orders: 150*
</div>
{: .fragment }

Checkpoint e schema stanno nel volume, **fuori** dalla cartella sorgente. L'output atteso segue codice e docs: l'autore non ha eseguito il lab.

Note: Apri lab/README.md. Tutto si distribuisce con un bundle (convenzioni del modulo 09). Dì chiaramente che il lab è scritto dai docs e non eseguito dall'autore.

<!-- slide light | eyebrow: 15 - Trappole | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema, https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔤 Tutto è stringa
Dimenticato `inferColumnTypes`. Gli importi arrivavano come testo.
</div>
<div class="card" markdown="1">
#### 🕳️ Nessuno leggeva `_rescued_data`
La rete di sicurezza funziona solo se qualcuno guarda.
</div>
<div class="card" markdown="1">
#### 💥 Lo stream è fallito apposta
`addNewColumns` e `failOnNewColumns` falliscono per design. Metti i retry.
</div>
</div>

<div class="callout danger" markdown="1">
Checkpoint e schema: tienili in una location gestita da Unity Catalog, mai annidati sotto la directory della tabella (docs), e non cancellarli a mano: contengono lo stato dello stream. Inoltre: `COPY INTO` per una cartella che va verso i milioni di file, un connettore promesso a memoria, il `value` di Kafka letto come testo (è binary).
</div>

Note: Le trappole su stringhe, rescued data e modalità che falliscono sono nei docs. Il consiglio sulla posizione viene dalla pagina Unity Catalog. Che cancellare a mano il checkpoint sia un problema è una nostra inferenza dal fatto che il checkpoint conserva lo stato dei file (RocksDB, secondo la pagina Auto Loader).

<!-- slide dark | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/ -->
## Mini quiz

1. Quale strumento se aspetti milioni di file nel tempo?
2. Cos'è `_rescued_data`?
3. Quale modalità di evoluzione non cambia mai lo schema, lascia andare lo stream e mette le colonne nuove nella colonna rescued data?
4. Come chiamano i docs l'alternativa raccomandata a `COPY INTO`?

Risposte: Auto Loader. Un blob JSON dei dati che non entravano nello schema, con il path del file. `rescue`. Le streaming table (`CREATE STREAMING TABLE`).

<div class="joke" markdown="1">
Le risposte sono in fondo. Gigi non vota.
</div>

Note: Due minuti, poi rivela. Il quiz completo è nella pagina di teoria.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/ingestion/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Domatore di Ingestion
- Sai scegliere tra Auto Loader, COPY INTO, streaming table, Lakeflow Connect e federation.
- Sai caricare file da un volume in bronze e controllare l'evoluzione dello schema.
- Sai trovare i dati sporchi in `_rescued_data`.
- Dopo: il lab, il riepilogo teorico, poi il modulo 05 (pipeline).
</div>

Note: Recap: parti dal livello più gestito adatto; i file passano da Auto Loader o streaming table; database e SaaS da Lakeflow Connect; leggere sul posto è federation. SFTP e Kafka sono documentati, controlla la maturità sulla pagina.

