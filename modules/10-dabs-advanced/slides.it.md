<!-- slide title | eyebrow: 10 - DABs avanzato -->
# Un bundle, <span class="accent">tante risorse</span>

Schema, volume e job in una cartella, più gli strumenti per adottare ciò che esiste già.

Note: Circa 60 minuti. Personaggi: Sara, data engineer junior a DataDevilAngel (fittizia), e Gigi, lo script legacy. Si appoggia al modulo 09. Nel lab tutto è sintetico e ogni comando CLI ha un placeholder per il profilo. Nome del prodotto: Declarative Automation Bundles, prima Databricks Asset Bundles. I fatti sono stati letti dalla documentazione live il 2026-12-22; in sources.yml trovi tutto ciò che è marcato UNVERIFIED.

<!-- slide dark | eyebrow: Il Ritorno - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_XXXIII -->
<p class="canto-verse">Nel suo profondo vidi che s’interna,<br>legato con amore in un volume,<br>ciò che per l’universo si squaderna:</p>

<small>Dante, Paradiso XXXIII, vv. 85-87</small>

**Rifacimento:** Un bundle lega schema, job, volume;<br>i nomi, l’uno all’altro, son rimandi;<br>il job già nato adotti: è buon costume.

<small>*In breve: Un bundle lega schema, job e volume; le risorse si richiamano per nome; il job che esiste già si adotta, non si duplica.*</small>

Rubedo, l’arrossamento: DABs avanzato, un bundle con tante risorse.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## La missione di Sara

<p class="mission">Il progetto ordini ora ha bisogno di uno schema, di un volume di landing e di un job in due passi. Peggio: il vecchio job di Sara esiste già nel workspace. Se fa il deploy alla leggera, ottiene dei gemelli.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Oggi
Uno schema fatto a mano, un job fatto a mano, un volume che nessuno ricorda di aver creato.
</div>
<div class="card" markdown="1">
#### 😇 Obiettivo
Tutto in un bundle, in piccoli file, con il job esistente adottato e non copiato.
</div>
</div>

<div class="joke" markdown="1">
Due job identici non sono ridondanza. Sono una lite di famiglia alle 3 di notte.
</div>

Note: Chiedi chi ha mai trovato due job con lo stesso nome. Il modulo ha due metà: come descrivere bene molte risorse, e come portare sotto gestione quelle esistenti.

<!-- slide light | eyebrow: 02 - Tipi di risorsa | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Tanti tipi di risorsa, un solo `resources`

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ⚙️ Calcolo e lavoro
`jobs`, `pipelines`, `clusters`, `sql_warehouses`
</div>
<div class="card" markdown="1">
#### 🗄️ Unity Catalog
`schemas`, `volumes`, `catalogs`, `registered_models`
</div>
<div class="card" markdown="1">
#### 📊 App e AI/BI
`dashboards`, `apps`, `genie_spaces`
</div>
</div>

- La tabella della documentazione elenca 44 tipi di risorsa, e le chiavi YAML sono al plurale.
- Alcuni campi hanno etichette Beta o Preview. Leggi l'etichetta del campo che usi.
- `databricks bundle validate` avvisa se trova proprietà di risorsa sconosciute.

Note: Il numero va detto come "la tabella di oggi": cambia. I nomi sopra sono chiavi YAML (la tabella usa nomi singolari). La documentazione elenca genie_agents accanto a genie_spaces: controlla quale prima di scrivere un lab su Genie. Per dashboard, app e Genie non si afferma nessuna etichetta.

<!-- slide light | eyebrow: 03 - Schema, volume, job | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Le risorse possono puntarsi a vicenda

```yaml
resources:
  schemas:
    orders_schema:
      name: ${var.schema_name}
      catalog_name: ${var.catalog}
  volumes:
    landing:
      name: landing
      catalog_name: ${var.catalog}
      schema_name: ${resources.schemas.orders_schema.name}
```

<div class="flow" markdown="1">
<span class="step">schema</span><span class="arrow">→</span><span class="step">volume</span><span class="arrow">→</span><span class="step gold">il job scrive file</span>
</div>

<div class="callout tip" markdown="1">
Forma: `${resources.<tipo>.<chiave>.<campo>}`. Se riscrivi un nome a mano, prima o poi si sfasa.
</div>

