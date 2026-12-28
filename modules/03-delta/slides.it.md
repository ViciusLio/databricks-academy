<!-- slide title | eyebrow: 03 - Delta Lake -->
# Delta Lake: il <span class="accent">ciclo di vita</span> di una tabella

Creare, fare upsert, far evolvere lo schema, tornare indietro nel tempo e tenere la tabella in salute. Una tabella di ordini sintetici, dall'inizio alla fine.

Note: Circa 55 minuti. Prerequisito: modulo 02 (Unity Catalog), perché le tabelle vivono in un catalog e uno schema. Il lab usa solo dati sintetici e lo stesso layout di bundle del modulo 09.

<!-- slide dark | eyebrow: Inferno - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_V -->
<p class="canto-verse">che ricordarsi del tempo felice<br>ne la miseria; e ciò sa ’l tuo dottore.</p>

<small>Dante, Inferno V, vv. 122-123</small>

**Rifacimento:** Non duole ricordare il tempo bello:<br>ogni versione è un ieri messo in salvo,<br>e con RESTORE si riapre il cancello.

<small>*In breve: Non fa male ricordare il tempo bello: ogni versione è un ieri messo in salvo e con RESTORE si torna indietro (finché VACUUM non ha tolto i file).*</small>

Nigredo, l’annerimento: le tabelle Delta e il loro ciclo di vita.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/delta/ -->
## La missione di Sara

<p class="mission">Sara lavora a DataDevilAngel. Una notte un filtro sbagliato sostituisce l'intera tabella `orders` con 12 righe. Alle 8:00 la dashboard è vuota e il titolare vuole sapere quanti ordini sono arrivati ieri.</p>

<div class="joke" markdown="1">
La prima idea di Sara è stata dare la colpa a Gigi, lo script legacy che nessuno osa toccare. Gigi ha un alibi: gira solo la domenica.
</div>

Note: Storia inventata, azienda e dati fittizi. La battuta è solo cornice. Il resto del modulo risponde: come è successo, e come si torna indietro?

<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/delta/ -->
## Cos'è Delta Lake

- Delta Lake è lo storage layer sotto le tabelle di un lakehouse su Databricks. È open source.
- Secondo i docs "estende i file Parquet con un transaction log basato su file, per transazioni ACID e gestione scalabile dei metadati".
- È il default: se non dici altro, le tabelle su Databricks sono tabelle Delta Lake.
- Ogni scrittura crea una nuova versione della tabella.

<div class="callout tip" markdown="1">
Modello mentale: i file Parquet contengono le righe, il log sa quali file appartengono a quale versione.
</div>

Note: Non entrare nei dettagli delle versioni del protocollo. Il log ha un protocollo aperto che altri sistemi possono leggere, dicono i docs.

<!-- slide light | eyebrow: 03 - Concetto | src: https://docs.databricks.com/aws/en/delta/history, https://docs.databricks.com/aws/en/delta/ -->
## Il transaction log

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Commit
Ogni versione della tabella è un file JSON nella cartella del log.
</div>
<div class="card" markdown="1">
#### Checkpoint
Le versioni vengono aggregate in file checkpoint Parquet. La frequenza non la decidi tu.
</div>
<div class="card" markdown="1">
#### History
`DESCRIBE HISTORY` mostra i commit, dal più recente.
</div>
</div>

```sql
DESCRIBE HISTORY main.sales.orders;
DESCRIBE HISTORY main.sales.orders LIMIT 1;   -- ultima operazione
```

Note: Il log sta accanto ai dati (la cartella del transaction log). La pagina history descrive versioni JSON e checkpoint Parquet. Il time travel si appoggia a questo log.

<!-- slide light | eyebrow: 04 - Concetto | src: https://docs.databricks.com/aws/en/optimizations/isolation/isolation-levels -->
## ACID senza lezione di teoria

- Chi legge vede sempre uno snapshot coerente: le letture usano snapshot isolation.
- Il livello di isolamento di scrittura di default è **WriteSerializable**: solo le scritture sono serializzabili, non le letture.
- **Serializable** è il livello più forte. Si imposta per tabella:

```sql
ALTER TABLE my_table SET TBLPROPERTIES ('delta.isolationLevel' = 'Serializable');
```

- Con Serializable, un'operazione successiva in conflitto fallisce con un errore di conflitto e va rilanciata.

Note: Attenzione alle parole. I docs dicono che le scritture avvengono in ordine seriale e i lettori vedono uno snapshot coerente. Non usano l'espressione "optimistic concurrency" nelle pagine sull'isolamento, quindi non la insegniamo come affermazione dei docs.

