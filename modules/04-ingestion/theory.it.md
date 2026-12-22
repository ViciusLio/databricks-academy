# Riepilogo teorico: Ingestion e connettori

Verificato sui docs AWS live il 2026-12-22. Su altri cloud può cambiare. Ciò che i docs non dicono è segnalato.

## Concetti chiave

- **Tre livelli.** Databricks consiglia di partire dal livello più gestito: connettori gestiti (Lakeflow Connect), poi Lakeflow pipelines, poi Structured Streaming. [Hub ingestion](https://docs.databricks.com/aws/en/ingestion/)
- **Auto Loader** elabora in modo incrementale i nuovi file su cloud storage con la sorgente Structured Streaming `cloudFiles`. Formati: JSON, CSV, XML, Parquet, Avro, ORC, text, binary. Posizioni: S3, ADLS, GCS, volumi Unity Catalog. [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/)
- **COPY INTO** carica file in una tabella Delta; è retriable e idempotente, i file già caricati vengono saltati. [COPY INTO](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/)
- **Streaming table**: la via SQL, `CREATE OR REFRESH STREAMING TABLE ... AS SELECT ... FROM STREAM read_files(...)`. Un refresh aggiunge solo i dati nuovi. [Streaming table](https://docs.databricks.com/aws/en/ldp/dbsql/streaming), [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files)
- **Lakeflow Connect** organizza i connettori per tipo di sorgente: database (con CDC), SaaS, file, streaming, query-based, scrittura diretta. [What is Lakeflow Connect?](https://docs.databricks.com/aws/en/ingestion/overview)
- **Lakehouse Federation** dà accesso governato in sola lettura a dati esterni tramite foreign catalog; esiste come query federation (JDBC) e catalog federation. [Federation](https://docs.databricks.com/aws/en/query-federation/)
- **Volumi**: si indirizzano come `/Volumes/<catalog>/<schema>/<volume>/<path>` in Spark, SQL e Python. [Volumi](https://docs.databricks.com/aws/en/volumes/)

## Scegliere lo strumento

| Situazione | Cosa dicono i docs | Fonte |
|---|---|---|
| File, utente SQL | Usa le streaming table: sono l'alternativa raccomandata a `COPY INTO`. | [hub](https://docs.databricks.com/aws/en/ingestion/), [COPY INTO](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/) |
| File in una pipeline | Auto Loader per la maggior parte dell'ingestion da object storage o volumi; streaming table per la maggior parte dei casi. | [Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load) |
| Migliaia di file nel tempo | `COPY INTO` è un'opzione. | [Cloud object storage](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/) |
| Milioni di file o più | Usa Auto Loader (meno operazioni di scoperta, schema evolution migliore). | [Cloud object storage](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/) |
| Sorgente database o SaaS | Connettori gestiti di Lakeflow Connect. | [overview](https://docs.databricks.com/aws/en/ingestion/overview) |
| Query ad hoc senza copiare | Lakehouse Federation; per volumi più alti e bassa latenza i docs raccomandano Lakeflow Connect. | [Federation](https://docs.databricks.com/aws/en/query-federation/) |
| Server SFTP | Il connettore SFTP "estende Auto Loader". Servono Unity Catalog, una connection e DBR 17.3+. Non supportato in `COPY INTO`, `spark.read`, `dbutils.ls`. | [SFTP](https://docs.databricks.com/aws/en/ingestion/sftp) |
| Topic Kafka | Sorgente Structured Streaming `kafka`, o `read_kafka` in SQL. Per il caricamento batch incrementale usa `Trigger.AvailableNow`. | [Kafka](https://docs.databricks.com/aws/en/connect/streaming/kafka) |

Le etichette di maturità (Beta, Preview, GA) non erano indicate nelle pagine overview di Lakeflow Connect, SFTP e Kafka: controllale prima di impegnarti.

## Buone pratiche

1. **Imposta `cloudFiles.schemaLocation`** per attivare inferenza ed evoluzione; tienilo, insieme al checkpoint, in una location gestita da Unity Catalog e non annidato sotto la directory della tabella. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema), [Auto Loader con Unity Catalog](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog)
2. **Scegli la modalità di evoluzione con intenzione.** `addNewColumns` (default senza schema) fallisce una volta e prosegue al riavvio; `rescue` non cambia mai lo schema; `failOnNewColumns` si ferma finché non intervieni; `none` ignora le colonne nuove. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
3. **Ottieni tipi veri.** JSON, CSV e XML inferiscono stringhe salvo `cloudFiles.inferColumnTypes` a `true`; aggiungi `cloudFiles.schemaHints` per ciò che conosci. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
4. **Conserva e interroga `_rescued_data`.** Contiene dati non conformi o inattesi come JSON con il path del file sorgente. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
5. **Usa `trigger(availableNow=True)`** per run incrementali schedulate: lo fa l'esempio Unity Catalog dei docs. [Auto Loader con Unity Catalog](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog)
6. **Modalità di rilevamento:** il directory listing è il default e non richiede permessi extra; i docs consigliano la file notification con file events per la maggior parte dei carichi (S3, ADLS, GCS, DBR 14.3 LTS+). [File detection modes](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes)
7. **Fai riavviare lo stream al job** quando una modalità fallisce per design: i docs consigliano di eseguire gli stream Auto Loader da Lakeflow Jobs perché si riavviino automaticamente. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
8. **Evita il full refresh** di una streaming table la cui sorgente non conserva lo storico completo (i docs: sconsigliato, tronca i dati esistenti). [Streaming table](https://docs.databricks.com/aws/en/ldp/dbsql/streaming)
9. **Fai il cast di `key` e `value` di Kafka:** sono sempre byte array. [Kafka](https://docs.databricks.com/aws/en/connect/streaming/kafka)

## Trappole comuni

- Stringhe ovunque (manca `inferColumnTypes`). [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
- Stupirsi di uno stream che fallisce dopo una colonna nuova: è il comportamento documentato di `addNewColumns`. [Schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema)
- Ignorare `_rescued_data`.
- `COPY INTO` per una cartella che cresce fino a milioni di file. [Cloud object storage](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/)
- Aspettarsi SFTP in `COPY INTO` o `dbutils.ls`. [SFTP](https://docs.databricks.com/aws/en/ingestion/sftp)
- Aspettarsi la file notification sui volumi senza file events: non è supportata. [File detection modes](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-detection-modes)
- Contare sui community connector come se avessero uno SLA: non hanno SLA Databricks. [overview](https://docs.databricks.com/aws/en/ingestion/overview)
- Promettere un connettore o una funzione Free Edition senza controllare: le pagine Free Edition non citano Auto Loader né i volumi ed escludono i connettori database con CDC di Lakeflow Connect. [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 domande, risposte in fondo)

1. Ti aspetti milioni di file nel tempo in un bucket. Quale strumento indicano i docs?
2. Quale opzione attiva inferenza ed evoluzione dello schema in Auto Loader?
3. Compare una colonna nuova nei file. Con `cloudFiles.schemaEvolutionMode = rescue`, dove va e lo stream fallisce?
4. Come chiama l'hub dei docs l'alternativa raccomandata a `COPY INTO` per gli utenti SQL?
5. Vero o falso: Lakehouse Federation permette di scrivere sul database esterno.

**Risposte**

1. Auto Loader (meno operazioni di scoperta di `COPY INTO`).
2. `cloudFiles.schemaLocation`.
3. Nella colonna rescued data (`_rescued_data` di default); lo schema non evolve e lo stream non fallisce.
4. `CREATE STREAMING TABLE` (le streaming table).
5. Falso. Sia query sia catalog federation sono in sola lettura; per scrivere la pagina rimanda alle Spark data source.

## Fonti ufficiali

- https://docs.databricks.com/aws/en/ingestion/
- https://docs.databricks.com/aws/en/ingestion/overview
- https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/
- https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/
- https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/
- https://docs.databricks.com/aws/en/ldp/dbsql/streaming
- https://docs.databricks.com/aws/en/query-federation/
- https://docs.databricks.com/aws/en/ingestion/sftp
- https://docs.databricks.com/aws/en/connect/streaming/kafka