Note: I nomi delle proprietà di schema e volume sono nelle sezioni schema e volume della pagina resources; quali siano obbligatorie viene dal JSON schema della CLI (qui v1.14.0), non da quella pagina. Entrambi accettano anche grants. Nel lab ogni risorsa sta in un file sotto resources/ e `include` le raccoglie.

<!-- slide light | eyebrow: 04 - Variabili | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Variabili complex e lookup

```yaml
variables:
  env_spec:
    type: complex          # l'unico valore valido di type
    default: {environment_version: "2"}
  my_warehouse:
    lookup:
      warehouse: "Shared Halo Warehouse"   # nome in id
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧱 Complex
Un intero mapping in una variabile. Si usa come `${var.env_spec}`.
</div>
<div class="card" markdown="1">
#### 🔎 Lookup
Dai un nome, ottieni l'id al momento del deploy. Nome mancante o duplicato è un errore.
</div>
</div>

Note: Tipi di oggetto per il lookup nella documentazione: alert, cluster_policy, cluster, dashboard, instance_pool, job, metastore, notification_destination, pipeline, query, service_principal, warehouse. Attenzione: `warehouse`, non `sql_warehouse`. Le variabili sono valori di deploy. La precedenza del modulo 09 vale ancora: --var, BUNDLE_VAR_, variable-overrides.json, variabili del target, default. Il nome nel lookup è inventato per la slide; il lab non usa un lookup perché richiede un oggetto esistente.

<!-- slide light | eyebrow: 05 - Include e override | src: https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## File piccoli dentro, ritocchi per target sopra

<div class="terminal" markdown="1">
lab/

├─ databricks.yml            ← include: resources/*.yml

├─ resources/schema.yml

├─ resources/volume.yml

└─ resources/job.yml
</div>

```yaml
targets:
  prod:
    resources:
      jobs:
        orders_pipeline:
          tasks:
            - task_key: generate    # stessa chiave = stesso task
              timeout_seconds: 900
```

Unione per chiave: task con `task_key`, job cluster con `job_cluster_key`, cluster di pipeline con `label`. In caso di conflitto vince il target.

Note: I glob di include sono relativi al file che li dichiara, e tutto tranne databricks.yml va elencato in include. La documentazione non indica un ordine di merge tra più file inclusi, quindi non lo insegniamo: tieni ogni risorsa in un solo file. Per le altre liste (libraries, permissions) la pagina sugli override non riporta una regola di merge.

<!-- slide light | eyebrow: 06 - Modi e presets | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Presets: rifinire il mode

```yaml
targets:
  dev:
    mode: development
    presets:
      jobs_max_concurrent_runs: 1
      tags: {team: datadevilangel}
```

| Preset | Cosa imposta |
|---|---|
| `name_prefix` | prefisso dei nomi delle risorse |
| `jobs_max_concurrent_runs` | massimo di run concorrenti |
| `trigger_pause_status` | `PAUSED` o `UNPAUSED` |
| `pipelines_development` | flag development delle pipeline |
| `tags` | tag (job, esperimenti; non gli schema) |

<div class="callout tip" markdown="1">
Ordine di forza: impostazione della risorsa, poi preset, poi default del mode.
</div>

Note: Nel reference ci sono anche artifacts_dynamic_version e source_linked_deployment (deprecato, usa workspace.sync_mode). In development mode trigger_pause_status è sempre PAUSED. In dev mode il prefisso dei nomi arriva anche ai nomi degli schema Unity Catalog; experimental.skip_name_prefix_for_schema (CLI 0.255.0) lo disattiva. Negli esempi i presets sono sotto un target; il reference elenca anche `presets` al livello top. La pagina resources dice che in dev mode i volumi non ricevono il prefisso.

<!-- slide light | eyebrow: 07 - Adottare l'esistente | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Adotta, non duplicare: generate, poi bind

<div class="flow" markdown="1">
<span class="step">generate job</span><span class="arrow">→</span><span class="step">rivedi lo YAML</span><span class="arrow">→</span><span class="step gold">deployment bind</span><span class="arrow">→</span><span class="step">deploy</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle generate job --existing-job-id 123456 --profile <your-profile>

$ databricks bundle deployment bind orders_pipeline 123456 -t dev --profile <your-profile>
</div>

- `generate` scrive lo YAML (e i notebook) di un job esistente. Sono supportati solo i job con notebook task. Esiste anche per pipeline, dashboard, app e Genie space.
- La config di una risorsa esistente, deployata senza bind, crea una risorsa nuova.

Note: `generate job --bind` fa entrambe le cose in un passo. ID per il bind: job numerico, pipeline UUID, schema catalog.schema, volume catalog.schema.volume. La documentazione dice che il bind è supportato per tutti i tipi di risorsa. `unbind KEY` lo annulla. I docs dicono di usare bind con il flag del target. 123456 è un id inventato. Non eseguito nel lab (serve un job fatto a mano).

<!-- slide light | eyebrow: 08 - Template | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
## Il tuo template per il prossimo bundle

<div class="terminal" markdown="1">
my_template/

├─ databricks_template_schema.json   ← le domande

└─ template/

&nbsp;&nbsp;&nbsp;└─ {{.project_name}}/databricks.yml.tmpl
</div>

```json
{"properties": {"project_name": {"type": "string",
   "default": "angel_bundle", "order": 1}}}
