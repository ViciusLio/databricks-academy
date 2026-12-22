<!-- slide title | eyebrow: 05 - Pipelines -->
# Lakeflow Pipelines: <span class="accent">dichiara</span> il flusso dei dati

Tu dici cosa devono contenere le tabelle. La pipeline decide come tenerle aggiornate.

Note: Circa 55 minuti. Nome attuale: Lakeflow Spark Declarative Pipelines (SDP). La pagina di ingresso della documentazione si intitola "Spark Declarative Pipelines on Lakeflow". Nome precedente: Delta Live Tables (DLT). Usiamo i nomi attuali e spieghiamo quelli vecchi quando li trovate nel codice datato.

<!-- slide dark | eyebrow: Purgatorio - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_I -->
<p class="canto-verse">Per correr miglior acque alza le vele<br>omai la navicella del mio ingegno,<br>che lascia dietro a sé mar sì crudele;</p>

<small>Dante, Purgatorio I, vv. 1-3</small>

**Rifacimento:** Sara dichiara soltanto il disegno;<br>dove si va, lo dicono le query,<br>e a tutto il resto pensa un altro ingegno.

<small>*In breve: Sara dichiara solo il disegno (cosa devono contenere le tabelle); la rotta la ricava la pipeline dalle query, un altro ingegno.*</small>

Albedo, l’imbiancamento: Lakeflow Pipelines.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/ldp/ -->
## La missione di Sara

<p class="mission">Sara, a DataDevilAngel, eredita Gigi: una catena di 14 notebook che costruisce il report ordini di ogni giorno. Un file sbagliato alle 3 di notte e tutta la catena si ferma. La sua missione: trasformare la catena in tabelle che si aggiornano da sole e rifiutano gli ordini errati.</p>

<div class="joke" markdown="1">
Gigi gira da prima che la prima aureola fosse lucidata. Nessuno ha il coraggio di chiedere come.
</div>

Note: Chiedete chi ha una catena di notebook così. La pipeline non è magia: è la stessa logica scritta come definizioni di tabelle, con le dipendenze dedotte dalle query. La battuta è solo una battuta, senza affermazioni tecniche.
<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/ldp/, https://docs.databricks.com/aws/en/ldp/concepts -->
## Cos'è una pipeline?

- Una **pipeline** è "l'unità di sviluppo ed esecuzione". Contiene flow, streaming table, materialized view e sink.
- Scrivi file SQL o Python. Non pianifichi ogni passo: la pipeline costruisce il grafo delle dipendenze.
- Nomi: Delta Live Tables (DLT) è diventato Lakeflow Declarative Pipelines, poi **Lakeflow Spark Declarative Pipelines**. Il progetto Apache Spark ha le sue Spark Declarative Pipelines.

<div class="callout tip" markdown="1">
Modello mentale: una pipeline è una cartella di definizioni di tabelle. La lanci e ogni tabella viene aggiornata nell'ordine giusto.
</div>

<div class="flow" markdown="1">
<span class="step">file landing</span><span class="arrow">→</span><span class="step">bronze</span><span class="arrow">→</span><span class="step">silver + expectations</span><span class="arrow">→</span><span class="step gold">vista gold</span>
</div>

<div class="joke" markdown="1">
Il grafo delle dipendenze è una ricetta: prima l'impasto, poi i condimenti.
</div>

Note: FACTS registra il cambio di nome da DLT. Il riferimento Python dice che il modulo dlt è stato sostituito da pyspark.pipelines e che dlt si può ancora usare. Vecchi post e notebook dicono ancora DLT.

<!-- slide light | eyebrow: 03 - Concetto | src: https://docs.databricks.com/aws/en/ldp/concepts -->
## Tre tipi di dataset

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Streaming table
Elabora ogni nuovo record una volta, per sorgenti append-only. La doc la consiglia per la maggior parte delle ingestioni.
</div>
<div class="card" markdown="1">
#### Materialized view
Risultato batch ricalcolato quando serve. Ottima per join e aggregazioni.
</div>
<div class="card" markdown="1">
#### View
Valutata al volo, non salvata. Nome Python: `temporary_view`.
</div>
</div>