<!-- slide light | eyebrow: 05 - Concetto | src: https://docs.databricks.com/aws/en/tables/managed -->
## Managed table in Unity Catalog

- Le managed table sono "il tipo di tabella di default e raccomandato" per Delta Lake e Apache Iceberg. Unity Catalog gestisce storage e ottimizzazione.
- `CREATE TABLE` senza `USING` crea una tabella Delta.
- `DROP TABLE` non è definitivo: di default la tabella è recuperabile per **7 giorni**, poi i file dati vengono eliminati.
- `UNDROP TABLE` recupera tabelle managed ed external eliminate (sintassi: controlla i docs).

```sql
DROP TABLE IF EXISTS main.sales.orders;   -- recuperabile per 7 giorni di default
```

Note: I docs citano il comando UNDROP TABLE per il recupero; non ne abbiamo letto la pagina di sintassi, quindi controllala prima della demo. Il periodo di recupero configurabile (0 ore, oppure da 7 a 30 giorni) è etichettato Public Preview: non insegnarlo come GA.

<!-- slide light | eyebrow: 06 - Costruire | src: https://docs.databricks.com/aws/en/tables/clustering -->
## Creare una tabella con liquid clustering

```sql
CREATE TABLE orders (
  order_id INT, customer STRING, product STRING,
  amount DOUBLE, order_date DATE, status STRING
) CLUSTER BY (order_date);

CREATE TABLE orders_copy CLUSTER BY (order_date) AS SELECT * FROM orders;
```

- Fino a **quattro** chiavi di clustering.
- Cambiare chiavi dopo: `ALTER TABLE orders CLUSTER BY (customer, order_date);`
- Togliere il clustering: `ALTER TABLE orders CLUSTER BY NONE;`
- I docs raccomandano il liquid clustering per tutte le nuove tabelle.

Note: Nel CTAS, CLUSTER BY va dopo il nome della tabella, non nella SELECT. GA per le tabelle Delta con Databricks Runtime 15.4 LTS e successivi. Scegli le chiavi tra le colonne che filtri di più. La variante "automatica" richiede predictive optimization; non insegniamo un letterale CLUSTER BY AUTO perché la pagina non lo mostra.

<!-- slide light | eyebrow: 07 - Scegliere | src: https://docs.databricks.com/aws/en/tables/clustering, https://docs.databricks.com/aws/en/tables/partitions -->
## Clustering, partitioning e Z-order

| Situazione (docs) | Cosa fare |
|---|---|
| Tabella nuova | Si raccomanda il liquid clustering |
| Sotto 1 TB | Non partizionare |
| Da 1 TB a 100 TB | Liquid clustering al posto del partitioning |
| 100 TB o più | Il partitioning può aiutare; prima prova il clustering |
| Per partizione, se partizioni | Almeno 1 GB di dati |

- Il liquid clustering "sostituisce partitioning e ZORDER". Non è compatibile con loro.
- Tabelle vecchie: `ALTER TABLE ... REPLACE PARTITIONED BY WITH CLUSTER BY` (serve un runtime recente, controlla la pagina).

Note: I vecchi tutorial dicono "partiziona per data e poi ZORDER". Per le tabelle nuove oggi i docs dicono altro. ZORDER BY esiste ancora per le tabelle senza liquid clustering. Una tabella clustered usa writer version 7 e reader version 3 e il protocollo non si può declassare: dillo prima di convertire tabelle condivise.

<!-- slide light | eyebrow: 08 - Costruire | src: https://docs.databricks.com/aws/en/delta/merge -->
## MERGE: update e insert in un colpo

```sql
MERGE INTO orders AS t
USING orders_updates AS s
ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
WHEN NOT MATCHED BY SOURCE THEN DELETE;   -- opzionale: toglie ciò che la source non ha più
```

- Un solo commit atomico: o tutte le modifiche o nessuna.
- `WHEN NOT MATCHED BY SOURCE` supporta UPDATE o DELETE.

Note: La clausola BY SOURCE è documentata per Databricks SQL e Runtime 12.2 LTS e successivi. Attenzione alla variante DELETE con estrazioni parziali: cancella ogni riga del target che la source non contiene.

<!-- slide light | eyebrow: 09 - Trappola | src: https://docs.databricks.com/aws/en/delta/merge, https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-qualify -->
## Trappola del MERGE: una riga source per riga target

