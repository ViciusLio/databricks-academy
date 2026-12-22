# Riepilogo teorico: Lakeflow Spark Declarative Pipelines

Nomi: il prodotto era Delta Live Tables (DLT), poi Lakeflow Declarative Pipelines, oggi è **Lakeflow Spark Declarative Pipelines (SDP)**; la pagina di ingresso della doc si intitola "Spark Declarative Pipelines on Lakeflow" ([doc](https://docs.databricks.com/aws/en/ldp/); cambio nome: [release note](https://docs.databricks.com/aws/en/release-notes/product/2025/november#lakeflow-declarative-pipelines-has-been-renamed-to-lakeflow-spark-declarative-pipelines)). Il riferimento Python dice che il modulo `dlt` "è stato sostituito" da `pyspark.pipelines` e che `dlt` si può ancora usare ([riferimento Python](https://docs.databricks.com/aws/en/ldp/developer/python-ref)).

## Concetti chiave
- Una **pipeline** è l'unità di sviluppo ed esecuzione; contiene flow, streaming table, materialized view e sink ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
- Una **streaming table** elabora ogni record una volta, per sorgenti append-only; la doc la consiglia per la maggior parte delle ingestioni ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
- Una **materialized view** è ricalcolata quando serve; per join, aggregazioni o sorgenti con righe che cambiano ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
- Una **view** (Python `temporary_view`) è valutata al volo e non persistita ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
- Un **flow** legge una sorgente, applica la logica e scrive su una destinazione ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
- Python: `from pyspark import pipelines as dp`, con `@dp.table` (streaming table), `@dp.materialized_view`, `@dp.temporary_view`, `@dp.append_flow` ([riferimento Python](https://docs.databricks.com/aws/en/ldp/developer/python-ref)). SQL: `CREATE [OR REFRESH] STREAMING TABLE`, `CREATE [OR REFRESH] MATERIALIZED VIEW`, `CREATE FLOW`, `AUTO CDC INTO` ([streaming table](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table), [materialized view](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view), [riferimento SQL](https://docs.databricks.com/aws/en/ldp/developer/sql-ref)).
- File Python e SQL si possono mescolare nella stessa pipeline ([tutorial](https://docs.databricks.com/aws/en/ldp/tutorial-pipelines)).

## Expectations
- Tre azioni: warn (default, righe tenute), drop, fail (l'update fallisce e un update di tabella è annullato con rollback) ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Python: `dp.expect`, `dp.expect_or_drop`, `dp.expect_or_fail` e le varianti `_all` con un dizionario. SQL: `CONSTRAINT nome EXPECT (...) [ON VIOLATION DROP ROW | FAIL UPDATE]` ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- I vincoli non possono usare funzioni Python custom, chiamate a servizi esterni o subquery su altre tabelle; i nomi sono unici per dataset ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Supportate su streaming table, materialized view e view temporanee; non con AUTO CDC FROM SNAPSHOT ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Le metriche di warn e drop stanno nella UI e nell'event log; con fail non si registrano metriche ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).

## AUTO CDC
- "Le API AUTO CDC sostituiscono le API APPLY CHANGES e hanno la stessa sintassi"; APPLY CHANGES esiste ancora ma si consiglia AUTO CDC ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- SQL: `CREATE FLOW ... AS AUTO CDC INTO target FROM stream(source) KEYS (...) SEQUENCE BY ... STORED AS SCD TYPE 1|2`. Python: `dp.create_auto_cdc_flow(target=..., source=..., keys=[...], sequence_by=...)` ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- SCD type 1 sovrascrive; type 2 conserva lo storico con `__START_AT` e `__END_AT`, le righe correnti hanno `__END_AT` null ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- I valori di sequenza devono essere ordinabili; NULL non è supportato ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
- Richiede pipeline serverless oppure edition Pro o Advanced ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).

## Modalità, refresh, development e production
- Triggered (default) si ferma dopo l'aggiornamento; continuous continua a elaborare. La doc consiglia un job continuous invece di impostare la pipeline mode su continuous in produzione ([pipeline mode](https://docs.databricks.com/aws/en/ldp/concepts/pipeline-mode)).
- Gli update da UI o editor usano il comportamento fast-start (cluster riusato, retry disattivati); quelli da Jobs o API usano retry automatici ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Il full refresh svuota streaming table e checkpoint e rielabora tutti i record; la doc lo consiglia solo se necessario. `pipelines.reset.allowed = false` lo blocca per tabella ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Il target del bundle con `mode: development` marca le pipeline `development: true`; `mode: production` verifica `development: false` ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)).
- Le pipeline serverless richiedono Unity Catalog e l'edition ADVANCED ([serverless](https://docs.databricks.com/aws/en/ldp/serverless)).

## Risorsa bundle e CLI
- Le chiavi di `resources.pipelines.<nome>` includono name, catalog, schema, serverless, libraries, configuration, channel, edition, run_as. Esattamente uno tra schema e target (legacy) ([risorse bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)).
- Le chiavi di configuration si leggono con `spark.conf.get("chiave")` in Python e `${chiave}` in SQL ([parameters](https://docs.databricks.com/aws/en/ldp/parameters)).
- `databricks bundle run [flags] [KEY]` esegue un job, pipeline, app o script ([comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Buone pratiche
- Streaming table per l'ingestione, materialized view per join e aggregazioni ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
- Preferisci serverless per le nuove pipeline ([serverless](https://docs.databricks.com/aws/en/ldp/serverless)).
- Metti le regole nelle expectations. La pagina: drop rimuove i record non validi; fail "quando i record non validi sono inaccettabili" ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
- Full refresh raramente ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Nostro consiglio, non una frase della doc: deploy di dev e prod dallo stesso bundle con schema diversi. Deployment modes: [doc](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes).

## Trappole comuni
- Le funzioni dataset devono restituire un DataFrame; niente `collect()`, `count()`, `toPandas()`, `save()`, `saveAsTable()`, `start()`, `toTable()` dentro ([riferimento Python](https://docs.databricks.com/aws/en/ldp/developer/python-ref)).
- `ALTER TABLE` non è ammesso sulle streaming table ([streaming table](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table)).
- YAML o codice vecchio: `import dlt`, `apply_changes`, `target:`. `target` è legacy a favore di `schema` ([risorse bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)).
- Impostare `edition` sotto ADVANCED con `serverless: true` va contro il requisito serverless ([serverless](https://docs.databricks.com/aws/en/ldp/serverless)).
- Un full refresh rielabora dalla sorgente: i file non più presenti nella cartella sorgente vengono rimossi dalla tabella di destinazione ([updates](https://docs.databricks.com/aws/en/ldp/updates)).
- Free Edition: una pipeline attiva per tipo di pipeline ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)); CLI e bundle su Free Edition non sono documentati, prova prima.

## Quiz (5 domande, risposte in fondo)
1. Quale azione delle expectations tiene le righe errate e registra solo una metrica?
2. Cosa sostituisce APPLY CHANGES e cosa cambia nella sintassi?
3. Quale tipo di dataset va bene per un join con aggregazione, e perché?
4. Cosa controlla `mode: production` sulle pipeline di un target?
5. Perché non si chiama mai `count()` dentro una funzione dataset?

**Risposte**
1. Warn (`EXPECT` / `dp.expect`), il default ([expectations](https://docs.databricks.com/aws/en/ldp/expectations)).
2. AUTO CDC (`AUTO CDC INTO`, `create_auto_cdc_flow`); stessa sintassi ([CDC](https://docs.databricks.com/aws/en/ldp/cdc)).
3. Materialized view: ricalcolata quando serve, adatta a join e aggregazioni ([concetti](https://docs.databricks.com/aws/en/ldp/concepts)).
4. Che le pipeline siano `development: false` ([deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)).
5. Le funzioni dataset devono restituire un DataFrame; azioni come `count()` non sono ammesse ([riferimento Python](https://docs.databricks.com/aws/en/ldp/developer/python-ref)).

## Fonti ufficiali
- [Spark Declarative Pipelines on Lakeflow](https://docs.databricks.com/aws/en/ldp/) | [Concetti](https://docs.databricks.com/aws/en/ldp/concepts) | [Expectations](https://docs.databricks.com/aws/en/ldp/expectations) | [AUTO CDC](https://docs.databricks.com/aws/en/ldp/cdc)
- [Updates](https://docs.databricks.com/aws/en/ldp/updates) | [Pipeline mode](https://docs.databricks.com/aws/en/ldp/concepts/pipeline-mode) | [Parameters](https://docs.databricks.com/aws/en/ldp/parameters) | [Serverless](https://docs.databricks.com/aws/en/ldp/serverless)
- [Risorse bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) | [Tutorial pipelines](https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial) | [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) | [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
