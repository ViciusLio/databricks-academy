<!-- slide title | eyebrow: 12 - Operate -->
# Audit e observability: <span class="accent">chi ha spezzato l'aureola della tabella dei margini?</span>

System tables per audit, costi e lineage. Expectations per le righe sbagliate. Alert prima dell'alert delle 3 di notte.

Note: Circa 55 minuti. Personaggi: Sara, data engineer junior a DataDevilAngel (fittizia), e Gigi, lo script legacy. Tutto è sintetico. I fatti sono stati letti nella doc live il 2026-12-22. Diverse system tables hanno etichette Preview o Beta: dillo quando le insegni.

<!-- slide dark | eyebrow: Il Ritorno - Canto 4 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_V -->
<p class="canto-verse">Stavvi Minòs orribilmente, e ringhia:<br>essamina le colpe ne l’intrata;<br>giudica e manda secondo ch’avvinghia.</p>

<small>Dante, Inferno V, vv. 4-6</small>

**Rifacimento:** Qui non si ringhia più: ciascuna entrata<br>dice chi cambia, e quanto costa il job;<br>la colonna ha l’origine segnata.

<small>*In breve: Minosse non ha più bisogno di ringhiare: le system tables dicono chi ha cambiato cosa, quanto è costato un job e da dove viene una colonna.*</small>

Rubedo, l’arrossamento: audit e observability.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/admin/system-tables/ -->
## La missione di Sara

<p class="mission">Lunedì, 9:05. La tabella dei margini mostra numeri che nessuno riconosce e l'amministrazione chiede perché la bolletta cloud è salita. Sara deve rispondere a tre domande prima che il coro finisca l'inno del mattino: chi l'ha cambiato, quanto è costato, da dove arriva?</p>

<div class="joke" markdown="1">
Gigi, interpellato, non ha commentato. Come sempre.
</div>

Note: Tre domande, tre strumenti. Tienile alla lavagna: chi (audit), quanto (billing), da dove (lineage).

<!-- slide light | eyebrow: 02 - La mappa | src: https://docs.databricks.com/aws/en/admin/system-tables/ -->
## Quattro domande, quattro posti dove guardare

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕵️ Chi è stato?
`system.access.audit`
</div>
<div class="card" markdown="1">
#### 💶 Quanto è costato?
`system.billing.usage` + `list_prices`
</div>
<div class="card" markdown="1">
#### 🧬 Da dove arriva?
`system.access.table_lineage` e `column_lineage`
</div>
<div class="card" markdown="1">
#### ⏱️ È girato?
`system.lakeflow.*`
</div>
</div>

Le system tables sono "gratuite": paghi il compute che le interroga.

Note: La pagina overview elenca tutti gli schema con le etichette di stato. Audit log è Public Preview, le tabelle dei costi sono Beta. Si interrogano da un workspace con Unity Catalog.

<!-- slide light | eyebrow: 03 - Accesso | src: https://docs.databricks.com/aws/en/admin/system-tables/, https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands -->
## Accenderle, e chi può leggerle

<div class="flow" markdown="1">
<span class="step">Workspace Unity Catalog</span><span class="arrow">→</span><span class="step gold">abilita lo schema</span><span class="arrow">→</span><span class="step">grant</span><span class="arrow">→</span><span class="step">query</span>
</div>

<div class="terminal" markdown="1">
$ databricks system-schemas list &lt;metastore-id&gt; --profile &lt;your-profile&gt;

$ databricks system-schemas enable &lt;metastore-id&gt; &lt;schema-name&gt; --profile &lt;your-profile&gt;
</div>

- Gli account admin leggono di default. Gli altri servono `USE CATALOG` su `system`, `USE SCHEMA` e `SELECT`.
- La pagina della CLI dice che chi esegue deve essere account admin o metastore admin.

Note: L'esempio nella reference della CLI usa il nome completo dello schema, come qui. Quali schema siano attivi di default non è scritto nella overview che abbiamo letto: esegui prima list. Non promettere tutto questo su Free Edition: le pagine Free Edition non nominano le system tables (UNVERIFIED).

<!-- slide light | eyebrow: 04 - Chi | src: https://docs.databricks.com/aws/en/admin/system-tables/audit-logs -->
## "Chi ha cambiato questa tabella?"

