<!-- slide title | eyebrow: 09 - DABs -->
# Il tuo primo bundle, <span class="accent">prima che il caffè si raffreddi</span>

Da una cartella di YAML a un job che gira in dev e in prod, con pochi comandi.

Note: Modulo pilota, circa 50 minuti. Personaggi: Sara, data engineer junior a DataDevilAngel (fittizia), e Gigi, lo script legacy che nessuno osa toccare. Nel lab tutto è sintetico e ogni comando CLI ha un placeholder per il profilo. Nome del prodotto: Declarative Automation Bundles, prima Databricks Asset Bundles. Continuiamo a dire DABs.

<!-- slide dark | eyebrow: Il Ritorno - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_II -->
<p class="canto-verse">O muse, o alto ingegno, or m’aiutate;<br>o mente che scrivesti ciò ch’io vidi,<br>qui si parrà la tua nobilitate.</p>

<small>Dante, Inferno II, vv. 7-9</small>

**Rifacimento:** Sei il file che ricorda ciò che a mano<br>facevo, e lo ripeti sempre uguale,<br>e prima di lanciare mostri il piano.

<small>*In breve: Il bundle è la mente che scrive ciò che Sara faceva a mano: la stessa ricetta in dev e in prod, e plan mostra il piano prima del deploy.*</small>

Rubedo, l’arrossamento: il tuo primo bundle, l’Opera messa per iscritto.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## La missione di Sara

<p class="mission">DataDevilAngel vuole il job notturno degli ordini in un secondo workspace entro venerdì. Sara lo ha costruito cliccando nella UI. Gigi, il vecchio script, gira solo sul suo portatile.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Oggi
Screenshot, copie fatte a mano, "chi ha cambiato questo job?"
</div>
<div class="card" markdown="1">
#### 🍕 Obiettivo
Job e codice in Git. Un comando per il deploy. Stessa ricetta in dev e in prod.
</div>
</div>

<div class="joke" markdown="1">
Gigi è "temporaneamente" in produzione da prima che Sara fosse assunta.
</div>

Note: Chiedi chi ha ricreato un job a mano due volte. Il bundle rende il progetto (codice e config) una cartella che puoi rivedere, versionare e rideployare. Non sistema il codice sbagliato, rende i deploy ripetibili.

<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Cos'è un bundle?

<div class="flow" markdown="1">
<span class="step">Cartella Git</span><span class="arrow">→</span><span class="step">databricks.yml</span><span class="arrow">→</span><span class="step gold">CLI deploy</span><span class="arrow">→</span><span class="step">Workspace</span>
</div>

- "Una definizione end-to-end di un progetto", scritta in YAML accanto al codice.
- La Databricks CLI lo valida, lo deploya e lo esegue.
- Prima si chiamava Databricks Asset Bundles. Il minimo dei docs è la CLI v0.218.0.

<div class="callout tip" markdown="1">
Modello mentale: Git contiene la verità, `deploy` allinea il workspace.
</div>

Note: I docs indicano v0.218.0 come minimo. In docs/FACTS.md l'ultima release vista era la v1.32.0 del 2026-12-22. Consiglia una versione recente.

<!-- slide light | eyebrow: 03 - Anatomia | src: https://docs.databricks.com/aws/en/dev-tools/bundles/settings -->
## Un file alla radice: databricks.yml

<div class="terminal" markdown="1">
lab/

├─ databricks.yml        ← il punto d'ingresso (uno solo)

├─ resources/generate_job.yml

└─ src/generate_data.py
</div>

```yaml
bundle:
  name: dabs_101_lab        # obbligatorio
include:
  - resources/*.yml         # altri YAML, uniti al principale
variables:                  # cambiano per target
  catalog: {default: workspace}
targets:                    # dove si deploya
  dev: {mode: development, default: true}
```

Altre chiavi top-level: `resources`, `workspace`, `permissions`, `artifacts`, `sync`, `scripts`, `run_as`.

Note: Un bundle ha uno e un solo databricks.yml nella radice del progetto. Nell'esempio minimo dei docs serve solo `bundle` con un name. Scorri il file del lab dall'alto in basso.

<!-- slide light | eyebrow: 04 - Anatomia | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples, https://docs.databricks.com/aws/en/jobs/run-serverless-jobs -->
## Resources: il job ha un file tutto suo

```yaml
resources:
  jobs:
    generate_data:
      name: dabs101_generate_data
      tasks:
        - task_key: generate
          spark_python_task:
            python_file: ../src/generate_data.py
          environment_key: default
      environments:
        - environment_key: default
          spec:
            environment_version: "2"
```

<div class="callout tip" markdown="1">
Task Python serverless: serve un `environment_key`, e i docs consigliano di scegliere esplicitamente la versione dell'environment.
</div>

Note: `include` carica questo file. I percorsi sono relativi al file YAML, da qui ../src. "2" è il valore dell'esempio nei docs: controlla i docs serverless per le versioni attuali prima di copiarlo in progetti veri.

