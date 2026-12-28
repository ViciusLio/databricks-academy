<!-- slide title | eyebrow: 07 - Build -->
# Lakeflow Jobs: <span class="accent">orchestra</span> la tua pipeline

Da un mucchio di notebook a un solo job con grafo, schedule, retry e alert, definito come bundle.

Note: Circa 55 minuti. Nome prodotto: Lakeflow Jobs (la documentazione lo descrive come workflow automation per Databricks). Il lab usa dati sintetici e `--profile <your-profile>`.

<!-- slide dark | eyebrow: Purgatorio - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_IV -->
<p class="canto-verse">che sempre al cominciar di sotto è grave;<br>e quant’om più va sù, e men fa male.</p>

<small>Dante, Purgatorio IV, vv. 89-90</small>

**Rifacimento:** La prima notte è sempre una salita;<br>ritenta il task, ripara dove cade;<br>un solo avviso, e la veglia è finita.

<small>*In breve: La prima notte è sempre una salita: ritenta il task, ripara da dove è caduto, e un solo avviso basta a chiudere la veglia.*</small>

Albedo, l’imbiancamento: Lakeflow Jobs.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/jobs/ -->
## La missione di Sara: la sorpresa delle 6

<p class="mission">DataDevilAngel vuole numeri di vendita freschi sul telefono di ogni manager entro le 6. Sara ha quattro notebook (carica, riassume per regione, pubblica, avvisa) e una routine mattutina: lanciarli a mano.</p>

- Un giorno il caricamento si ferma a metà. Il riassunto parte lo stesso, sui dati di ieri. Nessuno viene avvisato.
- **La sua missione:** un solo job che conosce l'ordine, le regole e chi avvisare. Gigi, lo script legacy, va in pensione.

<div class="joke" markdown="1">
L'unica cosa che dovrebbe partire alle 6 del mattino è il coro degli angeli.
</div>

Note: Chiedi chi ha una checklist "lancia questi 4 notebook in ordine". Quella checklist è un job che aspetta di essere scritto.

<!-- slide light | eyebrow: 02 - Concetti | src: https://docs.databricks.com/aws/en/jobs/ -->
## Job, task, trigger

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Job
La risorsa principale per coordinare, schedulare ed eseguire le operazioni. Contiene trigger, parametri, notifiche, Git.
</div>
<div class="card" markdown="1">
#### Task
Un'unità di lavoro specifica dentro un job. Task e dipendenze formano un DAG (grafo diretto aciclico).
</div>
<div class="card" markdown="1">
#### Trigger
Ciò che avvia una run: un orario o un evento, per esempio nuovi dati in arrivo.
</div>
</div>

<div class="joke" markdown="1">
Job, task, trigger: tre parole, zero mistero.
</div>

Note: Tre parole bastano per leggere tutto il prodotto. La UI dei Jobs mostra il DAG nella vista Graph.

<!-- slide light | eyebrow: 03 - Tipi di task | src: https://docs.databricks.com/aws/en/jobs/configure-task, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Cosa può essere un task?

| Nella UI | Chiave nel bundle |
|---|---|
| Notebook | `notebook_task` |
| Python script | `spark_python_task` |
| Python wheel | `python_wheel_task` |
| SQL | `sql_task` |
| Pipeline | `pipeline_task` |
| Run Job (job dentro un job) | `run_job_task` |
| If/else | `condition_task` |
| For each | `for_each_task` |

In elenco anche: dbt, JAR, Spark Submit, dashboard, SQL alert, Power BI e altri. Controlla la pagina per l'elenco attuale.

Note: L'elenco cambia spesso e alcune voci hanno l'etichetta Beta o Public Preview. Non promettere un tipo di task senza aprire la pagina. I job serverless non coprono tutti i tipi: guarda la pagina serverless.

<!-- slide light | eyebrow: 04 - Dipendenze | src: https://docs.databricks.com/aws/en/jobs/control-flow, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Dipendenze e "Run if"