```sql
SELECT event_time, user_identity, service_name, action_name
FROM system.access.audit
WHERE event_date >= current_date() - INTERVAL 7 DAYS
  AND to_json(request_params) LIKE '%orders_checked%'
ORDER BY event_time DESC;
```

<div class="callout tip" markdown="1">
Filtra su `event_date`, non su `event_time`: la doc dice che è più veloce. Gli eventi a livello account hanno `workspace_id = 0`.
</div>

Note: Colonne: event_time, event_date, user_identity, service_name, action_name, request_params, response. Leggi qualche riga per scoprire gli action_name del tuo workspace: non li insegniamo a memoria. La tabella è Public Preview e alcune chiavi di definizione SQL in request_params sono nascoste se non sei account admin o in databricks_pii_access.

<!-- slide light | eyebrow: 05 - Costi | src: https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/system-tables/pricing -->
## "Quanto è costato questo job?"

<div class="flow" markdown="1">
<span class="step">billing.usage</span><span class="arrow">+</span><span class="step">list_prices</span><span class="arrow">=</span><span class="step gold">DBU × prezzo</span>
</div>

```sql
SELECT u.usage_metadata.job_id, SUM(u.usage_quantity) AS dbus
FROM system.billing.usage u
WHERE u.billing_origin_product = 'JOBS'
GROUP BY ALL;
```

- Per i soldi, fai join con `list_prices` su `sku_name` e sulla finestra di validità.
- Le correzioni arrivano come righe `RETRACTION` (negative) e `RESTATEMENT`: una SUM semplice le compensa.

Note: Di solito l'uso compare entro 12 ore. usage_metadata.job_id è valorizzato per job compute e serverless jobs. Gli esempi della doc usano campi di prezzo diversi (pricing.default e pricing.effective_list.default): leggi la pagina pricing e scegline uno di proposito.

<!-- slide light | eyebrow: 06 - Lineage | src: https://docs.databricks.com/aws/en/admin/system-tables/lineage -->
## "Da dove arriva questa colonna?"

<div class="flow" markdown="1">
<span class="step">tabella.colonna sorgente</span><span class="arrow">→</span><span class="step">job / pipeline / notebook</span><span class="arrow">→</span><span class="step gold">tabella.colonna target</span>
</div>

```sql
SELECT DISTINCT source_table_full_name, source_column_name, target_column_name
FROM system.access.column_lineage
WHERE target_table_full_name = '<catalog>.<schema>.orders_checked';
```

<div class="callout warn" markdown="1">
La lineage è "un sottoinsieme di tutti gli eventi di lettura/scrittura". Una riga mancante non prova che non sia successo nulla.
</div>

Note: Le righe hanno entity_type (job, pipeline, notebook, dashboard e altri) e uno statement_id che fa join con system.query.history per SQL warehouse e serverless. Finestra mobile di 395 giorni; Catalog Explorer e l'API di lineage tengono a tempo indefinito la lineage catturata dopo il 1 settembre 2024.

<!-- slide light | eyebrow: 07 - È girato | src: https://docs.databricks.com/aws/en/admin/system-tables/jobs -->
## "Il job è girato, e come è finito?"

