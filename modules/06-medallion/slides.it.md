<!-- slide title | eyebrow: 06 - Costruire -->
# Medallion <span class="accent">in pratica</span>

Dai file grezzi a una dashboard di cui fidarsi, prima che l'aureola scivoli. Bronze, silver, gold, tra cancellazioni, dati in ritardo e righe sbagliate.

Note: Circa 55 minuti. Prerequisiti: basi di Unity Catalog, Delta e una prima pipeline (modulo 05). Tutto il lab usa dati sintetici. Nome del prodotto nella documentazione: Spark Declarative Pipelines on Lakeflow (noi diciamo Lakeflow Spark Declarative Pipelines, SDP).

<!-- slide dark | eyebrow: Paradiso - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_I -->
<p class="canto-verse">La gloria di colui che tutto move<br>per l’universo penetra, e risplende<br>in una parte più e meno altrove.</p>

<small>Dante, Paradiso I, vv. 1-3</small>

**Rifacimento:** Il bronzo tiene tutto, come piove;<br>l’argento lo controlla e lo misura;<br>l’oro risplende a chi lo legge altrove.

<small>*In breve: La luce di Dante risplende più in una parte che in un’altra: il dato è grezzo nel bronzo, controllato nell’argento, luminoso nell’oro per chi lo legge.*</small>

Citrinitas, l’alba dorata: il medallion in pratica.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## La missione di Sara

<p class="mission">Sara cura la dashboard del fatturato di DataDevilAngel. Lunedì il fatturato di venerdì scorso è 1.350. Martedì, stesso giorno, stesso report, è più basso. Qualcuno ha annullato un ordine, qualcuno ha cancellato un ordine di prova e due righe hanno quantità negativa.</p>

<div class="flow" markdown="1">
<span class="step">file grezzi</span><span class="arrow">→</span><span class="step">?</span><span class="arrow">→</span><span class="step gold">dashboard</span>
</div>

<div class="joke" markdown="1">
Gigi, lo script legacy, dice che va tutto bene. Gigi lo dice sempre.
</div>

Note: Chiedere chi ha mai usato una tabella grezza in un report. Il medallion è la risposta, ma resta un pattern, non magia: la documentazione lo definisce una best practice consigliata, non un obbligo. I numeri sono uno scenario inventato.

<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Tre livelli, tre compiti

La documentazione: livelli che indicano la **qualità** dei dati. Bronze (grezzo), silver (validato), gold (arricchito). I dati migliorano passo dopo passo ("multi-hop").

<div class="flow" markdown="1">
<span class="step">🥉 Bronze: grezzo</span><span class="arrow">→</span><span class="step">🥈 Silver: validato</span><span class="arrow">→</span><span class="step gold">🥇 Gold: arricchito</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🥉 Bronze
Ingestion grezza. Utenti: data engineer, data operations, compliance e audit.
</div>
<div class="card" markdown="1">
#### 🥈 Silver
Pulizia e validazione. Utenti: data engineer, analisti, data scientist.
</div>
<div class="card" markdown="1">
#### 🥇 Gold
Modellazione dimensionale e aggregazioni. Utenti: BI, ML, dirigenti, operations.
</div>
</div>

<div class="callout tip" markdown="1">
È una best practice consigliata, non un obbligo. Usalo quando serve, salta la cerimonia quando non serve.
</div>

<div class="joke" markdown="1">
Pensa al viaggio di un'anima: grezza alla porta, ripulita a metà, celestiale in cima. Nessuno serve le anime grezze.
</div>

Note: La riga "chi è l'utente" della tabella della documentazione è la parte più utile: elenca gli utenti previsti per ogni livello. Tradurlo in permessi è un nostro suggerimento, non una regola della doc.

<!-- slide light | eyebrow: 03 - Bronze | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Bronze: tieni tutto, non giudicare

- Conserva lo stato grezzo della sorgente, in append, e cresce nel tempo.
- Unica fonte di verità: da qui puoi rielaborare e fare audit.
- Serve ai carichi che costruiscono silver, **non** agli analisti.
- Validazione minima. La documentazione consiglia di salvare la maggior parte dei campi come `string`, `VARIANT` o binario, così una sorpresa nello schema non fa perdere dati.
- Aggiungi colonne di provenienza, per esempio `_metadata.file_name`.

```sql
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:bronze_schema || '.orders') AS
SELECT *, _metadata.file_name AS _source_file,
       current_timestamp() AS _ingested_at
FROM STREAM read_files(:orders_path, format => 'json', schema => '... STRING');
```

