<!-- slide title | eyebrow: 01 - Platform -->
# Platform & Lakehouse: <span class="accent">dove gira il tuo codice</span>

Control plane, compute plane, serverless, il workspace e le tue prime query SQL su dati di esempio. Impara la mappa prima di perderti.

Note: Circa 45 minuti. Qui si usano solo i dati di esempio di Databricks, niente dati reali. I nomi dei prodotti cambiano spesso, quindi ogni affermazione ha il link alla fonte sulla sua slide. La documentazione letta è quella AWS di docs.databricks.com; esistono pagine Azure e GCP che possono differire nei dettagli.

<!-- slide dark | eyebrow: Prologo - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_I -->
<p class="canto-verse">Ma poi ch’i’ fui al piè d’un colle giunto,<br>là dove terminava quella valle<br>che m’avea di paura il cor compunto,</p>

<small>Dante, Inferno I, vv. 13-15</small>

**Rifacimento:** Databricks regge il piano di controllo;<br>l’app web ci vive; il calcolo ha due case:<br>studia la mappa, prima del tracollo.

<small>*In breve: Il piano di controllo lo gestisce Databricks; il calcolo ha due case (serverless da loro, classic da te). Studia la mappa prima di perderti.*</small>

Prima materia: la piattaforma e dove gira il tuo codice.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/getting-started/overview -->
## La missione di Sara

<p class="mission">Sara è appena entrata nel team dati di DataDevilAngel. Il lunedì lancia la prima query e ha il risultato in pochi secondi. Il manager chiede: "Bene. Dove è girata e dove stanno i dati?" Sara risponde "...nel cloud?"</p>

- Su quali macchine è girata: le sue, quelle dell'azienda o quelle di Databricks?
- Dove sono salvati notebook e dati?
- Perché un collega usa un altro tipo di compute?

<div class="joke" markdown="1">
"Nel cloud" va benissimo per il meteo. Diamole una risposta migliore.
</div>

Note: Sara e DataDevilAngel sono inventati. Chiedi chi ha già lanciato una query senza sapere dove girasse. Le prossime slide rispondono alle tre domande in ordine: plane, storage, compute.

<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/lakehouse/ -->
## Che cos'è un lakehouse?

- Un data lakehouse "combina i vantaggi di data lake e data warehouse" (così dice la documentazione).
- Databricks è costruito su Apache Spark: il compute è separato dallo storage.
- Due tecnologie chiave sopra: **Delta Lake** (transazioni ACID, schema enforcement) e **Unity Catalog** (governance per dati e AI).
- Una sola piattaforma per carichi BI, data engineering e ML, sugli stessi dati governati.

<div class="callout tip" markdown="1">
Modello mentale: file nello storage cloud, più un formato di tabella, più un catalogo che sa chi può vedere cosa.
</div>

<div class="joke" markdown="1">
Un lakehouse non è una casa sul lago. Sara ha controllato. Due volte.
</div>

Note: Senza esagerare. La documentazione descrive il pattern; i prossimi moduli approfondiscono Delta (03) e Unity Catalog (02). La stratificazione "medallion" tipica di un lakehouse è il modulo 06.

<!-- slide light | eyebrow: 03 - Account e workspace | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/getting-started/concepts -->
## Account, workspace, metastore

- L'**account** è il livello più alto. Lì gestisci identità, workspace, metastore di Unity Catalog e utilizzo (fatturazione, policy).
- Il **workspace** è dove lavori: ingestion, esplorazione, job schedulati, training ML.
- Il **metastore** è il sistema centrale di governance per tabelle e modelli. Un metastore può essere collegato a più workspace della stessa region, che vedono così gli stessi dati.
- I dati si indirizzano come `catalog.schema.object`.

<div class="callout tip" markdown="1">
Due workspace, un metastore: lo stesso nome `catalog.schema.table` punta agli stessi dati in entrambi.
</div>

Note: Il tip è una nostra illustrazione di ciò che dice la documentazione: i workspace collegati a un metastore vedono gli stessi dati. Il namespace a tre livelli è la cosa che usi ogni giorno. Il modulo 02 lo approfondisce.

<!-- slide light | eyebrow: 04 - Architettura | src: https://docs.databricks.com/aws/en/getting-started/overview -->
## Control plane e compute plane

- **Control plane**: i servizi backend gestiti da Databricks nell'account Databricks. L'applicazione web sta qui.
- **Compute plane**: dove i dati vengono elaborati. Di due tipi:
  - **Serverless compute plane**: gira nell'account Databricks.
  - **Classic compute plane**: gira nel tuo account cloud (AWS in queste pagine).