Un **flow** legge una sorgente, applica la tua logica e scrive su una destinazione. Di solito è implicito.

Note: Regola dalla pagina dei concetti: sorgente che cresce e bassa latenza, streaming table. Aggregazioni, join o righe aggiornate o cancellate alla sorgente, materialized view. La view serve per passaggi intermedi che non vuoi pubblicare.

<!-- slide light | eyebrow: 04 - Sintassi | src: https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table, https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view -->
## SQL: due istruzioni per iniziare

```sql
CREATE OR REFRESH STREAMING TABLE customers_bronze
AS SELECT * FROM STREAM read_files(
  "/Volumes/<catalog>/<schema>/landing/customers",
  format => "json");

CREATE OR REFRESH MATERIALIZED VIEW revenue_by_city
AS SELECT city, SUM(amount) AS revenue
FROM orders_silver GROUP BY city;
```

- La query di una streaming table deve essere in streaming: usa `STREAM`.
- `OR REFRESH` è facoltativo nella sintassi documentata.

Note: Sintassi dalle pagine CREATE STREAMING TABLE e CREATE MATERIALIZED VIEW (pipelines): CREATE [OR REFRESH] [PRIVATE] ... Gli esempi usano OR REFRESH. I percorsi sono segnaposto.

<!-- slide light | eyebrow: 05 - Sintassi | src: https://docs.databricks.com/aws/en/ldp/developer/python-ref, https://docs.databricks.com/aws/en/ldp/tutorial-pipelines -->
## Python: il modulo attuale

```python
from pyspark import pipelines as dp

@dp.table
def orders_bronze():
    return (spark.readStream.format("cloudFiles")
            .option("cloudFiles.format", "json")
            .load(f"{landing}/orders"))

@dp.materialized_view
def revenue_by_city():
    return spark.read.table("orders_silver")...
```

Codice vecchio: `import dlt`, `@dlt.table`, `@dlt.view`. Funziona ancora, ma la doc consiglia `pipelines`.

Note: Mappa dalla tabella della doc: @dlt.table su dataframe streaming diventa @dp.table, @dlt.table su dataframe batch diventa @dp.materialized_view, @dlt.view diventa @dp.temporary_view. Le funzioni devono restituire un DataFrame; niente collect, count o saveAsTable dentro.

<!-- slide light | eyebrow: 06 - Qualità | src: https://docs.databricks.com/aws/en/ldp/expectations -->
## Expectations: regole di qualità nella tabella

| Azione | SQL | Python | Cosa succede |
|---|---|---|---|
| warn | `EXPECT` | `dp.expect` | righe errate tenute, metrica registrata |
| drop | `... ON VIOLATION DROP ROW` | `dp.expect_or_drop` | righe errate rimosse |
| fail | `... ON VIOLATION FAIL UPDATE` | `dp.expect_or_fail` | l'update fallisce, rollback |

```sql
CONSTRAINT valid_amount EXPECT (amount > 0) ON VIOLATION DROP ROW
```

Note: I vincoli devono essere SQL semplice: niente funzioni Python, chiamate esterne, subquery su altre tabelle. Warn è il default. Con fail non ci sono metriche, perché l'update fallisce. Le metriche di warn e drop stanno nella UI della pipeline e nell'event log. La pagina negli esempi usa dp.expect; copiate gli esempi.

<!-- slide light | eyebrow: 07 - Demo | src: https://docs.databricks.com/aws/en/ldp/expectations -->
## Dal vivo: tre regole sulla tabella silver

```python
@dp.table
@dp.expect("known_status", "status IN ('new','paid','shipped')")
@dp.expect_or_drop("has_order_id", "order_id IS NOT NULL")
@dp.expect_or_drop("positive_amount", "amount > 0")
def orders_silver():
    return spark.readStream.table("orders_bronze")...
```

I nostri dati sintetici hanno due righe errate di proposito. Dopo il run apri la pipeline, scheda Tables, **View data quality**.

Note: Il lab genera 202 ordini, 2 errati apposta: order_id nullo e importo negativo. Aspettatevi 2 righe scartate nelle metriche. Se i numeri sono diversi non modificate la slide: controllate generatore e run.