```

- I file usano la sintassi Go `text/template`, per esempio `{{.project_name}}`.
- Uso: `databricks bundle init <percorso-o-url-git>`; `--template-dir` se il file di schema non è nella radice del repo.

<div class="joke" markdown="1">
Un template è una pergamena sacra. Qualcuno però deve leggerla ad alta voce.
</div>

Note: Template predefiniti: default-minimal, default-python (richiede uv), default-scala, default-sql, dbt-sql, mlops-stacks, pydabs. Il file di schema supporta anche welcome_message, success_message, enum, pattern, min_databricks_cli_version e helper come {{user_name}}. Nel nostro ambiente `bundle init` ha chiesto l'autenticazione al workspace, quindi il template del lab non è stato eseguito.

<!-- slide light | eyebrow: 09 - Bundle in Python | src: https://docs.databricks.com/aws/en/dev-tools/bundles/python/ -->
## Bundle in Python: risorse come codice

```yaml
python:
  venv_path: .venv
  resources:
    - 'resources:load_resources'
```

```python
def load_resources(bundle: Bundle) -> Resources:
    return load_resources_from_current_package_module()
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📦 Requisiti
Pacchetto `databricks-bundles` e CLI 0.275.0 o superiore.
</div>
<div class="card" markdown="1">
#### 🧪 Per iniziare
`databricks bundle init pydabs`
</div>
</div>

Note: La pagina non mostra etichette Beta, Preview o GA, quindi non ne affermiamo una. Casi d'uso nella pagina: creare risorse in un ciclo e mutator che modificano le risorse prima del deploy (un errore in un mutator interrompe il deploy). La documentazione di riferimento è linkata da quella pagina. Non eseguito nel lab.

<!-- slide light | eyebrow: 10 - Direct engine | src: https://docs.databricks.com/aws/en/dev-tools/bundles/direct -->
## Il direct deployment engine

<div class="flow" markdown="1">
<span class="step">0.279.0+</span><span class="arrow">→</span><span class="step">1.3.0+ nuovi bundle</span><span class="arrow">→</span><span class="step">1.14+ auto-migrazione</span><span class="arrow">→</span><span class="step gold">1.20.0 niente Terraform</span>
</div>

- La documentazione dichiara "up to 40% faster" e aggiunge `bundle plan -o json` con `bundle deploy --plan`.
- Selezione: `bundle.engine: direct` oppure `DATABRICKS_BUNDLE_ENGINE`. La config vince sulla variabile d'ambiente.
- Per un vecchio bundle: `databricks bundle deployment migrate` (facoltativo dalla 1.14, il deploy migra da solo), poi controlla con `bundle plan`.

<div class="callout warn" markdown="1">
I vecchi tutorial parlano di stato Terraform. Sulle CLI attuali non c'è più.
</div>

Note: Con direct, i campi rimossi tornano al default della risorsa, mentre Terraform teneva il vecchio valore. Fissa la CLI 1.19 solo se devi tenere Terraform. Se la documentazione chiama direct GA o Preview: la pagina non lo dice, quindi non lo diciamo.