```sql
SELECT job_id, run_id, result_state, termination_code
FROM system.lakeflow.job_run_timeline
WHERE result_state IS NOT NULL AND result_state <> 'SUCCEEDED';
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📜 Tabelle SCD2
`jobs`, `job_tasks`, `pipelines`: prendi l'ultimo `change_time` per chiave, poi scarta le righe cancellate.
</div>
<div class="card" markdown="1">
#### 🧱 Tabelle timeline
`job_run_timeline` e simili sono fette orarie immutabili: `result_state` è valorizzato sull'ultima fetta di una run.
</div>
</div>

Note: Lo schema si chiamava workflow, ora è lakeflow. Le righe timeline di solito arrivano entro un'ora.

<!-- slide light | eyebrow: 08 - Limiti | src: https://docs.databricks.com/aws/en/admin/system-tables/compute, https://docs.databricks.com/aws/en/admin/system-tables/ , https://docs.databricks.com/aws/en/admin/system-tables/query-history -->
## Cosa le system tables non ti dicono

<div class="callout warn" markdown="1">
Le tabelle compute coprono compute classico all-purpose, jobs e pipeline Lakeflow. La pagina dice che "non contengono record per serverless compute o SQL warehouse".
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🗓️ Retention
395 giorni di default per la maggior parte delle tabelle; alcune sono senza scadenza (billing usage). Gli admin possono cambiarla.
</div>
<div class="card" markdown="1">
#### 🌍 Regione
La maggior parte degli audit log è disponibile solo nella regione del workspace.
</div>
<div class="card" markdown="1">
#### 🏷️ Etichette
Audit log: Public Preview. Tabelle dei costi: Beta.
</div>
</div>

Per il serverless guarda billing usage e `system.query.history`, non le tabelle compute.

Note: Query history copre SQL warehouse, serverless compute per notebook e job, e pipeline; statement_text è oscurato di default. Retention da 30 a 3650 giorni con l'impostazione st_retention, secondo la overview. La retention oltre i 395 giorni gratuiti comporta costi di storage, secondo la overview.

<!-- slide light | eyebrow: 09 - Data quality | src: https://docs.databricks.com/aws/en/ldp/expectations -->
## Righe sbagliate: warn, drop o fail

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🟡 warn
La riga resta, la metrica viene registrata. SQL: `EXPECT`. Python: `dp.expect`.
</div>
<div class="card" markdown="1">
#### 🟠 drop
La riga viene tolta. `ON VIOLATION DROP ROW`. Python: `dp.expect_or_drop`.
</div>
<div class="card" markdown="1">
#### 🔴 fail
L'update si ferma. `ON VIOLATION FAIL UPDATE`. Python: `dp.expect_or_fail`.
</div>
</div>

```sql
CREATE OR REFRESH MATERIALIZED VIEW orders_checked (
  CONSTRAINT has_store EXPECT (store_id IS NOT NULL),
  CONSTRAINT amount_positive EXPECT (amount > 0) ON VIOLATION DROP ROW
) AS SELECT ...;
```

<div class="joke" markdown="1">
Come il portinaio del paradiso, ma controlla solo le righe.
</div>

Note: Le expectations funzionano su streaming table, materialized view e temporary view. I vincoli devono essere SQL valido: niente funzioni Python custom né subquery su altre tabelle. I nomi sono unici per dataset. Le metriche si vedono solo per warn e drop.

<!-- slide light | eyebrow: 10 - Metriche | src: https://docs.databricks.com/aws/en/ldp/monitor-event-logs, https://docs.databricks.com/aws/en/ldp/observability -->
## Dove finiscono i numeri

<div class="flow" markdown="1">
<span class="step">expectation</span><span class="arrow">→</span><span class="step">event log</span><span class="arrow">→</span><span class="step gold">UI o SQL</span>
</div>

```sql
SELECT explode(from_json(details:flow_progress:data_quality:expectations,
  'array<struct<name: string, dataset: string, passed_records: int, failed_records: int>>'))
