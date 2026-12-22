# Ripasso di teoria: Audit e observability

Le system tables rispondono a "chi, cosa, quanto, da dove". Expectations e monitoring proteggono i dati. Notifiche e alert avvisano per tempo.
Ogni affermazione ha il link alla pagina ufficiale. Verificato il 2026-12-22. Bozza: non ancora rivista da una seconda persona.

## Concetti chiave

- **System tables**: tabelle in sola lettura nel catalog `system`; sono gratuite e paghi il compute che le interroga. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Accesso.** Gli account admin leggono di default. Gli altri servono `USE CATALOG`, `USE SCHEMA` e `SELECT` concessi da un admin. Le view `<schema>_by_principal` sono aperte a ogni utente dell'account di default e richiedono Databricks Runtime 19 o superiore su compute che rispetta i requisiti ABAC. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Abilitare uno schema.** La CLI ha `databricks system-schemas enable <metastore-id> <nome-schema>` (l'esempio della pagina CLI scrive `system.audit`, ma la tabella audit sta nello schema `access`: esegui `list` e copia il nome esatto), più `disable` e `list`; chi esegue deve essere account admin o metastore admin. [CLI system-schemas](https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands)
- **Retention.** 395 giorni di default per la maggior parte delle tabelle; alcune senza scadenza (per esempio `system.billing.usage`, `system.compute.clusters`). L'impostazione accetta da 30 a 3650 giorni. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Audit log.** `system.access.audit` (Public Preview). Colonne chiave: `event_time`, `event_date`, `user_identity`, `service_name`, `action_name`, `request_params`, `response`, `identity_metadata`. Gli eventi a livello account hanno `workspace_id = 0`. Filtra su `event_date`. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- **Billing.** `system.billing.usage` ha `sku_name`, `usage_quantity`, `usage_unit`, `usage_metadata` (con `job_id`, `job_run_id`, `dlt_pipeline_id`, `warehouse_id` e altri), `billing_origin_product`, `record_type` (ORIGINAL, RETRACTION, RESTATEMENT). I record ORIGINAL sono di norma disponibili entro 12 ore. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- **Prezzi.** `system.billing.list_prices` registra i prezzi degli SKU con `price_start_time`, `price_end_time`, `sku_name`, `currency_code` e una struct `pricing`. [Pricing](https://docs.databricks.com/aws/en/admin/system-tables/pricing)
- **Lineage.** `system.access.table_lineage` e `column_lineage`: un sottoinsieme degli eventi di lettura/scrittura, finestra mobile di 395 giorni; `statement_id` collega a query history. [Lineage](https://docs.databricks.com/aws/en/admin/system-tables/lineage)
- **Job e pipeline.** `system.lakeflow` (prima `workflow`): `jobs`, `job_tasks`, `pipelines` sono SCD2; `job_run_timeline`, `job_task_run_timeline`, `pipeline_update_timeline` sono timeline immutabili. [Tabelle jobs](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- **Expectations.** warn (default, riga tenuta), drop (`ON VIOLATION DROP ROW`), fail (`ON VIOLATION FAIL UPDATE`). Funzionano su streaming table, materialized view e temporary view. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- **Event log.** Si interroga con `event_log(<pipeline-id>)`; i conteggi di data quality sono in `details:flow_progress:data_quality:expectations` degli eventi `flow_progress`. [Event log](https://docs.databricks.com/aws/en/ldp/monitor-event-logs)
- **Data quality monitoring.** Anomaly detection (freschezza, completezza) e data profiling (statistiche e drift; prima Lakehouse Monitoring); serverless, fatturato sotto `DATA_QUALITY_MONITORING`. [Data quality monitoring](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/)
- **Notifiche dei job.** Eventi: start, successo, errore, duration warning, streaming backlog. Destinazioni: email o destinazioni di sistema (Slack, PagerDuty, Microsoft Teams, webhook). [Notifiche](https://docs.databricks.com/aws/en/jobs/notifications)
- **Alert SQL.** Eseguono una query a orario e avvisano quando una condizione è vera; stati OK, TRIGGERED, ERROR. [Alert SQL](https://docs.databricks.com/aws/en/sql/user/alerts/)

## Buone pratiche

- Inizia ogni query di audit con un filtro su `event_date` e un `LIMIT` piccolo; leggi qualche riga prima di scrivere i filtri. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- Aggrega il billing con una `SUM(usage_quantity)` semplice, così le retraction si compensano. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- Sulle tabelle SCD2 prendi l'ultimo `change_time` per chiave, poi filtra `delete_time IS NULL`. [Tabelle jobs](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- Usa `billing_origin_product` per distinguere prodotti che condividono lo stesso SKU. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- Usa fail solo per regole che devono fermare il flusso; la pagina nota che in una pipeline continua si fermano il flow che fallisce e i suoi dipendenti. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- Usa le notifiche a livello task se vuoi le mail per i retry. [Notifiche](https://docs.databricks.com/aws/en/jobs/notifications)
- Dai l'accesso alle system tables a gruppi, non uno per uno (nostro consiglio, non una regola documentata).

## Trappole comuni

- **Posto sbagliato per il serverless.** Le tabelle compute contengono compute classico all-purpose, jobs e pipeline Lakeflow, non serverless né SQL warehouse. [Tabelle compute](https://docs.databricks.com/aws/en/admin/system-tables/compute)
- **Guardare troppo presto.** Le righe di billing di norma impiegano fino a 12 ore. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
- **Fidarsi della lineage come completa.** È un sottoinsieme di eventi. [Lineage](https://docs.databricks.com/aws/en/admin/system-tables/lineage)
- **Regione.** La maggior parte degli audit log è disponibile solo nella regione del workspace. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- **Limiti delle expectations.** Niente funzioni Python custom né subquery su altre tabelle; nessuna metrica per fail; non supportate con `AUTO CDC FROM SNAPSHOT`. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- **Testo SQL nascosto.** `statement_text` in query history è oscurato di default; alcune chiavi di `request_params` sono nascoste se non sei account admin o in `databricks_pii_access`. [Query history](https://docs.databricks.com/aws/en/admin/system-tables/query-history) , [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs)
- **Free Edition.** Le pagine Free Edition non nominano le system tables (UNVERIFIED); non c'è account console. [Limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- **Etichette Preview.** Audit log è Public Preview, le tabelle dei costi Beta: il comportamento può cambiare. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)

## Quiz (5 domande, risposte in fondo)

1. Quali tre privilegi servono a un non-admin per interrogare una system table?
2. Un job è girato ieri in serverless. Quale famiglia di tabelle non ne elenca il compute?
3. Quali valori di `record_type` compaiono nel billing usage e cosa fa una SUM semplice?
4. Quale azione delle expectations tiene le righe non valide e registra solo una metrica?
5. Nomina le due funzioni attuali di data quality monitoring.

**Risposte.**
1. `USE CATALOG` su `system`, `USE SCHEMA` e `SELECT`, concessi da un admin. [Overview](https://docs.databricks.com/aws/en/admin/system-tables/)
2. Le tabelle `system.compute` (classico all-purpose, jobs e pipeline; niente serverless). [Tabelle compute](https://docs.databricks.com/aws/en/admin/system-tables/compute)
3. ORIGINAL, RETRACTION, RESTATEMENT. Una retraction è l'opposto dell'originale, quindi la SUM la compensa. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
4. warn, il default: `EXPECT` senza `ON VIOLATION`. [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
5. Anomaly detection e data profiling. [Data quality monitoring](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/)

## Fonti ufficiali

- https://docs.databricks.com/aws/en/admin/system-tables/
- https://docs.databricks.com/aws/en/admin/system-tables/audit-logs
- https://docs.databricks.com/aws/en/admin/system-tables/billing
- https://docs.databricks.com/aws/en/admin/system-tables/pricing
- https://docs.databricks.com/aws/en/admin/system-tables/lineage
- https://docs.databricks.com/aws/en/admin/system-tables/jobs
- https://docs.databricks.com/aws/en/admin/system-tables/compute
- https://docs.databricks.com/aws/en/admin/system-tables/query-history
- https://docs.databricks.com/aws/en/dev-tools/cli/reference/system-schemas-commands
- https://docs.databricks.com/aws/en/ldp/expectations
- https://docs.databricks.com/aws/en/ldp/observability
- https://docs.databricks.com/aws/en/ldp/monitor-event-logs
- https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-quality-monitoring/
- https://docs.databricks.com/aws/en/jobs/monitor
- https://docs.databricks.com/aws/en/jobs/notifications
- https://docs.databricks.com/aws/en/sql/user/alerts/
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