<!-- slide light | eyebrow: 08 - CDC | src: https://docs.databricks.com/aws/en/ldp/cdc -->
## AUTO CDC: applicare un change feed

```sql
CREATE OR REFRESH STREAMING TABLE customers_current;

CREATE FLOW customers_cdc_flow AS AUTO CDC INTO customers_current
FROM stream(customers_bronze)
KEYS (customer_id)
APPLY AS DELETE WHEN operation = "DELETE"
SEQUENCE BY seq
COLUMNS * EXCEPT (operation, seq)
STORED AS SCD TYPE 1;
```

- Python: `dp.create_auto_cdc_flow(...)`. SCD type 2 conserva lo storico.
- Vecchio nome: **APPLY CHANGES**. Doc: le API AUTO CDC lo "sostituiscono", stessa sintassi.

Note: SEQUENCE BY ordina le modifiche, così gli eventi in ritardo non sovrascrivono dati più recenti; i valori NULL nella sequenza non sono supportati. Il type 2 aggiunge __START_AT e __END_AT, le righe correnti hanno __END_AT null. AUTO CDC richiede pipeline serverless oppure edition Pro o Advanced.

<!-- slide light | eyebrow: 09 - Esecuzione | src: https://docs.databricks.com/aws/en/ldp/concepts/pipeline-mode, https://docs.databricks.com/aws/en/ldp/updates -->
## Triggered o continuous? Refresh o full refresh?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕐 Triggered (default)
Aggiorna tutte le tabelle con i dati disponibili, poi si ferma.
</div>
<div class="card" markdown="1">
#### 🌊 Continuous
Elabora i dati man mano che arrivano. Per i run continui la doc consiglia un *job* continuous invece della modalità continuous della pipeline.
</div>
<div class="card" markdown="1">
#### 🔄 Refresh
Elabora i nuovi record.
</div>
<div class="card" markdown="1">
#### 💣 Full refresh
Svuota streaming table e checkpoint e rielabora tutto. Solo se serve.
</div>
</div>

La proprietà di tabella `pipelines.reset.allowed = false` blocca il full refresh su quella tabella.

<div class="joke" markdown="1">
Il full refresh è lo "spegni e riaccendi" delle pipeline. Funziona, e ci mette un po'.
</div>

Note: Comportamento citato: gli update da UI o editor usano fast-start, orientato al debug (cluster riusato, retry spenti). Da Jobs o API usano retry automatici. "Reset checkpoints" è una terza opzione che mantiene i dati.
<!-- slide light | eyebrow: 10 - Dev vs prod | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/ldp/updates -->
## Development e production

- In un bundle, il target `mode: development` marca le pipeline `development: true`. La modalità production richiede `development: false`.
- Dev aggiunge anche il prefisso `[dev <utente>]` ai nomi.
- Nella UI, i run dall'editor usano fast-start (retry spenti) per vedere subito gli errori. I run da Jobs riprovano su errori specifici.

<div class="callout warn" markdown="1">
Nostro consiglio, non una frase della doc: tieni dev e prod in schema diversi, così i due target non scrivono mai le stesse tabelle.
</div>

Note: La tabella delle chiavi della risorsa pipeline non elenca development né continuous come chiavi documentate; il lab imposta development tramite il mode del target, come descrive deployment-modes. Ditelo a voce: evita di copiare YAML vecchio.

<!-- slide light | eyebrow: 11 - Bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial -->
## La pipeline come risorsa del bundle

```yaml
resources:
  pipelines:
    orders_pipeline:
      name: pipelines05_orders
      catalog: ${var.catalog}
      schema: ${var.schema}
      serverless: true
      libraries:
        - file: {path: ../src/pipeline/orders.py}
        - file: {path: ../src/pipeline/customers.sql}
      configuration:
        landing_path: /Volumes/${var.catalog}/${var.schema}/landing
```

File Python e SQL possono stare nella stessa pipeline.

Note: Chiavi dalla pagina resources: name, catalog, schema (target è legacy; esattamente uno tra schema e target), serverless, libraries, configuration. Doc: le pipeline serverless richiedono l'edition ADVANCED, quindi il lab non imposta edition.

