# Riepilogo teorico: Lakeflow Jobs

Pagine ufficiali: [Lakeflow Jobs](https://docs.databricks.com/aws/en/jobs/) · [task](https://docs.databricks.com/aws/en/jobs/configure-task) · [control flow](https://docs.databricks.com/aws/en/jobs/control-flow). Controllate il 2026-12-22; la documentazione cambia spesso, quindi riapri la pagina prima di citare un limite.

## Concetti chiave

- **Job, task, trigger.** Un job è la risorsa principale per coordinare, schedulare ed eseguire le operazioni; un task è un'unità di lavoro al suo interno; un trigger avvia una run. Task e dipendenze formano un DAG. [fonte](https://docs.databricks.com/aws/en/jobs/)
- **Tipi di task**: notebook, Python script, Python wheel, SQL, pipeline, dbt, JAR, Run Job, If/else e For each (alcuni Beta o Public Preview). [fonte](https://docs.databricks.com/aws/en/jobs/configure-task)
- **Run if** ha sei regole: All succeeded (default), At least one succeeded, None failed, All done, At least one failed, All failed. Nel bundle i valori sono `ALL_SUCCESS`, `AT_LEAST_ONE_SUCCESS`, `NONE_FAILED`, `ALL_DONE`, `AT_LEAST_ONE_FAILED`, `ALL_FAILED`. [nomi UI](https://docs.databricks.com/aws/en/jobs/control-flow), [chiavi bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **If/else** (`condition_task`) confronta due valori con `EQUAL_TO`, `NOT_EQUAL`, `GREATER_THAN`, `GREATER_THAN_OR_EQUAL`, `LESS_THAN`, `LESS_THAN_OR_EQUAL`; i task a valle scelgono il ramo con `outcome: "true"` o `"false"`. Un condition task non supporta retry né notifiche. [fonte](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **For each** esegue un task annidato una volta per input (array JSON, riferimento a task value o parametro del job). `{{input}}` è l'elemento corrente. La concurrency di default è 1 secondo la pagina For each, mentre la pagina dei task type del bundle dice che se non è impostata tutte le iterazioni possono girare in parallelo: impostala esplicitamente; niente For each annidato; i task a valle dipendono dal task For each. [fonte](https://docs.databricks.com/aws/en/jobs/for-each)
- **Parametri.** Le chiavi dei parametri del job possono contenere solo `_ - .` o caratteri alfanumerici; se un parametro del job e uno del task hanno la stessa chiave, vince quello del job. Si possono sovrascrivere in una run manuale, da un trigger e in una repair. [fonte](https://docs.databricks.com/aws/en/jobs/job-parameters)
- **Dynamic value reference**: `{{job.id}}`, `{{job.run_id}}`, `{{job.parameters.<name>}}`, `{{job.start_time.iso_date}}`, `{{job.trigger.type}}`, `{{tasks.<task_name>.values.<value_name>}}`. Una sintassi sconosciuta dentro le doppie graffe è trattata come testo letterale, senza errore. [fonte](https://docs.databricks.com/aws/en/jobs/dynamic-value-references)
- **Task value**: si impostano con `dbutils.jobs.taskValues.set` e devono essere JSON sotto i 48 KiB. [fonte](https://docs.databricks.com/aws/en/jobs/task-values)
- **Trigger**: scheduled, table update, file arrival, continuous, manuale; model update e job completion sono Beta. Un job può avere fino a cinque trigger; un trigger continuous non si combina con altri; di default è attiva una sola run. [fonte](https://docs.databricks.com/aws/en/jobs/triggers)
- **Repair run** riesegue i task non riusciti e i loro dipendenti con le impostazioni attuali; il grafo deve coincidere con l'originale; le singole iterazioni di un For each non si riparano; il job deve avere due o più task. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- **Notifiche**: eventi start, successo, fallimento, soglie di durata e di backlog streaming; email o system destination (Slack, Microsoft Teams, PagerDuty, webhook), fino a tre system destination per tipo di evento; le notifiche a livello job non partono per i fallimenti ritentati. [fonte](https://docs.databricks.com/aws/en/jobs/notifications)
- **Serverless**: task supportati notebook, Python script, dbt, Python wheel e JAR; richiede Unity Catalog e standard access mode; la documentazione raccomanda una versione di environment esplicita. [fonte](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)
- **Limiti sulla pagina Jobs**: 2000 task run concorrenti per workspace, 12000 job salvati, 1000 task per job. [fonte](https://docs.databricks.com/aws/en/jobs/)

## Buone pratiche

1. **Task idempotenti.** Jobs non lo fa per te; rieseguire un task che ha scritto a metà può duplicare i dati. Usa overwrite o merge. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
2. **Task piccoli.** Repair e retry lavorano per task, quindi un task piccolo costa meno da rieseguire. (Consiglio di design, deriva dal comportamento della repair.)
3. **Un ramo di alert nel grafo** con `run_if: AT_LEAST_ONE_FAILED`, più le notifiche del job. [fonte](https://docs.databricks.com/aws/en/jobs/control-flow)
4. **Notifiche a livello task** se vuoi sapere di ogni tentativo fallito di un task ritentato. [fonte](https://docs.databricks.com/aws/en/jobs/notifications)
5. **Preferisci serverless** dove il tipo di task è supportato; la documentazione lo raccomanda per tutti i task. Fissa la versione di environment. [fonte](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)
6. **In produzione usa un service principal**, non una persona. [fonte](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
7. **Definisci il job in un bundle**, con variabili per catalog e schema e un target per ambiente; la modalità development mette in pausa schedule e trigger. [fonte](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
8. **Valori di run nei parametri del job, valori di deploy nelle variabili del bundle.** [fonte](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)

## Trappole comuni

- Scritture in append più retry o repair danno duplicati. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- Cambiare task o dipendenze prima di una repair: non è permesso, il grafo deve coincidere. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- Un For each fallisce se il task a monte che gli fornisce l'input è disabilitato. [fonte](https://docs.databricks.com/aws/en/jobs/for-each)
- Input grandi per un For each: 5.000 caratteri nella UI, 48 KB via task value, 10.000 per i parametri del job. [fonte](https://docs.databricks.com/aws/en/jobs/for-each)
- Run sovrapposte: di default una sola run attiva; con la coda disattivata, le run della maggior parte dei trigger vengono saltate oltre il limite. [fonte](https://docs.databricks.com/aws/en/jobs/triggers)
- Free Edition: solo serverless, massimo 5 task di job concorrenti. Che CLI e bundle funzionino lì non è scritto nella documentazione (UNVERIFIED): prova prima. [fonte](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- Numeri dei retry: le pagine non indicano un numero di retry consigliato. `max_retries` e `min_retry_interval_millis` (millisecondi) sono elencati nella pagina dei task type del bundle; se `max_retries` non è impostato, su compute classico il task non viene ritentato. [fonte](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)

## Quiz (5 domande, risposte in fondo)

1. Quale regola Run if avvia un task anche se alcuni task a monte sono falliti, purché tutti siano finiti?
2. Un job ha un solo task ed è fallito. Si può usare Repair run?
3. Hai aggiunto `--fail-region west` per un test e poi lo hai tolto. Cosa deve essere vero perché Repair run funzioni?
4. Perché `summarize_region` usa overwrite e non append?
5. Un For each non ha `concurrency`. Quante iterazioni girano insieme?

**Risposte**
1. All done. [fonte](https://docs.databricks.com/aws/en/jobs/control-flow)
2. No. La repair richiede due o più task; rilancia il job con Run now. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
3. Il grafo dei task (task e dipendenze) deve coincidere con la run originale. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
4. Perché le riesecuzioni (retry o repair) non duplichino le righe. [fonte](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
5. La pagina For each dice una (il default); la pagina del bundle lo dice diversamente, quindi imposta `concurrency` esplicitamente. [fonte](https://docs.databricks.com/aws/en/jobs/for-each)

## Fonti ufficiali

- https://docs.databricks.com/aws/en/jobs/
- https://docs.databricks.com/aws/en/jobs/configure-task
- https://docs.databricks.com/aws/en/jobs/control-flow
- https://docs.databricks.com/aws/en/jobs/for-each
- https://docs.databricks.com/aws/en/jobs/task-values
- https://docs.databricks.com/aws/en/jobs/job-parameters
- https://docs.databricks.com/aws/en/jobs/dynamic-value-references
- https://docs.databricks.com/aws/en/jobs/triggers
- https://docs.databricks.com/aws/en/jobs/repair-job-failures
- https://docs.databricks.com/aws/en/jobs/notifications
- https://docs.databricks.com/aws/en/jobs/run-serverless-jobs
- https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types