<svg viewBox="0 0 900 250" width="100%" style="max-height:290px" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Control plane in alto, due compute plane sotto"><rect x="10" y="10" width="880" height="60" rx="12" fill="#0B1F3A" stroke="#F5B200" stroke-width="3"/><text x="450" y="48" text-anchor="middle" font-size="22" font-weight="800" fill="#F5B200">Control plane: account Databricks (web app, servizi backend)</text><rect x="10" y="120" width="420" height="120" rx="12" fill="#1A7EE0"/><text x="220" y="165" text-anchor="middle" font-size="21" font-weight="800" fill="#fff">Serverless compute plane</text><text x="220" y="200" text-anchor="middle" font-size="16" fill="#fff">gira nell'account Databricks</text><rect x="470" y="120" width="420" height="120" rx="12" fill="#fff" stroke="#1A7EE0" stroke-width="3"/><text x="680" y="165" text-anchor="middle" font-size="21" font-weight="800" fill="#0B1F3A">Classic compute plane</text><text x="680" y="200" text-anchor="middle" font-size="16" fill="#0B1F3A">gira nel tuo account cloud</text><path d="M220 70 V120 M680 70 V120" stroke="#F5B200" stroke-width="4"/></svg>

Note: Disegna i due riquadri alla lavagna. Vale la pena aprire il diagramma della documentazione dal vivo. L'overview rimanda a pagine di networking separate per il serverless e il classic compute plane: citale, ma non insegnarle qui.

<!-- slide light | eyebrow: 05 - Storage | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/getting-started/concepts -->
## Dove vive ogni cosa?

| Cosa | Dove |
|---|---|
| Notebook, query, dashboard, repo, piccoli file | **Workspace file system** (asset creati dalla UI) |
| Risultati dei job, revisioni dei notebook, log dei cluster | **Workspace system data** (interno) |
| Le tue tabelle e i tuoi volume | **Unity Catalog**, separato da entrambi |

- I volume organizzano e governano l'accesso ai dati non tabellari.
- DBFS root e mount sono un pattern deprecato.

<div class="callout warn" markdown="1">
Tieni le tabelle in Unity Catalog, non nei workspace file.
</div>

Note: L'avviso è un consiglio che discende dalla separazione descritta: la documentazione dice che lo storage del workspace è separato dalle tabelle e dai volume UC e raccomanda UC per gestire l'accesso ai dati. Nei workspace classic il bucket di storage del workspace sta nel tuo account cloud; non va cancellato né modificato.

<!-- slide light | eyebrow: 06 - Menu del compute | src: https://docs.databricks.com/aws/en/compute/, https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types, https://docs.databricks.com/aws/en/getting-started/concepts -->
## Tre famiglie di compute

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Serverless
On demand, gestito da Databricks. Per notebook, job e pipeline Lakeflow.
</div>
<div class="card" markdown="1">
#### Classic
Cluster che crei e configuri tu. Access mode standard o dedicated.
</div>
<div class="card" markdown="1">
#### SQL warehouse
Ottimizzato per SQL e BI. Serverless, pro o classic.
</div>
</div>

- La fatturazione è in DBU, "unità di capacità di elaborazione per ora" (gli importi sono sulla pagina dei prezzi).