<!-- slide dark | eyebrow: 11 - Guardalo in azione 1 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: validate, plan, deploy

<div class="terminal" markdown="1">
$ cd modules/10-dabs-advanced/lab

$ databricks bundle validate -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle plan -t dev --profile <your-profile>

create jobs.orders_pipeline  (e schemas, volumes)
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>
</div>
{: .fragment }

Note: Il formato dell'output di plan nella documentazione è `create jobs.my_bundle_job`; le righe esatte per schema e volume possono cambiare con la versione della CLI. Output illustrativo, non catturato da un'esecuzione reale. Aggiungi --var="catalog=<your-catalog>" se il tuo catalog non è main.

<!-- slide dark | eyebrow: 12 - Guardalo in azione 2 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: run, guarda, pulisci

<div class="terminal" markdown="1">
$ databricks bundle run orders_pipeline -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle summary -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle destroy -t dev --profile <your-profile>
</div>
{: .fragment }

- Due task in ordine: generate (CSV nel volume e una tabella), poi summarise.
- Controlla in Catalog Explorer quale nome di schema è stato davvero creato.
{: .fragment }

Note: La regola del prefisso in dev mode tocca i nomi degli schema, quindi guarda il nome reale prima di fare query. I docs di destroy dicono che vengono eliminati job, pipeline, altre risorse e artifact; non nominano schemi o volumi né dicono cosa succede alle tabelle scritte dal job: controlla Catalog Explorer ed elimina tu lo schema del lab se resta (README del lab).

<!-- slide light | eyebrow: 13 - Trappole | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/reference, https://docs.databricks.com/aws/en/dev-tools/bundles/direct -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 👯 Job gemello
Deploy della config di un job esistente senza bind. È comparso un job nuovo accanto al vecchio.
</div>
<div class="card" markdown="1">
#### 🏷️ Schema con prefisso
Il dev mode prefissa anche i nomi degli schema. Un nome scritto a mano puntava nel vuoto.
</div>
<div class="card" markdown="1">
#### 🗂️ Due file, un job
La stessa risorsa in due file inclusi. Chi vince non è documentato: una sola casa per risorsa.
</div>
<div class="card" markdown="1">
#### 📜 Vecchio tutorial
Diceva Terraform. La CLI è andata oltre.
</div>
</div>

<div class="callout danger" markdown="1">
Prima di `destroy`: lancia `summary` e leggi il nome del target ad alta voce. (Una nostra abitudine, non una regola documentata.)
</div>

<div class="joke" markdown="1">
Morale: prima il bind, poi il deploy, mai le scuse.
</div>

Note: Collegamento ai documenti: l'avviso sulle risorse gemelle è nella pagina dei comandi bundle; il prefisso sugli schema è la voce skip_name_prefix_for_schema; i fatti sull'engine sono nella pagina direct. Il punto sull'ordine di merge è un vuoto della documentazione, non un comportamento documentato.

<!-- slide dark | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Mini quiz

1. Qual è l'unico valore valido del `type` di una variabile?
2. Quale comando collega una risorsa del bundle a una risorsa esistente nel workspace?
3. Due task, uno top-level e uno in un target, hanno lo stesso `task_key`. Cosa succede in caso di conflitto?

Note: Risposte nella slide successiva. Altre cinque domande sono nella pagina di teoria.

<!-- slide light | eyebrow: 15 - Risposte | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-override -->
## Risposte

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`complex`.
</div>
<div class="card" markdown="1">
#### 2
`databricks bundle deployment bind KEY RESOURCE_ID`.
</div>
<div class="card" markdown="1">
#### 3
Vengono uniti in un solo task, e vince il valore del target.
</div>
</div>

Note: Il quiz completo con le risposte è nella pagina di teoria.

<!-- slide dark | eyebrow: 16 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Architetto di Bundle
- Sai dichiarare uno schema, un volume e un job in file separati e collegarli per riferimento.
- Sai adottare un job esistente con generate e bind, e dire quale valore vince.
- Sai spiegare template, bundle in Python e direct engine, con i requisiti documentati.
- Prossimo: README del lab e pagina di teoria, poi il modulo 11 (CI/CD). Gigi è stato legato, volentieri.
</div>

Note: Stessi risultati di module.yml. Indirizza verso la cartella del lab e la pagina di teoria.