Note: Nel lab ogni colonna bronze è una STRING. È voluto: le righe sbagliate sopravvivono a bronze e le intercettiamo in silver, dove possiamo contarle e tenerle in quarantena. NON VERIFICATO: la doc mostra `:param` in posizione tabella e WHERE, e `schema =>` in read_files, ma non `:param` come percorso di read_files dentro STREAM; decide il primo run reale.

<!-- slide light | eyebrow: 04 - Silver | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/expectations -->
## Silver: validato, tipizzato, aggiornato

- Si costruisce **da bronze**. La documentazione sconsiglia di scrivere in silver direttamente dall'ingestion: cambi di schema e record corrotti la romperebbero.
- Legge da bronze in streaming quando le sorgenti sono solo in append.
- Tiene almeno una versione validata e non aggregata di ogni record.
- Lavoro tipico: schema enforcement, null, deduplicazione, dati in ritardo o fuori ordine, controlli di qualità, cast dei tipi, join.

```sql
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.order_event_checked') (
  CONSTRAINT quantity_positive
    EXPECT (op = 'DELETE' OR quantity > 0) ON VIOLATION DROP ROW
) AS SELECT ... try_cast(quantity AS INT) AS quantity ...
FROM STREAM(IDENTIFIER(:bronze_schema || '.orders'));
```

Note: Le azioni delle expectation sono tre: warn (tiene le righe, è il default), drop, fail. Le metriche di warn e drop si vedono nella UI della pipeline. Noi scartiamo E teniamo le righe sbagliate in una tabella di quarantena, così le prove non si perdono.

<!-- slide light | eyebrow: 05 - Gold | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Gold: fatta per chi la legge

- Modella un dominio di business con un **modello dimensionale**: relazioni e misure.
- Aggregata e filtrata per report, dashboard, ML.
- Nell'esempio della documentazione gold ha meno dataset di silver e bronze. Alcuni clienti hanno più livelli gold (HR, finanza, IT).
- La storia lunga si legge di solito da silver, non si copia in gold.
- Pre-aggrega ciò che chiedono tutti, per esempio con una materialized view.

<div class="callout tip" markdown="1">
Test: un analista riesce a trovare una tabella, leggerne il nome e rispondere a una domanda di business senza chiedere a te?
</div>

Note: L'esempio della documentazione è la materialized view weekly_bookings. Nel lab: gold_shared.customer, gold_sales.order_fact, gold_sales.daily_revenue, gold_sales.revenue_by_city.

<!-- slide light | eyebrow: 06 - Progettazione | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/unity-catalog, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Struttura e nomi

L'esempio della documentazione: un catalog `ops`, uno **schema per livello**.

| Livello | Esempio docs | Lab (scelta nostra) |
|---|---|---|
| Bronze | `ops.bronze` | `bronze.orders` (dev: `dev_bronze`) |
| Silver | `ops.silver` | `silver.order` |
| Gold | `ops.gold` | `gold_sales.order_fact`, `gold_shared.customer` |

- Una pipeline ha un catalog e uno schema di default. Gli altri schemi si raggiungono con nomi completi; nel lab i nomi degli schemi arrivano dai parametri della pipeline (`IDENTIFIER(:silver_schema || '.order')`).
- Livello nel nome o livello nello schema: scegli una regola per il team e scrivila. La nostra: schemi per livello più un dominio per il gold (`gold_sales`).
- Nostro suggerimento, non una regola della doc: i permessi seguano gli utenti previsti di ogni livello secondo la doc.

Note: Stessa forma dell'esempio della documentazione (uno schema per livello), più regole nostre da docs/NAMING_STANDARD.md: prefisso `dev_` in dev e nessuno in prod, nomi di business nel silver, un dominio nello schema gold. Sono scelte nostre, non regole di Databricks. Una pipeline scrive in cinque schemi (la Free Edition ammette una pipeline attiva per tipo, sempre che la CLI funzioni lì: non verificato). NON VERIFICATO: `IDENTIFIER(...)` come nome in `CREATE OR REFRESH STREAMING TABLE` e in `STREAM(...)`; la documentazione lo mostra in USE, CREATE TABLE e SELECT. Lo decide una prima prova vera. `order` è una parola SQL, quindi si scrive con i backtick.

<!-- slide light | eyebrow: 07 - Costi | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Ogni quanto muovere i dati?

| Ingestion | Costo | Latenza |
|---|---|---|
| Incrementale continua | Più alto | Più bassa |
| Incrementale a trigger (schedule, arrivo file) | Più basso | Più alta |

- Le streaming table funzionano in entrambi gli stili. Cambia il momento in cui gira la pipeline.
- Chiedi al business quanto deve essere "fresco" il dato prima di tenere una pipeline accesa 24 ore su 24.

Note: La documentazione elenca anche un terzo stile, batch con logica incrementale manuale, con la latenza più alta e molto lavoro a monte. Non è il nostro default.