FROM event_log('<pipeline-id>')
WHERE event_type = 'flow_progress';
```

- UI: pipeline, scheda Tables, "View data quality".
- La doc descrive anche una system table `pipeline_events` che copre tutte le pipeline di una regione.

Note: Di default solo l'utente run-as della pipeline può interrogare la tabella event log nascosta; puoi pubblicarla dalle impostazioni avanzate. Gli oggetti pipeline SQL standalone non mostrano metriche nella UI: interroga l'event log. Le expectations non sono supportate con AUTO CDC FROM SNAPSHOT.

<!-- slide light | eyebrow: 11 - Monitoring | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/ -->
## Data quality monitoring: i nomi attuali

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📈 Anomaly detection
Controlla freschezza e completezza delle tabelle di uno schema.
</div>
<div class="card" markdown="1">
#### 🔬 Data profiling
Statistiche riassuntive e drift nel tempo. "Formerly known as Lakehouse Monitoring."
</div>
</div>

Gira su serverless compute, fatturato sotto il prodotto `DATA_QUALITY_MONITORING`.

<div class="callout tip" markdown="1">
Le expectations proteggono le righe mentre scorrono. Il monitoring guarda le tabelle dopo che sono atterrate. Di solito servono entrambi.
</div>

Note: La pagina overview non mostra etichette Beta o Preview, ma le sottopagine non sono state lette: controllale per setup e posizione dei risultati prima di una demo live. Il nome del prodotto compare in billing_origin_product.

<!-- slide light | eyebrow: 12 - Alert | src: https://docs.databricks.com/aws/en/jobs/notifications, https://docs.databricks.com/aws/en/jobs/monitor, https://docs.databricks.com/aws/en/sql/user/alerts/ -->
## Avvisa Sara prima dell'amministrazione

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔔 Notifiche dei job
Start, successo, errore, duration warning. A email o destinazioni di sistema (Slack, PagerDuty, Teams, webhook).
</div>
<div class="card" markdown="1">
#### 🧪 Alert SQL
Esegue una query a orario e avvisa se una condizione è vera. Stati: OK, TRIGGERED, ERROR.
</div>
</div>

- Le notifiche a livello job non partono per i retry dei task: usa le notifiche dei task.
- Un alert SQL può anche girare come task in un job.

Note: La cronologia delle run nella UI dei job è tenuta 60 giorni. Una destinazione di sistema la crea un admin. Massimo tre destinazioni di sistema per tipo di evento per job o task. Gli alert SQL hanno la propria query: le saved query esistenti non si riusano.

<!-- slide dark | eyebrow: 13 - Guardalo in azione | src: https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks, https://docs.databricks.com/aws/en/ldp/expectations -->
## Live: il lab in quattro comandi

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run refresh_checked_orders -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="terminal" markdown="1">
SELECT count(*) FROM &lt;catalog&gt;.audit12_dev.orders_checked;   → 172 (illustrativo)
</div>
{: .fragment }

200 righe sintetiche, 28 scartate per `amount <= 0`. Le righe con store NULL restano (salvo importo errato) e vengono contate come failing.
{: .fragment }

Note: L'output è calcolato dalla regola del generatore, non catturato da una run. Poi mostra il pannello data quality ed esegui le query sulle system tables dalla cartella sql del lab.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/admin/system-tables/, https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/system-tables/compute -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔒 Nessun accesso
Interrogare `system` da utente normale: servono grant da un admin.
</div>
<div class="card" markdown="1">
#### ⏳ Troppo presto
Le righe di billing arrivano di norma entro 12 ore. Il job di ieri non c'era ancora.
</div>
<div class="card" markdown="1">
#### 🖥️ Tabella sbagliata
Cercato un job serverless nelle tabelle compute. Non lo contengono.
</div>
<div class="card" markdown="1">
#### ➕ Doppio conteggio
Sommate le righe senza pensare a retraction e restatement.
</div>
</div>

<div class="joke" markdown="1">
Morale: le sacre pergamene non mentono mai, ma il coro le canta un po' in ritardo.
</div>

Note: Ogni card corrisponde a un comportamento documentato. La lineage è un sottoinsieme di eventi, quindi "nessuna riga di lineage" non è una prova.

<!-- slide dark | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/admin/system-tables/audit-logs -->
## Mini quiz

1. Quale azione delle expectations ferma l'update?
2. Perché filtrare le query di audit su `event_date`?
3. Le tabelle `system.compute` contengono il serverless compute?

Note: Risposte nella slide successiva.

<!-- slide light | eyebrow: 16 - Risposte | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/admin/system-tables/audit-logs, https://docs.databricks.com/aws/en/admin/system-tables/compute -->
## Risposte

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`fail`: `ON VIOLATION FAIL UPDATE`.
</div>
<div class="card" markdown="1">
#### 2
La doc dice che migliora le prestazioni della query.
</div>
<div class="card" markdown="1">
#### 3
No. La pagina dice che non contengono serverless compute né SQL warehouse.
</div>
</div>

Altre cinque domande nella pagina di teoria.

Note: Quiz completo con risposte nella teoria.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/admin/system-tables/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Detective dell'Audit
- Sai interrogare le system tables per audit, costi, lineage ed esecuzioni dei job.
- Sai aggiungere expectations warn, drop e fail e leggerne le metriche.
- Sai configurare le notifiche e scegliere tra alert dei job e alert SQL.
- Prossimo: README del lab, pagina di teoria, poi il modulo 13 (sicurezza e costi). Gigi non parla ancora.
</div>

Note: Stessi outcome di module.yml.
