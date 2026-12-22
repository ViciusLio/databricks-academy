# Riepilogo teoria: DABs avanzato

I Declarative Automation Bundles (DABs, prima Databricks Asset Bundles) gestiscono molti tipi di risorsa da una sola cartella. Questa pagina copre la parte avanzata: risorse, riferimenti, variabili, override, presets, adozione di risorse esistenti, template, bundle in Python e direct engine.
Ogni affermazione rimanda alla pagina ufficiale da cui viene. Verificato il 2026-12-22. Rivisto in modo indipendente il 2026-12-22 (vedi REVIEW.md); il lab non è stato eseguito su un workspace. Le voci marcate UNVERIFIED non sono state confermate e vanno controllate prima di farci affidamento.

## Concetti chiave

- **Risorse.** Si dichiarano sotto il mapping `resources`; `databricks bundle validate` avvisa se trova proprietà sconosciute. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Tipi.** La tabella elenca 44 tipi, tra cui job, pipeline, schema, volume, dashboard, app, catalog, sql_warehouse, registered_model, genie_agents e genie_spaces. Le chiavi YAML sono al plurale (`schemas`, `volumes`, `pipelines`). Alcuni campi hanno etichette Beta o Preview: leggi quella del campo che usi. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Chiavi di schema e volume.** Lo schema accetta `name` e `catalog_name` (obbligatori), più `comment`, `properties`, `storage_root`, `grants`. Il volume accetta `name`, `catalog_name`, `schema_name`, più `comment`, `volume_type`, `storage_location`, `grants`. Le chiavi sono elencate nella pagina resources; quali siano obbligatorie viene dal JSON schema della CLI (`databricks bundle schema`, qui v1.14.0), non da quella pagina. La pagina aggiunge che il proprietario di uno schema è sempre l'utente che fa il deploy (`run_as` è ignorato per gli schema). [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **Riferimenti tra risorse.** `${resources.<tipo>.<chiave>.<campo>}`, per esempio `${resources.jobs.<job-name>.id}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Variabili complex.** Una variabile è una stringa salvo `type: complex`, l'unico valore valido per `type`; si usa come `${var.my_cluster}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Lookup.** `lookup: { <tipo-oggetto>: '<nome>' }` trasforma un nome in un id. Tipi: alert, cluster_policy, cluster, dashboard, instance_pool, job, metastore, notification_destination, pipeline, query, service_principal, warehouse. Nome mancante o duplicato è un errore. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Precedenza** (dalla più forte): `--var`, `BUNDLE_VAR_<nome>`, `variable-overrides.json`, `variables` del target, `default` top-level. Le variabili valgono al momento del deploy. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Substitutions.** `${bundle.name}`, `${bundle.target}`, `${workspace.host}`, `${workspace.current_user.userName}`, `${workspace.current_user.short_name}`, `${workspace.file_path}`, `${workspace.root_path}`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **include.** Glob relativi al file che li dichiara; tutto tranne `databricks.yml` va elencato. La documentazione non indica un ordine di merge tra file inclusi (UNVERIFIED). [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- **Override per target.** I task si uniscono per `task_key`, i job cluster per `job_cluster_key`, i cluster di pipeline per `label`, gli artifact per identificatore; in caso di conflitto vince il target e i campi non in conflitto di entrambi restano. [Override with target settings](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override)
- **Mode e presets.** I comportamenti di development e production sono nel modulo 09. Presets: `artifacts_dynamic_version`, `jobs_max_concurrent_runs`, `name_prefix`, `pipelines_development`, `source_linked_deployment` (deprecato), `tags`, `trigger_pause_status`; in development mode `trigger_pause_status` è sempre `PAUSED`. I presets battono il mode, e l'impostazione della singola risorsa batte i presets. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- **Schemi in dev mode.** Il prefisso di `presets.name_prefix` o del dev mode si aggiunge ai nomi degli schema Unity Catalog; `experimental.skip_name_prefix_for_schema` (CLI 0.255.0) lo salta. I tag non sono supportati per gli schema. I volumi non ricevono il prefisso dev in development mode. [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference) [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- **generate.** `databricks bundle generate` ha i sottocomandi app, dashboard, genie-space, job, pipeline. Per un job: `--existing-job-id`, `--bind`, `-d/--config-dir`, `-s/--source-dir`, `-f/--force`; sono supportati solo i job con notebook task. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **bind.** `databricks bundle deployment bind KEY RESOURCE_ID` (`--auto-approve`, `--force-lock`), `unbind KEY`, `migrate`. Il bind è supportato per tutti i tipi di risorsa; formati ID: job numerico, pipeline UUID, schema `catalog.schema`, volume `catalog.schema.volume`. Deployare la config di una risorsa esistente senza bind crea una risorsa nuova. Usa bind con `--target`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Template personalizzati.** Un `databricks_template_schema.json` più una cartella `template`, sintassi Go `text/template`, file `.tmpl`. Campi dello schema: `properties` (`default`, `description`, `enum`, `order`, `pattern`), `welcome_message`, `success_message`, `min_databricks_cli_version`. Si usa con `databricks bundle init <percorso-o-url>`; `--template-dir` se il file di schema non è nella radice del repo. [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)
- **Bundle in Python.** Pacchetto `databricks-bundles`, CLI 0.275.0 o superiore, sezione `python:` con `venv_path` e `resources: ['resources:load_resources']`, mutator opzionali, e `databricks bundle init pydabs`. La pagina non mostra etichette Beta, Preview o GA (stato UNVERIFIED). [Python bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python/)
- **Direct engine.** La CLI 0.279.0+ supporta `terraform` e `direct`; i nuovi bundle dalla 1.3.0 usano direct; la 1.14+ migra in automatico; la 1.20.0 ha rimosso Terraform. Si sceglie con `bundle.engine` o `DATABRICKS_BUNDLE_ENGINE` (vince la config). "Up to 40% faster", `bundle plan -o json` e `bundle deploy --plan`. I campi rimossi tornano al default della risorsa. Etichetta GA/Preview: UNVERIFIED. [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)

## Buone pratiche

- Una risorsa, un file, una casa: dividi per tipo di risorsa o dominio ed elenca la cartella in `include`. (Nostro consiglio, perché la documentazione non indica un ordine di merge.) [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- Collega le risorse con i riferimenti invece di riscrivere i nomi. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- Tieni le differenze per target in `variables`, `presets` e piccoli override di `resources`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes) [Override with target settings](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override)
- Prima di adottare una risorsa: `generate` e rivedi lo YAML, poi `bind`, poi `plan`, poi `deploy`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Usa `bundle plan` prima di ogni deploy per vedere le azioni (consiglio dell'Academy; la pagina descrive solo il comando). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Usa una CLI recente: i bundle Python richiedono la 0.275.0, direct la 0.279.0, e Terraform non c'è più dalla 1.20.0. [Python bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python/) [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)
- Metti `min_databricks_cli_version` nei template personalizzati per dare un messaggio chiaro. [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)

## Trappole comuni

- **Risorse gemelle.** La config di una risorsa esistente, deployata senza bind, ne crea una nuova. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Prefisso dev sugli schemi.** In dev mode i nomi degli schema ricevono il prefisso (i volumi no); controlla il nome reale in Catalog Explorer prima di fare query. [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
- **Lookup con nome mancante o duplicato** è un errore. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Tipo di lookup sbagliato.** Il tipo è `warehouse`, non `sql_warehouse`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Output di generate non rivisto.** `generate job` supporta solo job con notebook task. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Tutorial con Terraform.** L'engine è stato rimosso nella 1.20.0; fissa la CLI 1.19 solo se devi tenerlo. [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)
- **Pulizia.** La sezione su destroy dice che elimina in modo permanente job, pipeline, altre risorse e artifact già deployati. Non nomina schemi o volumi e non dice cosa succede alle tabelle scritte dal job (UNVERIFIED): controlla Catalog Explorer e pulisci tu. `lifecycle.prevent_destroy` può proteggere una risorsa ([Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Free Edition.** La documentazione non dice nulla su CLI e bundle (UNVERIFIED). [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 domande, risposte in fondo)

1. Qual è l'unico valore valido del `type` di una variabile?
2. Un job esiste già nel workspace e fai il deploy della config del bundle senza bind. Cosa succede?
3. Cita tre presets dal reference.
4. Da quale versione della CLI funzionano i bundle Python e quale pacchetto installi?
5. Quale release della CLI ha rimosso l'engine Terraform e quale impostazione sceglie l'engine sulle CLI più vecchie?

**Risposte.**
1. `complex`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
2. Viene creata una risorsa nuova invece di aggiornare quella esistente. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
3. Tre qualsiasi tra: `artifacts_dynamic_version`, `jobs_max_concurrent_runs`, `name_prefix`, `pipelines_development`, `tags`, `trigger_pause_status` (`source_linked_deployment` è quello deprecato). [CLI reference](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
4. Dalla 0.275.0; pacchetto `databricks-bundles`. [Python bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python/)
5. La 1.20.0; `bundle.engine` (o `DATABRICKS_BUNDLE_ENGINE`, vince la config). [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)

## Fonti ufficiali

- https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- https://docs.databricks.com/aws/en/dev-tools/bundles/reference
- https://docs.databricks.com/aws/en/dev-tools/bundles/variables
- https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes
- https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override
- https://docs.databricks.com/aws/en/dev-tools/bundles/templates
- https://docs.databricks.com/aws/en/dev-tools/bundles/python/
- https://docs.databricks.com/aws/en/dev-tools/bundles/direct
- https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