- "Solo una riga della tabella source può corrispondere a una data riga del target."
- Se due righe source corrispondono alla stessa riga target, il merge può fallire.
- Rimedio prima del merge: deduplica la source, per esempio tieni l'ultima riga per chiave.

```sql
CREATE OR REPLACE TEMP VIEW orders_updates_clean AS
SELECT * FROM orders_updates
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1;
```

Note: Lo snippet QUALIFY è nostro, SQL standard di Databricks, non copiato dalla pagina merge: eseguilo prima di insegnarlo. I runtime più recenti valutano anche la condizione matched per decidere cosa è un duplicato; la pagina indica la divisione per versione.

<!-- slide light | eyebrow: 10 - Costruire | src: https://docs.databricks.com/aws/en/delta/update-schema, https://docs.databricks.com/aws/en/delta/merge -->
## Cambiare schema senza drammi

```sql
ALTER TABLE orders ADD COLUMNS (coupon STRING AFTER status);

MERGE WITH SCHEMA EVOLUTION INTO orders AS t
USING orders_v2 AS s ON t.order_id = s.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

- Scrittura Python: `.option("mergeSchema", "true")` su un append.
- L'evoluzione automatica dello schema nel MERGE va abilitata a mano (`WITH SCHEMA EVOLUTION`).
- Avviso dei docs: gli aggiornamenti di schema confliggono con tutte le scritture concorrenti e fermano gli stream che leggono la tabella.

Note: WITH SCHEMA EVOLUTION in SQL richiede Databricks Runtime 15.4 LTS e successivi. Esiste la vecchia configurazione Spark globale autoMerge, ma i docs non la raccomandano in produzione. overwriteSchema sostituisce schema e partitioning in un overwrite: usalo con cautela.

<!-- slide light | eyebrow: 11 - Costruire | src: https://docs.databricks.com/aws/en/delta/history -->
## Time travel e RESTORE

```sql
SELECT * FROM orders VERSION AS OF 12;
SELECT * FROM orders TIMESTAMP AS OF '2026-12-01T08:00:00Z';
SELECT * FROM orders@v12;                      -- forma breve