<!-- slide light | eyebrow: 05 - Target | src: https://docs.databricks.com/aws/en/dev-tools/bundles/settings, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Target: stessa ricetta, due cucine

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧪 dev
`mode: development`, `default: true`. La cucina di prova di Sara.
</div>
<div class="card" markdown="1">
#### 🍕 prod
`mode: production`. Controlli più severi, un'identità e dei permessi.
</div>
</div>

- Solo un target può avere `default: true`. Si sceglie con `-t dev`; senza, `deploy` usa il default.
- I `presets` si impostano per target (`targets.<name>.presets`). Il reference della configurazione elenca anche una mappa `presets` al livello top.

Note: I target possono sovrascrivere anche variabili, workspace e resources. La regola del target di default è nella sezione deploy della pagina dei comandi CLI.

<!-- slide light | eyebrow: 06 - Modi | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Modo development vs production

| `development` | `production` |
|---|---|
| Prefisso `[dev <short_name>]` ai nomi, tag `dev` | Controlla che il branch Git coincida con il target |
| Pipeline con `development: true` | Le pipeline devono avere `development: false` |
| Mette in pausa schedule e trigger | Nessun service principal come `run_as`? Allora `run_as` e `permissions` vanno specificati |
| Run concorrenti attivi, lock di deploy disattivo | Nessun override dei cluster |

Imposti sia `mode` sia `presets`? I preset vincono sul modo, e l'impostazione di una singola resource vince sui preset.

<div class="joke" markdown="1">
Il dev mode è il tasto "assaggia prima di servire".
</div>

Note: Sono i comportamenti elencati nella pagina deployment modes. Alcuni si personalizzano con preset come name_prefix, trigger_pause_status, jobs_max_concurrent_runs. I docs consigliano i service principal per run_as; nel lab usiamo il tuo utente per semplicità.

<!-- slide light | eyebrow: 07 - Variabili | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Variabili: una manopola, molti posti

```yaml
variables:
  env_prefix: {default: dev_}
targets:
  prod:
    variables: {env_prefix: ""}   # si usa come ${var.env_prefix}sandbox_m09
```

Chi vince, dal più forte:

<div class="flow" markdown="1">
<span class="step gold">--var</span><span class="arrow">›</span><span class="step">BUNDLE_VAR_x</span><span class="arrow">›</span><span class="step">variable-overrides.json</span><span class="arrow">›</span><span class="step">variables del target</span><span class="arrow">›</span><span class="step">default</span>
</div>

Note: Le variabili si risolvono al deploy. Per le esecuzioni del job si usano i job parameters, e la pagina consiglia lo stesso metodo per deploy e run. I lookup (risolvere un oggetto per nome) esistono ma sono per il modulo 10. Il file di override è .databricks/bundle/<target>/variable-overrides.json.

<!-- slide light | eyebrow: 08 - Sostituzioni | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Sostituzioni e dove finiscono i file

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔤 Valori predefiniti
`${bundle.name}` `${bundle.target}` `${workspace.current_user.userName}` `${workspace.current_user.short_name}` `${workspace.file_path}` `${workspace.root_path}` `${resources.jobs.<name>.id}`
</div>
<div class="card" markdown="1">
#### 📁 root_path di default
<span class="mono">~/.bundle/${bundle.name}/${bundle.target}</span>
I docs lo chiamano l'identità del bundle.
</div>
</div>

<div class="callout warn" markdown="1">
Cambi il nome del bundle o il target e ottieni un deployment diverso, non un aggiornamento.
</div>

Note: Nella UI del workspace il tutorial mostra la cartella come Users > tu > .bundle > progetto > dev > files. I sorgenti stanno nella cartella files.

<!-- slide light | eyebrow: 09 - Ciclo di vita | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/direct -->
## Il ciclo di vita, in una riga

<div class="flow" markdown="1">
<span class="step">init</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step gold">deploy</span><span class="arrow">→</span><span class="step">run</span><span class="arrow">→</span><span class="step">summary</span><span class="arrow">→</span><span class="step">destroy</span>
</div>

- `plan`: mostra il piano di deploy, non cambia nulla.
- `generate`: scrive la config del bundle per un job, pipeline, dashboard, app o Genie space già esistente.
- Template di `init`: `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs`.

Note: `plan` e `generate` sono nella pagina dei comandi senza etichetta preview, nella parte letta. `--plan` e `--select` su deploy valgono solo con il direct engine. Il motore Terraform non esiste più dalla CLI 1.20.0 (secondo la pagina del direct engine), quindi i tutorial con lo stato Terraform sono superati.

<!-- slide dark | eyebrow: 10 - Guardalo in azione 1 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: prima validate

<div class="terminal" markdown="1">
$ cd modules/09-dabs-101/lab

$ databricks bundle validate -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
Name: dabs_101_lab · Target: dev · ...