<!-- slide dark | eyebrow: 12 - Guarda che succede | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial -->
## Da YAML a tabelle

<div class="flow" markdown="1">
<span class="step">validate</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step">genera file</span><span class="arrow">→</span><span class="step gold">run pipeline</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle validate --profile <your-profile>

*Validation OK!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy --profile <your-profile>

*job e pipeline creati, nomi con prefisso [dev <tu>]*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run generate_landing --profile <your-profile>

*Wrote synthetic files under /Volumes/...*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run orders_pipeline --profile <your-profile>

*update completato: 2 ordini scartati dalle expectations*
</div>
{: .fragment }

`bundle run` prende la chiave della risorsa. Controlla i flag per le pipeline (`--refresh-all`, `--full-refresh-all`) con `--help` sulla tua CLI.

Note: Fate comparire un frammento alla volta e dite cosa fa ogni comando prima dell'output. Gli output sono i risultati attesi del README del lab, derivati dal generatore con seed fisso; se un run reale differisce, fidatevi del run.
<!-- slide light | eyebrow: 13 - Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Gira su Free Edition?

- Free Edition è solo serverless e la tabella dei limiti dice "One active pipeline per pipeline type".
- Una pipeline serverless rientra in questi limiti.
- **Non documentato:** se CLI e bundle funzionano su Free Edition. Provate prima di promettere. Alternativa: incollare i due file sorgente nell'editor delle pipeline.

Note: Incertezza dichiarata: FACTS elenca CLI e bundle su Free Edition come UNVERIFIED. Il modulo è marcato partial.

<!-- slide dark | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/developer/python-ref, https://docs.databricks.com/aws/en/ldp/updates -->
## Dove Sara si è scottata

<div class="callout danger" markdown="1">
**Scottatura 1.** Ha chiamato `count()` dentro una funzione dataset per "controllare la dimensione". Le funzioni dataset devono restituire un DataFrame.
</div>

<div class="callout warn" markdown="1">
**Scottatura 2.** Ha usato `fail` su ogni regola. Una riga errata ha fatto fallire l'update. Bastava `drop`.
</div>

<div class="callout warn" markdown="1">
**Scottatura 3.** Si aspettava le expectations su un flow AUTO CDC FROM SNAPSHOT. Non sono supportate.
</div>

<div class="callout tip" markdown="1">
**Scottatura 4.** Ha incollato `import dlt` da un vecchio post. Funziona ancora, ma la doc consiglia `pyspark.pipelines`. Un full refresh può eliminare record i cui file sorgente non ci sono più: la pagina updates dice che i file non più presenti nella cartella sorgente vengono rimossi dalla tabella di destinazione.
</div>

Note: Entrambe le parti della scottatura 4 stanno nelle pagine updates e riferimento Python (tabella degli esiti del full refresh; dlt si può ancora usare, si consiglia pipelines).
<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/concepts -->
## Mini quiz

1. Quale azione delle expectations ferma l'update?
2. Quale istruzione sostituisce APPLY CHANGES?
3. Streaming table o materialized view per un join con aggregazione?

Note: Risposte nella slide dopo. Lasciate un minuto.

<!-- slide light | eyebrow: 17 - Risposte | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/concepts -->
## Risposte al quiz

1. **fail** (`expect_or_fail`, `FAIL UPDATE`). L'update fallisce e l'update di tabella va in rollback.
2. **AUTO CDC INTO** (Python `create_auto_cdc_flow`).
3. **Materialized view**, secondo la pagina dei concetti.

Note: Se qualcuno ha risposto drop alla 1, spiegate che drop scarta righe ma l'update continua.

<!-- slide dark | eyebrow: 18 - Badge | src: https://docs.databricks.com/aws/en/ldp/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Serafino delle Pipeline
- Sai costruire una pipeline con streaming table e materialized view.
- Sai proteggere la qualità con le expectations e applicare un change feed con AUTO CDC.
- Sai fare il deploy della pipeline come risorsa del bundle su dev e prod.

Prossimi passi: fai il lab, leggi la teoria, poi il modulo 06.
</div>
