# Riepilogo teorico: DABs 101

Le Declarative Automation Bundles (DABs, prima Databricks Asset Bundles) descrivono un progetto come file e lasciano alla Databricks CLI il deploy.
Ogni affermazione ha il link alla pagina ufficiale da cui viene. Verificato il 2026-12-22. Rivisto in modo indipendente il 2026-12-22 (vedi REVIEW.md); il lab non è stato eseguito su un workspace.

## Concetti chiave

- **Bundle.** "Una definizione end-to-end di un progetto"; i metadati sono YAML e la CLI li valida, deploya ed esegue. Il minimo documentato è la CLI v0.218.0. [Intro bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/)
- **databricks.yml.** Uno solo per bundle, nella radice del progetto. Il mapping `bundle` con `name` è obbligatorio. Chiavi top-level: `include`, `variables`, `workspace`, `permissions`, `resources`, `targets`, `artifacts`, `sync`, `scripts`. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- **include.** Lista di percorsi o glob di altri file YAML da unire. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- **Target.** Contesti di deploy con nome (per esempio dev e prod); solo uno può essere `default: true`; `mode` e `presets` si impostano per target. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- **Deployment mode.** `development` aggiunge ai nomi il prefisso `[dev ${workspace.current_user.short_name}]`, mette un tag a job e pipeline, mette in pausa schedule e trigger, abilita i run concorrenti e disattiva il lock di deploy. `production` verifica che le pipeline siano `development: false`, controlla il branch Git se il target ne indica uno, vieta l'override dei cluster e, a meno che `run_as` sia un service principal, verifica che `run_as` e `permissions` siano specificati. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Preset.** Si impostano sotto un target (`targets.<name>.presets`; il [reference della configurazione](https://docs.databricks.com/aws/en/dev-tools/bundles/reference) elenca anche una mappa `presets` top-level), per esempio `name_prefix`, `pipelines_development`, `trigger_pause_status`, `jobs_max_concurrent_runs`, `tags`. La pagina non dà l'elenco completo. I preset prevalgono sui default del mode; le impostazioni della singola resource prevalgono sui preset. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Variabili.** Definite in `variables` (`description`, `default`, `type`, `lookup`), usate come `${var.<name>}`; sono stringhe salvo dichiarazione `complex`. [Variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Precedenza** (dalla più forte): `--var`, variabile d'ambiente `BUNDLE_VAR_<name>`, `.databricks/bundle/<target>/variable-overrides.json`, `variables` del target, `default` top-level. [Variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Sostituzioni** come `${bundle.name}`, `${bundle.target}`, `${workspace.current_user.userName}`, `${workspace.file_path}`, `${workspace.root_path}`, `${resources.jobs.<name>.id}`. [Variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- **Dove finiscono i file.** `root_path` identifica il bundle e di default è `~/.bundle/${bundle.name}/${bundle.target}`. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) Il tutorial mostra i sorgenti in una cartella `files` sotto quel percorso nella UI. [Tutorial job](https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial)
- **Comandi.** `init`, `validate`, `plan`, `deploy`, `run`, `summary`, `destroy`, `generate` (app, dashboard, genie-space, job, pipeline), `open`, `sync`, `schema`. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Template per `init`:** `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs`. [Template](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)
- **Task Python serverless.** L'esempio dei docs usa `environment_key` nel task e una lista `environments` nel job con `spec.environment_version: '2'`; `environment_key` è richiesto per i task Python script su serverless. [Esempi di resource](https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples) La pagina serverless consiglia di scegliere esplicitamente la versione. [Job serverless](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)

## Buone pratiche

- Passa sempre il target (`-t dev`). Senza, `deploy` usa il target di default. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Esegui `validate` prima di `deploy`, e `plan` per l'anteprima (consiglio dell'Academy; la pagina descrive solo cosa fa ogni comando). [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Tieni un solo insieme di resources e sposta le differenze nelle `variables` dei target. [Variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- In produzione preferisci un service principal per `run_as`; i controlli del production mode richiedono `run_as` e `permissions`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- Usa lo stesso metodo (`--var`, variabile d'ambiente, file) per `deploy` e `run`. [Variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- Nessun host, token o profilo nello YAML di un repo pubblico: passa `--profile <your-profile>` dalla CLI. (Regola dell'Academy, vedi `docs/VERIFICATION.md` nel repo.)
- `--auto-approve` solo in script di cui ti fidi; di default `destroy` chiede conferma. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Preferisci release recenti della CLI: i docs dicono che il motore Terraform non esiste più dalla CLI 1.20.0 e che il direct engine è il default. [Direct engine](https://docs.databricks.com/aws/en/dev-tools/bundles/direct)

## Trappole comuni

- **Cambiare nome o target = nuovo deployment**, perché `root_path` (costruito con entrambi) è l'identità del bundle. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Il production mode valida prima del deploy:** il branch Git deve coincidere con `git: branch` del target, se indicato (override con `--force`), e, a meno che `run_as` sia un service principal, `run_as` e `permissions` devono essere specificati. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Il dev mode mette in pausa gli schedule.** Un job che "non parte mai" in dev può essere solo in pausa. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **Parametri sbagliati a `run`** danno errore se il job non ne ha, o se usa parametri di task. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **`destroy` e i dati.** I docs dicono che destroy elimina in modo permanente job, pipeline, altre risorse e artifact già deployati e non è annullabile; non dicono cosa succede alle tabelle create dal job (NON VERIFICATO), quindi puliscile tu. [Work tasks](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks)
- **Free Edition.** I docs non dicono nulla su CLI e bundle lì (NON VERIFICATO). [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- **Tutorial vecchi** dicono ancora Databricks Asset Bundles e stato Terraform. [Intro bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/)

## Quiz (5 domande, risposte in fondo)

1. Imposti `schema` a `a` nel `default` top-level, a `b` nelle `variables` del target, e lanci con `BUNDLE_VAR_schema=c`. Nessun `--var`. Quale valore viene usato?
2. Cita due cose che il mode `development` fa a un job deployato.
3. Dove si possono impostare i `presets` in `databricks.yml`?
4. Rinomini il `name` del bundle e rifai il deploy sullo stesso target. Cosa succede?
5. Quale comando mostra cosa farebbe un deploy senza cambiare nulla?

**Risposte.**
1. `c`: la variabile d'ambiente batte le variabili del target e il default. [Variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
2. Due a scelta tra: prefisso `[dev <short_name>]` al nome, tag `dev`, pausa di schedule e trigger, run concorrenti abilitati. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
3. Per target (`targets.<name>.presets`), come nei lab; il reference della configurazione elenca anche una mappa `presets` top-level. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings) [Reference della configurazione](https://docs.databricks.com/aws/en/dev-tools/bundles/reference)
4. Il deploy va in un `root_path` diverso, quindi è un nuovo deployment accanto al vecchio. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
5. `databricks bundle plan`. [Comandi bundle](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Fonti ufficiali

- https://docs.databricks.com/aws/en/dev-tools/bundles/
- https://docs.databricks.com/aws/en/dev-tools/bundles/settings
- https://docs.databricks.com/aws/en/dev-tools/bundles/reference
- https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes
- https://docs.databricks.com/aws/en/dev-tools/bundles/variables
- https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples
- https://docs.databricks.com/aws/en/dev-tools/bundles/templates
- https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial
- https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks
- https://docs.databricks.com/aws/en/dev-tools/bundles/direct
- https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
- https://docs.databricks.com/aws/en/jobs/run-serverless-jobs
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