<!-- slide light | eyebrow: 08 - Modifiche | src: https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture -->
## Le sorgenti non fanno solo append

Un change feed (CDC) dice cosa è successo: `INSERT`, `UPDATE`, `DELETE`, più un **numero di sequenza** per mettere gli eventi in ordine.

```json
{"order_id": 9, "status": "cancelled", "op": "UPDATE", "seq": 3}
{"order_id": 9, "status": "shipped",   "op": "UPDATE", "seq": 2}
```

- Il secondo evento arriva dopo ma è più vecchio. La sequenza decide chi vince.
- Un `MERGE INTO` scritto a mano per questo è, secondo la documentazione, complesso e soggetto a errori.
- Niente change feed? Usa gli snapshot e `AUTO CDC FROM SNAPSHOT` (non in questo lab).

Note: La sequenza deve essere ordinabile, mai NULL, e una chiave ha un solo evento per valore di sequenza. È la causa della regola "vince l'ultimo" che nei MERGE fatti a mano si sbaglia spesso.

<!-- slide light | eyebrow: 09 - AUTO CDC | src: https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture -->
## AUTO CDC: SCD Type 1 e Type 2

```sql
CREATE OR REFRESH STREAMING TABLE IDENTIFIER(:silver_schema || '.`order`');

CREATE FLOW order_cdc AS AUTO CDC INTO IDENTIFIER(:silver_schema || '.`order`')
FROM STREAM(IDENTIFIER(:silver_schema || '.order_event_checked'))
KEYS (order_id)
APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY seq
COLUMNS * EXCEPT (op, seq)
STORED AS SCD TYPE 1;     -- solo lo stato attuale
```

- `SCD TYPE 2` conserva la storia: le righe hanno `__START_AT` e `__END_AT`, quella attuale ha `__END_AT` NULL.
- Nome: AUTO CDC sostituisce `APPLY CHANGES`, stessa sintassi.
- Richiede una pipeline serverless oppure l'edizione Pro o Advanced.

Note: Gli ordini usano Type 1 (ci serve lo stato attuale). I clienti usano Type 2 (vogliamo sapere dove abitavano). Type 1 permette anche alle materialized view a valle di aggiornarsi in modo incrementale, secondo la pagina sui concetti CDC.

<!-- slide light | eyebrow: 10 - Qualità | src: https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/ldp/expectation-patterns -->
## Controlla la qualità prima del passo CDC

- AUTO CDC valuta le expectation sulla **riga risultante nella tabella target**, non sull'evento in ingresso.
- Per questo il lab valida prima lo stream (`silver.order_event_checked`) e poi applica le modifiche.
- Le righe sbagliate non si buttano: una tabella di quarantena le conserva insieme al file di origine.
- Nostra nota, non una frase della doc: un controllo che vale NULL si perde facilmente. La nostra regola di quarantena avvolge il test in `coalesce(..., false)`.

<div class="callout warn" markdown="1">
Una regola che scarta righe in silenzio e non lascia traccia è il modo più veloce per perdere la fiducia del business.
</div>

Note: Il pattern di quarantena della documentazione usa le expectation su una tabella private. Il nostro è il filtro inverso, più semplice. Vanno bene entrambi: conta che le righe rifiutate restino ispezionabili.

<!-- slide light | eyebrow: 11 - Modellazione | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view -->
## Una piccola stella in gold

```sql
CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_shared_schema || '.customer') AS
SELECT customer_id, name, city
FROM IDENTIFIER(:silver_schema || '.customer_history') WHERE __END_AT IS NULL;   -- righe attuali

CREATE OR REFRESH MATERIALIZED VIEW IDENTIFIER(:gold_sales_schema || '.daily_revenue') AS
SELECT order_date, count(*) AS orders, sum(amount) AS revenue
FROM IDENTIFIER(:gold_sales_schema || '.order_fact') WHERE status <> 'cancelled'
GROUP BY order_date;
```

- Una **dimensione** (cliente), un **fatto** (ordini), due aggregati per la dashboard.
- Le regole di business ("annullato non conta") stanno in gold, una volta sola, con un nome.

Note: Una dimensione da una tabella SCD Type 2: si prendono le righe attuali con `__END_AT IS NULL`. I join point-in-time sono possibili, ma `__START_AT` e `__END_AT` contengono i valori di sequenza, quindi serve una sequenza in tempo di business per fare il join. Non lo trattiamo qui.

<!-- slide dark | eyebrow: 12 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: giorno 1 e giorno 2

Un solo bundle: un volume con i file grezzi, una pipeline (bronze, silver, gold), un job che deposita un batch e aggiorna la pipeline.

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run medallion_run -t dev --profile <your-profile>