```yaml
- task_key: publish
  depends_on:
    - task_key: per_region
  run_if: ALL_SUCCESS        # il default
```

"Run if" decide quale risultato serve a monte:

- All succeeded (default), At least one succeeded, None failed
- All done, At least one failed, All failed

<div class="callout tip" markdown="1">
"At least one failed" è il modo per costruire un ramo di alert dentro il grafo.
</div>

Note: I valori enum del bundle (ALL_SUCCESS, AT_LEAST_ONE_FAILED...) vengono dalla pagina dei task type del bundle, le etichette UI dalla pagina control-flow. Un task disabilitato viene saltato e i task a valle sono giudicati dalla loro regola Run if.

<!-- slide light | eyebrow: 05 - Control flow | src: https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types, https://docs.databricks.com/aws/en/jobs/control-flow -->
## If/else: ramifica su un valore

```yaml
- task_key: check_mode
  condition_task:
    op: EQUAL_TO
    left: "{{job.parameters.run_mode}}"
    right: full
- task_key: full_reload_notice
  depends_on:
    - task_key: check_mode
      outcome: "true"
```

- Operatori: uguale, diverso, maggiore, minore (e varianti con uguale).
- `outcome` dentro `depends_on` vale solo per un condition task.
- Un condition task non supporta retry né notifiche.

Note: Left e right possono essere parametri del job, task value o dynamic value. Il lab ramifica su un parametro del job, la versione più semplice.

<!-- slide light | eyebrow: 06 - Control flow | src: https://docs.databricks.com/aws/en/jobs/for-each, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## For each: un task, molti input

```yaml
- task_key: per_region
  for_each_task:
    inputs: "{{job.parameters.regions}}"
    concurrency: 2
    task:
      task_key: summarize_region
      # ... un task normale, usa {{input}}
```

- Input: un array JSON, un riferimento a task value o un parametro del job.
- `{{input}}` è l'elemento corrente; `{{input.<key>}}` un campo di un oggetto.
- La concurrency di default è 1 secondo la pagina For each (la pagina del bundle lo dice diversamente): impostala esplicitamente. Niente For each annidato.
- I task a valle dipendono dal For each, non dal task annidato.

<div class="joke" markdown="1">
For each: quando un angelo non basta, e nemmeno un ciclo for in un notebook.
</div>

Note: Esistono limiti di dimensione (5.000 caratteri scritti nella UI, 48 KB via task value, 10.000 per i parametri del job). Attenzione al tetto di 5 task concorrenti della Free Edition.

<!-- slide light | eyebrow: 07 - Dati tra task | src: https://docs.databricks.com/aws/en/jobs/task-values, https://docs.databricks.com/aws/en/jobs/dynamic-value-references -->
## Parametri e task value

- **Parametri del job**: valori fissati all'avvio della run. Si usano con <code>&#123;&#123;job.parameters.nome&#125;&#125;</code>. Si possono sovrascrivere in una run manuale, da un trigger o in una repair.
- **Task value**: un task lo imposta, uno successivo lo legge: `dbutils.jobs.taskValues.set(key=..., value=...)`.
- Lo si legge come parametro del task: <code>&#123;&#123;tasks.&lt;task_name&gt;.values.&lt;value_name&gt;&#125;&#125;</code> (la documentazione lo raccomanda al posto di `get`).
- Un task value deve essere JSON e sotto i 48 KiB.

I riferimenti dinamici danno anche `job.id`, `job.run_id`, `job.start_time.iso_date`, `job.trigger.type`.

Note: Un errore di battitura dentro le doppie graffe con sintassi sconosciuta resta in silenzio come testo letterale: stampa il parametro nella prima run. L'aritmetica sulle date nei riferimenti è Beta e serve un admin.

<!-- slide light | eyebrow: 08 - Trigger | src: https://docs.databricks.com/aws/en/jobs/triggers, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Quando parte?