*Validation OK!*   (il testo varia con la versione della CLI)
</div>
{: .fragment }

<div class="joke" markdown="1">
Meglio un check rosso alle 15 che un alert rosso alle 3 di notte.
</div>
{: .fragment }

Note: validate controlla che la configurazione sia sintatticamente corretta e avvisa delle proprietà non presenti nello schema. Lancia una volta `bundle init` dal vivo per mostrare le domande del template, poi passa alla cartella del lab. Clicca i fragment.

<!-- slide dark | eyebrow: 11 - Guardalo in azione 2 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/jobs-tutorial -->
## Live: deploy e run in dev

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run generate_data -t dev --profile <your-profile>

Run URL: https://&lt;workspace&gt;/...   (il job si chiama [dev &lt;tu&gt;] dabs101_generate_data)
</div>
{: .fragment }

<div class="terminal" markdown="1">
log del task: Wrote 1000 synthetic rows to &lt;catalog&gt;.dev_sandbox_m09.orders
</div>
{: .fragment }

Note: Il tutorial dice di copiare il Run URL stampato dalla CLI; non affermiamo che la CLI mostri l'output del task, quindi apri la run nel workspace per il log. Catalog diverso da main? Aggiungi --var="catalog=<your-catalog>" a ogni comando. L'output è illustrativo, non catturato da una run reale.

<!-- slide dark | eyebrow: 12 - Guardalo in azione 3 | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: prod, poi pulizia

<div class="terminal" markdown="1">
$ databricks bundle deploy -t prod --profile <your-profile>

$ databricks bundle run generate_data -t prod --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle destroy -t prod --profile <your-profile>

(chiede conferma; --auto-approve la salta)
</div>
{: .fragment }

- Prod: niente prefisso `[dev ...]`, schema `sandbox_m09`, 5000 righe.
- `destroy` elimina in modo permanente job, pipeline, altre risorse e artifact già deployati. Le tabelle le pulisci tu (i docs non dicono altro).
{: .fragment }

Note: Senza service principal, la production mode valida run_as e permissions, per questo il lab li dichiara. Esegui destroy anche per dev. Elimina i due schema a mano in SQL (passo 12 del README).

<!-- slide light | eyebrow: 13 - Trappole | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🎯 Target sbagliato
Ha dimenticato `-t` e ha deployato sul default. Ora guarda `summary` prima di `destroy`.
</div>
<div class="card" markdown="1">
#### 🔀 Variabili diverse
Deploy e run con metodi diversi. Usa lo stesso per entrambi.
</div>
<div class="card" markdown="1">
#### 🏷️ Bundle rinominato
Nuovo nome o target significa nuovo deployment con un nuovo percorso.
</div>
<div class="card" markdown="1">
#### 🔑 Secret nello YAML
Host e token stanno fuori da Git: usa `--profile`.
</div>
</div>

<div class="callout danger" markdown="1">
Le modifiche a mano dalla UI sono un'abitudine da evitare: la verità è lo YAML, quindi cambia lì. (Consiglio nostro, non una garanzia dei docs.)
</div>

<div class="joke" markdown="1">
Morale: l'inferno è caldo, il target prod di più.
</div>

Note: Tre card corrispondono a comportamenti documentati: regola del target di default, gestione delle variabili, identità root_path. La card sui segreti è una regola dell'Academy, non dei docs (la pagina settings consiglia la mappa `host` per la portabilità). I tutorial vecchi dicono ancora Databricks Asset Bundles e Terraform.

<!-- slide dark | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Mini quiz

1. Un flag `--var` e un valore `variables` del target sono in disaccordo. Chi vince?
2. Quale modo mette in pausa schedule e trigger?
3. Dove si possono impostare i `presets`?

Note: Risposte nella slide dopo. Lascia discutere un minuto.

<!-- slide light | eyebrow: 15 - Risposte | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/settings, https://docs.databricks.com/aws/en/dev-tools/bundles/reference -->
## Risposte

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
Il flag `--var`: è il primo nella precedenza.
</div>
<div class="card" markdown="1">
#### 2
`development`.
</div>
<div class="card" markdown="1">
#### 3
Per target (`targets.<name>.presets`); il reference elenca anche `presets` al livello top.
</div>
</div>

Altre cinque domande sono nella pagina di teoria.

Note: La pagina di teoria ha il quiz completo da 5 domande con risposte.

<!-- slide dark | eyebrow: 16 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Costruttore di Bundle
- Sai leggere un `databricks.yml` e nominarne le parti principali.
- Sai deployare, eseguire e distruggere un piccolo job su un target dev e uno prod.
- Sai gestire le differenze tra target con le variabili.
- Dopo: README del lab, pagina di teoria, poi modulo 10 (resources, preset) e 11 (CI/CD). Gigi ti manda i saluti.
</div>

Note: Stessi outcome di module.yml. Indica la cartella del lab e la pagina di teoria.