$ databricks bundle run medallion_run --params batch=2 -t dev --profile <your-profile>
</div>
{: .fragment }

- Giorno 1: 40 eventi d'ordine, 3 sbagliati, 37 arrivano in silver.
- Giorno 2: aggiornamenti, un annullamento, un evento vecchio, una cancellazione, nuovi ordini.
- Domanda alla sala: quale riga cambia in gold, e perché?

Note: I numeri vengono dalla simulazione delle regole del generatore: il lab non è ancora stato eseguito su un workspace (vedi sources.yml). Se fai la demo dal vivo, lancia il giorno 1 prima della sessione.

<!-- slide light | eyebrow: 13 - Live | src: https://docs.databricks.com/aws/en/ldp/cdc -->
## Cosa guardare dopo il giorno 2

| Controllo | Atteso |
|---|---|
| `bronze.orders` | 62 righe: ogni evento è conservato |
| `silver.order` | 45 righe: 37 + 9 nuove valide - 1 cancellata |
| ordine 9 | `cancelled` (il "shipped" più vecchio perde) |
| `silver.order_rejected` | 5 righe (ordine 7 due volte, 13, 21, 45) |
| cliente C002 | due righe nella storia silver, una attuale in gold |

Bronze cresce, silver ha la dimensione della verità, gold resta piccola.

Note: Far prevedere a ciascuno ogni numero prima di mostrare la query. Il numero della quarantena sorprende: l'ordine 7 è sbagliato il giorno 1 e anche nel suo aggiornamento del giorno 2.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
## Dove Sara si è scottata

- **Ingestion direttamente in silver.** Un cambio di schema la rompe (la documentazione lo sconsiglia).
- **Analisti che leggono bronze.** Bronze è per engineer e audit, non per i report.
- **Pulire già in bronze.** La doc chiede validazione minima lì; la prova persa per rielaborare è una nostra lettura.
- **Nessuna colonna di sequenza** o sequenze NULL: AUTO CDC non riesce a ordinare le modifiche.
- **Controlli di qualità dopo AUTO CDC:** vedono la riga target, non l'evento.
- **Copie gold di tutta la storia** quando silver può servirla.
- **Livelli senza responsabili né permessi:** tre cartelle non sono un'architettura.

Note: I primi quattro punti e quello sulla storia vengono dalla pagina medallion (bronze ha validazione minima). I punti su sequenza ed expectation vengono dalla pagina AUTO CDC. L'ultimo è una nostra opinione: dichiararlo come tale.

<!-- slide light | eyebrow: 15 - Riepilogo | src: https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Riepilogo

- Bronze: grezzo, in append, con provenienza, senza giudizi.
- Silver: da bronze, tipizzato, controllato, deduplicato, aggiornato. Conserva le righe rifiutate.
- Gold: modelli dimensionali e aggregati per chi legge.
- AUTO CDC: `KEYS`, `SEQUENCE BY`, `APPLY AS DELETE`, SCD Type 1 o 2.
- Scegli una volta sola struttura e regola dei nomi, e dai a ogni livello un responsabile.

Prossimo: il modulo 07 mette questa pipeline in un job con più task.

Note: La pagina di teoria ha l'elenco delle best practice, le trappole con i link e un quiz di 5 domande.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
## Mini quiz

1. Chi è il lettore principale di bronze?
2. Dove controlli la qualità quando usi AUTO CDC, e perché?
3. SCD Type 1 o Type 2 se il business chiede "dove abitava questo cliente a marzo"?
4. L'architettura medallion è obbligatoria?

<div class="callout tip" markdown="1">
Le risposte sono nella slide dopo. Prima prova tu.
</div>

Note: Dare due minuti. Far rispondere a coppie.

<!-- slide light | eyebrow: 17 - Quiz | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
## Risposte al quiz

1. Data engineer, data operations, compliance e audit. Bronze alimenta silver, non è per gli analisti.
2. Prima del passo AUTO CDC, sullo stream in ingresso: AUTO CDC controlla le expectation sulla riga risultante nel target, non sul record di modifica in ingresso.
3. Type 2: conserva la storia con `__START_AT` e `__END_AT`.
4. No. La documentazione la chiama una best practice consigliata, non un obbligo.

Note: Il punto 3 nella realtà richiede una sequenza in tempo di business, non un contatore qualsiasi.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/ldp/cdc -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Maestro del Medallion
- Sai progettare bronze, silver e gold e dire chi legge ciascuno.
- Sai applicare un change feed con AUTO CDC (SCD Type 1 e 2) e mettere in quarantena le righe sbagliate.
- Sai modellare una piccola gold a stella e riconoscere gli anti-pattern più comuni.
- Prossimi passi: il lab, la pagina di teoria, poi il modulo 07 (job).
</div>