- **Scheduled** (cron Quartz + fuso orario), **table update**, **file arrival**, **continuous**, **manuale**. Model update e job completion sono Beta.
- Fino a cinque trigger per job; un trigger continuous non si combina con altri.
- Di default è attiva una sola run del job per volta.
- Mettere in pausa un trigger: le run in corso continuano, non ne partono di nuove.

```yaml
schedule:
  quartz_cron_expression: "0 0 6 * * ?"
  timezone_id: UTC
  pause_status: PAUSED
```

Note: Nel bundle la modalità development mette in pausa schedule e trigger al posto tuo. Il lab tiene la schedule PAUSED in ogni target, così nessuna run a sorpresa. I dettagli del cron sono nella pagina "scheduled" linkata dalla pagina dei trigger.

<!-- slide light | eyebrow: 09 - Fallimenti | src: https://docs.databricks.com/aws/en/jobs/repair-job-failures, https://docs.databricks.com/aws/en/jobs/configure-task -->
## Retry o repair?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Retry
Automatico, per task, mentre la run è in corso. Di default la maggior parte delle configurazioni non fa retry. Con timeout e retry insieme, il timeout vale per ogni retry.
</div>
<div class="card" markdown="1">
#### Repair
Manuale, dopo che la run è fallita. Riesegue solo i task non riusciti e i loro dipendenti, con le impostazioni attuali, dall'inizio di ciascun task.
</div>
</div>

- La repair richiede un job con due o più task e lo stesso grafo.
- Non si riparano singole iterazioni di un For each.

<div class="callout warn" markdown="1">
Jobs non rende i task idempotenti. Una riesecuzione dopo una scrittura parziale può duplicare i dati. Meglio overwrite o merge.
</div>

<div class="joke" markdown="1">
Retry è il cuoco che riprova. Repair è il capo che dice: rifate solo quelle bruciate.
</div>

Note: Le notifiche a livello job non partono quando i task falliti vengono ritentati; per sapere di ogni tentativo fallito usa le notifiche a livello task.

<!-- slide light | eyebrow: 10 - Alert | src: https://docs.databricks.com/aws/en/jobs/notifications -->
## Avvisa una persona, una volta sola

- Eventi: start, successo, fallimento, durata sopra soglia, backlog di streaming sopra soglia.
- Destinazioni: email, oppure system destination (Slack, Microsoft Teams, PagerDuty, webhook HTTP). Le system destination le configura un admin.
- Fino a tre system destination per tipo di evento per job o task.
- Una run che finisce "Succeeded with failures" conta come successo.

```yaml
email_notifications:
  on_failure:
    - ${var.alert_email}
```

Note: L'avviso di durata richiede che sia impostata una durata attesa. Esistono mute per run saltate e annullate.

<!-- slide light | eyebrow: 11 - Identità e compute | src: https://docs.databricks.com/aws/en/jobs/run-serverless-jobs, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Chi lo esegue, e su cosa?

- **Run as**: l'identità con cui gira il job. Nel bundle `run_as` accetta uno tra utente, service principal o gruppo; di default è il creatore. La modalità production raccomanda un service principal.
- **Serverless**: nessun cluster da configurare. Task supportati: notebook, Python script, dbt, Python wheel, JAR. Richiede Unity Catalog e standard access mode.
- Scegli una versione di environment esplicita per run ripetibili.
- Performance-optimized è il default; la modalità standard parte più lenta (da 4 a 6 minuti secondo la documentazione) e costa meno.

Note: In produzione run as dovrebbe essere un service principal, così il job non si rompe quando una persona se ne va. La Free Edition è solo serverless, quindi si adatta.

<!-- slide light | eyebrow: 12 - Bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Tutto il job è una risorsa del bundle