<div class="joke" markdown="1">
Scegliere il compute è come scegliere le ali: più grandi non è sempre meglio. (Gigi non è d'accordo.)
</div>

Note: Non citare prezzi; la documentazione rimanda alla pagina pricing. Un cluster è "all-purpose" (interattivo, condivisibile, lo puoi riavviare) oppure "job" (creato dallo scheduler, termina con il job).

<!-- slide light | eyebrow: 07 - Serverless | src: https://docs.databricks.com/aws/en/compute/serverless/, https://docs.databricks.com/aws/en/compute/serverless/limitations -->
## Serverless: cosa ottieni, cosa perdi

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ✅ Ottieni
Nessun provisioning nel tuo account cloud. Disponibile di default nella maggior parte dei workspace (quelli con Unity Catalog vi hanno accesso). "Versionless": sempre l'ultimo runtime.
</div>
<div class="card" markdown="1">
#### ⚠️ Perdi
R, e Scala o R nei notebook. API RDD (solo Spark Connect). Spark UI e log di Spark (usa il query profile).
</div>
<div class="card" markdown="1">
#### 🔧 Default da sapere
Modalità ANSI attiva. Fuso orario UTC. Streaming: `Trigger.AvailableNow()` sì, `ProcessingTime` no.
</div>
</div>

Note: Leggi la pagina dei limiti prima di spostare vecchi notebook su serverless. Con la modalità ANSI un cast sbagliato dà errore invece di restituire NULL: ottimo per la qualità dei dati, sorprendente per il codice vecchio.

<!-- slide light | eyebrow: 08 - Classic e SQL warehouse | src: https://docs.databricks.com/aws/en/compute/use-compute, https://docs.databricks.com/aws/en/compute/configure, https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types -->
## Quando servono classic o un warehouse

- **Access mode classic**: *Standard* (condiviso tra utenti, isolati da Lakeguard) e *Dedicated* (un utente o un gruppo). Databricks raccomanda standard, salvo funzioni non supportate.
- **Tipi di SQL warehouse**: il serverless parte "tipicamente in 2-6 secondi"; pro e classic impiegano "tipicamente circa 4 minuti".
- Usa **pro** quando i warehouse serverless non sono disponibili nella tua region, o ti serve una rete personalizzata per raggiungere database privati.

<div class="callout tip" markdown="1">
Scelta di default per un nuovo progetto: serverless. Passa a classic solo per un motivo che sai nominare.
</div>

Note: Il tip sul default è una nostra indicazione didattica, appoggiata alla frase della documentazione "Databricks recommends using serverless compute for all job tasks" (pagina dei job serverless). Motivi per lasciare serverless: una funzione non supportata (pagina dei limiti), rete personalizzata, R e Scala.

<!-- slide light | eyebrow: 09 - Lavoro quotidiano | src: https://docs.databricks.com/aws/en/notebooks/, https://docs.databricks.com/aws/en/repos/, https://docs.databricks.com/aws/en/notebooks/notebook-export-import -->
## Notebook, file, Git folder

- **Notebook**: coauthoring in tempo reale, più linguaggi, versionamento automatico, visualizzazioni integrate.
- **Git folder** (prima Repos): un client Git visuale dentro il workspace per notebook e file.
- Un file `.py` o `.sql` con il commento `Databricks notebook source` in prima riga è un notebook; le righe `COMMAND ----------` separano le celle.

```python
# Databricks notebook source
print("cella uno")

# COMMAND ----------
print("cella due")
```

<div class="joke" markdown="1">
Notebook: dove "finale_v2_DAVVERO_FINALE" va in pensione e lascia il posto a Git.
</div>

Note: Questo formato sorgente è il motivo per cui i notebook si confrontano bene in Git, e perché il notebook del lab è un semplice file .py leggibile nel repo.

<!-- slide light | eyebrow: 10 - Lavoro quotidiano | src: https://docs.databricks.com/aws/en/jobs/run-serverless-jobs, https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples, https://docs.databricks.com/aws/en/dev-tools/ci-cd/ -->
## Il ciclo di un data engineer

<div class="flow" markdown="1">
<span class="step">Esplora</span><span class="arrow">→</span><span class="step">Versiona</span><span class="arrow">→</span><span class="step">Impacchetta</span><span class="arrow">→</span><span class="step gold">Esegui su serverless</span>
</div>

- **Esplora** in un notebook o nel SQL editor. **Versiona** in un Git folder o nel tuo repo. **Impacchetta** come job in un bundle.
- Il compute serverless per i job supporta task di tipo notebook, script Python, dbt, Python wheel e JAR.
- I bundle (DABs) possono definire job su compute serverless; per un task notebook basta omettere il cluster.
- La documentazione chiama i bundle "l'approccio raccomandato per la CI/CD su Databricks".

Note: È il ciclo che segue tutta l'Academy. I moduli 07 e 09 trattano job e bundle; qui piantiamo solo l'idea. Le DABs si chiamavano Databricks Asset Bundles fino al cambio di nome di marzo 2026.

<!-- slide dark | eyebrow: 11 - Live | src: https://docs.databricks.com/aws/en/discover/databricks-datasets, https://docs.databricks.com/aws/en/getting-started/quick-start -->
## Live: esplora una tabella di esempio

Il catalogo `samples` è visibile in Catalog Explorer e si usa per nome:

```sql
SELECT * FROM samples.nyctaxi.trips LIMIT 10;

DESCRIBE TABLE samples.nyctaxi.trips;

SELECT pickup_zip,
       count(*)                   AS trips,
       round(avg(fare_amount), 2) AS avg_fare
FROM samples.nyctaxi.trips
GROUP BY pickup_zip
ORDER BY trips DESC
LIMIT 10;
```

Note: Esegui ogni istruzione in un notebook o nel SQL editor, collegato a compute serverless o a un warehouse serverless. La documentazione mostra la prima query; i nomi di colonna fare_amount e pickup_zip compaiono nei passi del grafico del tutorial ufficiale quick start. Se DESCRIBE mostra colonne diverse nel tuo workspace, fidati di DESCRIBE. Non abbiamo eseguito queste istruzioni mentre scrivevamo il modulo (vedi sources.yml).

<!-- slide light | eyebrow: 12 - Lab | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Lab: la stessa esplorazione come bundle

Farai il deploy di un piccolo job che esplora la tabella di esempio e salva una tabella riassuntiva nel tuo schema.

```
lab/
  databricks.yml            # variabili: catalog, schema; target: dev, prod
  resources/explore_job.yml # un job con un task notebook, senza cluster
  src/explore_trips.py      # notebook in formato sorgente
```

- Stessi comandi del modulo 09: `validate`, `deploy`, `run`, `destroy`, sempre con `--profile <your-profile>`.
- I parametri del notebook arrivano come widget (`base_parameters` nel job).

<div class="joke" markdown="1">
Regola dell'angelo: assaggia i dati di esempio prima di aprire i cancelli.
</div>

Note: Apri lab/README.md per i passi numerati. Chi non ha accesso alla CLI può fare a mano nel workspace i passi da 1 a 6 e saltare il bundle.

<!-- slide light | eyebrow: 13 - Trappole | src: https://docs.databricks.com/aws/en/compute/serverless/limitations, https://docs.databricks.com/aws/en/getting-started/concepts, https://docs.databricks.com/aws/en/compute/serverless/ -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🍕 Codice vecchio, compute nuovo
RDD, Scala, R, `Trigger.ProcessingTime`, percorsi relativi e accesso a DBFS possono fallire su serverless.
</div>
<div class="card" markdown="1">
#### 📦 Dati su DBFS
DBFS root e mount sono deprecati. Usa tabelle e volume di Unity Catalog.
</div>
<div class="card" markdown="1">
#### 💸 Bolletta a sorpresa
L'uso serverless compare in `system.billing.usage`, con un ritardo fino a 24 ore. Misura prima un carico reale.
</div>
</div>

<div class="callout warn" markdown="1">
Niente Spark UI su serverless: impara presto il query profile.
</div>

<div class="joke" markdown="1">
La regola di Sara adesso: prova su un piccolo campione prima di rilasciarlo a tutto il regno.
</div>

Note: Il consiglio sui costi viene dalla FAQ serverless: esegui e misura un carico rappresentativo, poi analizza la tabella di sistema della fatturazione. Le system table sono il modulo 12, il controllo dei costi il 13.

<!-- slide light | eyebrow: 14 - Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Si può fare con la Free Edition?

- La Free Edition è "un ambiente solo serverless con quote". Le configurazioni di compute personalizzate non sono supportate.
- Un solo SQL warehouse, 2X-Small. Al massimo 5 task di job concorrenti per account.
- R e Scala non sono supportati.
- Quota superata: il compute non è disponibile per il resto della giornata; i dati non vengono cancellati.
- La documentazione dice che puoi usare SQL editor o notebook per interrogare dataset.
- **Non scritto nella documentazione:** se CLI e bundle funzionano, e se il catalogo `samples` è presente. Provalo.

Note: Per questo marchiamo il modulo come partial. Se la tabella di esempio manca nel tuo workspace Free Edition, crea tu una piccola tabella con INSERT o CREATE TABLE AS SELECT e ripeti la stessa esplorazione.

<!-- slide light | eyebrow: 15 - Riepilogo | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/compute/ -->
## Riepilogo

- L'account contiene workspace e metastore; lavori in un workspace; i dati sono `catalog.schema.object`.
- **Control plane** = servizi gestiti da Databricks. **Compute plane** = serverless (nell'account Databricks) o classic (nel tuo).
- Tre famiglie di compute: serverless, classic, SQL warehouse. Parti da serverless e conosci i limiti.
- Notebook per esplorare, Git per versionare, job e bundle per eseguire.

Note: Chiedi a ogni partecipante di dire a voce, con parole sue, la frase su control plane e compute plane.

<!-- slide dark | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/compute/serverless/limitations -->
## Mini quiz

1. Dove gira il compute serverless: nell'account Databricks o nel tuo account cloud?
2. Nomina due limiti del compute serverless.
3. Quale access mode raccomanda Databricks per il compute classic?
4. Dove deve stare una tabella: nei workspace file o in Unity Catalog?

Note: Risposte: 1 nell'account Databricks (serverless compute plane). 2 per esempio Spark UI assente, niente API RDD, niente R, niente Scala nei notebook. 3 standard, salvo funzioni non supportate. 4 Unity Catalog. Il quiz completo da cinque domande è nella pagina di teoria.
<!-- slide dark | eyebrow: 18 - Badge | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/compute/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Navigatore della Platform
- Sai spiegare con parole tue control plane e compute plane.
- Sai scegliere tra serverless, compute classic e SQL warehouse, e ne conosci i limiti.
- Sai esplorare un dataset di esempio con SQL e rifare lo stesso come job in un bundle.
- Prossimi passi: il lab, la teoria, poi il modulo 02 (Unity Catalog).
</div>

Note: Il manager di Sara ora riceve una risposta vera. Rimanda ai passi del lab e alla pagina di teoria.