RESTORE TABLE orders TO VERSION AS OF 12;      -- serve il permesso MODIFY
```

- La soluzione per Sara: trova in `DESCRIBE HISTORY` la versione prima del caricamento sbagliato, poi `RESTORE`.
- Il restore è un nuovo commit, quindi finisce anche lui nella history.
- Non si può ripristinare una versione i cui file sono stati rimossi da `VACUUM`.

<div class="joke" markdown="1">
Una tabella senza history è come un paradiso senza lista ospiti: auguri a dimostrare chi è entrato.
</div>

Note: La pagina dei docs suggerisce di usare solo gli ultimi 7 giorni per il time travel, salvo aver alzato entrambe le retention. La history si tiene 30 giorni di default, i file dati 7: sono due orologi diversi.

<!-- slide light | eyebrow: 12 - Manutenzione | src: https://docs.databricks.com/aws/en/tables/operations/optimize, https://docs.databricks.com/aws/en/tables/operations/vacuum -->
## OPTIMIZE e VACUUM

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### OPTIMIZE
Riscrive i file dati. Su una tabella clustered raggruppa i dati per chiave di clustering.
`OPTIMIZE orders;`
</div>
<div class="card" markdown="1">
#### VACUUM
Rimuove i file dati non più usati e più vecchi della soglia. Default: **7 giorni**.
`VACUUM orders DRY RUN;`
</div>
</div>

- `DRY RUN` mostra cosa verrebbe rimosso, non cancella nulla.
- Dopo VACUUM perdi il time travel verso le versioni più vecchie.
- Docs: usa una retention di almeno 7 giorni.

Note: OPTIMIZE non rimuove i vecchi file, lo fa VACUUM (pagina best practices). Per forzare il reclustering: OPTIMIZE ... FULL (runtime 16.0 e successivi). La proprietà delta.deletedFileRetentionDuration regola la retention dei file dati; delta.logRetentionDuration la history (default 30 giorni).

<!-- slide light | eyebrow: 13 - Manutenzione | src: https://docs.databricks.com/aws/en/optimizations/predictive-optimization -->
## Predictive optimization: ci pensa Databricks

- "Esegue automaticamente OPTIMIZE, VACUUM e ANALYZE" ed è abilitata di default.
- Solo per le tabelle **managed** di Unity Catalog (non external).
- Si attiva o disattiva per catalog, schema o tabella:

```sql
ALTER TABLE orders DISABLE PREDICTIVE OPTIMIZATION;   -- oppure ENABLE / INHERIT
```

- Storico di cosa ha fatto: `system.storage.predictive_optimization_operations_history`.
- Gira su serverless compute, fatturata con uno SKU serverless jobs. Se la usi, togli i tuoi job OPTIMIZE schedulati.

Note: Prerequisiti nella pagina: piano Premium o superiore e una region supportata. Free Edition: i docs non la citano (UNVERIFIED). Il consiglio di togliere gli OPTIMIZE schedulati è nella pagina sul clustering.

<!-- slide dark | eyebrow: 14 - Lab | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Lab: la tabella di Sara, dall'inizio alla fine

<div class="flow" markdown="1">
<span class="step">create</span><span class="arrow">→</span><span class="step">merge</span><span class="arrow">→</span><span class="step">evolve</span><span class="arrow">→</span><span class="step">inspect</span><span class="arrow">→</span><span class="step gold">restore</span>
</div>

1. `create`: tabella managed con `CLUSTER BY (order_date)`, 1000 righe
2. `merge`: 100 aggiornamenti + 50 inserimenti in un MERGE
3. `evolve`: nuova colonna `coupon` con MERGE WITH SCHEMA EVOLUTION
4. `inspect`: history, `VERSION AS OF`, `VACUUM DRY RUN`

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run delta_lifecycle -t dev --profile <your-profile>

*4 tasks: create, merge, evolve, inspect*
</div>
{: .fragment }

<div class="joke" markdown="1">
Regola di cucina: assaggi il sugo prima di servirlo, e fai il dry run del VACUUM prima di lanciarlo.
</div>

Note: I passi sono in lab/README.md. La riga dei quattro task è ciò che lo script dovrebbe dare, non un run reale incollato. Free Edition: il serverless è compatibile, ma CLI e bundle non sono citati nei docs della Free Edition, quindi prova prima.

<!-- slide light | eyebrow: 15 - Trappole | src: https://docs.databricks.com/aws/en/tables/operations/vacuum, https://docs.databricks.com/aws/en/delta/deletion-vectors, https://docs.databricks.com/aws/en/tables/clustering -->
## Dove Sara si è scottata

- **VACUUM con retention corta**: rompe il time travel e può cancellare file che un job lungo non ha ancora committato. Il controllo di sicurezza si può spegnere; non farlo.
- **Partizionare una tabella piccola** "per abitudine": sotto 1 TB i docs dicono di non farlo.
- **Mischiare clustering con partitioning o ZORDER**: non compatibili.
- **Chiavi duplicate nella source del MERGE**: il merge può fallire.
- **Deletion vectors**: il default per le tabelle nuove dipende da un'impostazione del workspace che varia per region. Controlla, non dare per scontato.
- **Cambio di schema durante uno stream**: lo stream si ferma.

Note: Per ogni trappola una frase su come si manifesta. Per i deletion vectors serve REORG TABLE ... APPLY (PURGE) prima che VACUUM rimuova i dati delle righe cancellate (pagina vacuum).

<!-- slide light | eyebrow: 17 - Quiz | src: https://docs.databricks.com/aws/en/tables/operations/vacuum, https://docs.databricks.com/aws/en/tables/clustering -->
## Mini quiz

1. Quali due cose formano una tabella Delta?
2. Lanci `VACUUM orders` con i default. Quanto deve essere vecchio un file dati per essere rimosso?
3. Una tabella può usare insieme `CLUSTER BY` e `PARTITIONED BY`?
4. Il tuo MERGE fallisce. La source ha due righe per un `order_id`. Cosa fai?

Note: Risposte. 1) File dati Parquet più transaction log. 2) Più vecchio della soglia di default di 7 giorni, e non più referenziato dalla versione corrente. 3) No: il clustering non è compatibile con partitioning o ZORDER. 4) Deduplica prima la source.
<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/delta/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Viaggiatore nel Tempo delle Tabelle
- Creare una tabella Delta managed con liquid clustering
- Fare upsert con MERGE e far evolvere lo schema in sicurezza
- Tornare indietro nel tempo e fare RESTORE dopo un caricamento sbagliato
- Tenere in salute una tabella con OPTIMIZE, VACUUM e predictive optimization
- Prossimi passi: il lab (`lab/README.md`) e la pagina di teoria.
</div>

Note: Riepilogo in un respiro: Delta è Parquet più un log; managed table più liquid clustering; MERGE con una riga source per chiave; time travel finché i file esistono; OPTIMIZE e VACUUM oppure predictive optimization. Chiedi chi lancerebbe RESTORE alle 8:01 per salvare la dashboard.