<div class="flow" markdown="1">
<span class="step">ingest</span><span class="arrow">→</span><span class="step">check_mode</span><span class="arrow">+</span><span class="step">per_region ×4</span><span class="arrow">→</span><span class="step gold">publish</span><span class="arrow">oppure</span><span class="step">alert_on_failure</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📄 databricks.yml
Variabili, target dev e prod.
</div>
<div class="card" markdown="1">
#### 🍕 resources/daily_orders.yml
Il job: task, schedule, alert.
</div>
<div class="card" markdown="1">
#### 🐍 src/
Il Python di ogni task.
</div>
</div>

Note: Riusa il layout del modulo 09. Se la classe l'ha saltato, dedica cinque minuti a databricks.yml, include e target.

<!-- slide dark | eyebrow: 13 - Live | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Guardalo in azione: deploy, run, rompi, ripara

<div class="flow" markdown="1">
<span class="step">validate</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step gold">run</span><span class="arrow">→</span><span class="step">rompi</span><span class="arrow">→</span><span class="step">ripara</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run daily_orders -t dev --profile <your-profile>

*stampa un URL della run: aprilo, leggi il grafo*
</div>
{: .fragment }

<div class="terminal" markdown="1">
aggiungi --fail-region west, rifai deploy, rilancia

*west fallisce, publish viene saltato, alert_on_failure parte*
</div>
{: .fragment }

Note: Gli output attesi sono scritti dalla documentazione, non incollati da una run reale; le parole possono differire. Togli l'errore, rifai il deploy, poi Repair run nella UI: si rieseguono solo il lavoro fallito e i suoi dipendenti.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/jobs/repair-job-failures, https://docs.databricks.com/aws/en/jobs/triggers, https://docs.databricks.com/aws/en/jobs/dynamic-value-references -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔥 Aureole doppie
Scritture in append più retry o repair fanno righe duplicate. Meglio overwrite o merge.
</div>
<div class="card" markdown="1">
#### 🔥 Mobili spostati
Cambiare il grafo dei task prima di una repair non è permesso: deve coincidere con la run originale.
</div>
<div class="card" markdown="1">
#### 🔥 Due run, una tabella
Di default è attiva una run; con la coda disattivata, le run della maggior parte dei trigger vengono saltate oltre il limite.
</div>
<div class="card" markdown="1">
#### 🔥 Refuso silenzioso
Un dynamic value sbagliato resta testo letterale, senza errore. Stampalo nella prima run.
</div>
</div>

<div class="callout warn" markdown="1">
Poi: un solo task gigante (la repair costa di più) e una schedule riattivata per sbaglio.
</div>

Note: Scegli la trappola in cui il pubblico è davvero caduto. Ognuna è nella pagina linkata.

<!-- slide light | eyebrow: 15 - Riepilogo | src: https://docs.databricks.com/aws/en/jobs/ -->
## Riepilogo

- Un job è un insieme di task in un DAG più trigger, parametri e notifiche.
- `depends_on`, `run_if`, if/else e for each danno il control flow.
- Il retry è automatico e per task; la repair è manuale e per run.
- Scrivi task idempotenti. Avvisa sui fallimenti.
- Il job è una risorsa del bundle: rivedibile, versionato, distribuito per target.

Note: Rimanda al modulo 09 per deploy e destroy, e avanti al modulo 11 per il CI/CD.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/jobs/control-flow, https://docs.databricks.com/aws/en/jobs/repair-job-failures, https://docs.databricks.com/aws/en/jobs/for-each -->
## Mini quiz

1. Quale regola Run if avvia un task quando almeno un task a monte è fallito?
2. Cosa riesegue Repair run?
3. Un task a valle può dipendere dal task annidato di un For each?

Note: Risposte. 1: "At least one failed". 2: solo i task non riusciti e i loro dipendenti, con le impostazioni attuali. 3: no, dipende dal task For each stesso.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/jobs/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Direttore d'Orchestra
- Sai costruire un job multi-task con dipendenze, if/else e for each.
- Sai fare retry, repair e alert quando una run va male.
- Sai definire tutto il job come risorsa di un bundle.
- Avanti: il lab, il riepilogo teorico, poi il modulo 08.
</div>
