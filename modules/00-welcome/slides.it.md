<!-- slide title | eyebrow: 00 - Benvenuto -->
# Il tuo primo bundle, prima che il <span class="accent">caffè si freddi</span>

Registrati, installa la CLI, fai login con OAuth, fai il deploy di un hello job. Circa 45 minuti.

Note: A chi serve: data e AI engineer che vogliono arrivare da zero al deploy di pipeline vere, e di prodotti dati e AI, con i bundle. Oggi è il giorno del setup.

<!-- slide dark | eyebrow: Prologo - Canto 1 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_I -->
<p class="canto-verse">Nel mezzo del cammin di nostra vita<br>mi ritrovai per una selva oscura,<br>ché la diritta via era smarrita.</p>

<small>Dante, Inferno I, vv. 1-3</small>

**Rifacimento:** Tra login e profili, selva oscura;<br>poi validate, deploy: il job di prova;<br>e con destroy, pulita è la radura.

<small>*In breve: Dalla selva di login e profili alla radura: validate, deploy e destroy su un job di prova.*</small>

Prima materia: setup, workspace, CLI e profili.

<!-- slide light | eyebrow: 01 - Come funziona | src: https://docs.databricks.com/aws/en/getting-started/, https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Come funziona l'Academy

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Slide
Un'idea per slide, scenari reali.
</div>
<div class="card" markdown="1">
#### Teoria
Best practice, trappole, quiz da 5 domande.
</div>
<div class="card" markdown="1">
#### Lab
Un piccolo bundle da deployare tu. Solo dati sintetici.
</div>
</div>

- I moduli sono pezzi indipendenti. Scegli un percorso o salta dentro.
- Ogni fatto rimanda alla documentazione ufficiale. Se la doc tace, lo diciamo.

Note: I contenuti di altri, compresi i notebook scritti da AI, sono ipotesi. La doc letta dal vivo è il riferimento.

<!-- slide dark | eyebrow: 02 - Missione | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## La missione di Sara

<p class="mission">Sara è la nuova junior data engineer di DataDevilAngel. Il suo lead dice: "Fai il deploy di un job, così vedo che il tuo setup funziona." Entro pranzo. Senza cliccare nella UI.</p>

<div class="flow" markdown="1">
<span class="step">Workspace</span><span class="arrow">→</span><span class="step">CLI</span><span class="arrow">→</span><span class="step">Login</span><span class="arrow">→</span><span class="step gold">Hello job</span>
</div>

<div class="joke" markdown="1">
Obiettivo del primo giorno: consegnare qualcosa di piccolo. Anche gli angeli partono da un hello world.
</div>

Note: Aggancio. Chiedi: chi ha ricreato a mano un job in due ambienti? Un bundle è una cartella di file che descrive il job: stessi file, stesso risultato in dev e prod.

<!-- slide light | eyebrow: 03 - Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Databricks Free Edition

- Una versione gratuita di Databricks per studenti, docenti e hobbisti.
- Ha sostituito Community Edition, chiusa nel 2025.
- Solo compute serverless. Le configurazioni di compute personalizzate non sono supportate.
- Va bene per imparare. Non per lavoro per clienti.

<div class="callout tip" markdown="1">
Puoi usare anche un workspace dell'azienda. I passi della CLI sono nelle pagine install e authentication della doc.
</div>

Note: Free Edition è il percorso di default per chi non ha un workspace aziendale.

<!-- slide light | eyebrow: 04 - Limiti Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition-limitations, https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition -->
## Leggi le note piccole una volta

| Tema | Cosa dice la doc |
|---|---|
| Uso | Solo non commerciale |
| Dati | "Databricks reserves the right to train on your data" |
| Job | Max 5 task di job in parallelo per account |
| SQL | Un solo SQL warehouse, 2X-Small |
| Quota | Oltre la quota: compute spento per il resto del giorno, dati conservati |
| Inattività | Gli account inattivi possono essere eliminati |

<div class="callout warn" markdown="1">
Per questo l'Academy usa solo dati sintetici. Non caricare mai dati veri.
</div>

Note: La doc non dà un numero per la quota giornaliera. Non inventarlo.

<!-- slide light | eyebrow: 05 - Registrazione | src: https://docs.databricks.com/aws/en/getting-started/free-edition, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Registrati in tre passi

1. Apri la pagina di signup di Free Edition, linkata dalla pagina della doc.
2. Scegli come accedere: codice monouso via email, Google o Microsoft.
3. Databricks crea per te un nuovo workspace.

Poi apri il workspace nel browser e copia il suo **URL** (host). Ti serve per la CLI.

<div class="callout tip" markdown="1">
Parti dalla pagina della doc, non da un annuncio. Controlla che nella barra ci sia databricks.com.
</div>

Note: L'URL del signup cambia nel tempo, quindi linkiamo la pagina della doc, che linka il form.

<!-- slide light | eyebrow: 06 - Installa la CLI | src: https://docs.databricks.com/aws/en/dev-tools/cli/install, https://docs.databricks.com/aws/en/dev-tools/bundles/, https://github.com/databricks/cli/releases -->
## Installa la Databricks CLI

| Sistema | Comando |
|---|---|
| Windows | `winget install Databricks.DatabricksCLI` |
| macOS | `brew tap databricks/tap`, `brew trust databricks/tap`, poi `brew install databricks` |
| Linux / WSL | `curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh \| sh` |

Riavvia il terminale, poi controlla:

```
databricks -v
```


<div class="callout warn" markdown="1">
Doc: installazione "version 0.205 or above", bundle "v0.218.0 or above". La CLI è sulla linea 1.x e le release sono frequenti: non scrivere mai una versione fissa. Alcune pagine mostrano vecchi numeri: se manca un comando, aggiorna.
</div>

Note: Da Homebrew 6.0.0 serve anche `brew trust databricks/tap`, secondo la doc. Chocolatey esiste ma è marcato Experimental. La pagina di install dice che al primo login può proporre di installare strumenti AI per coding agent; si può disattivare, vedi la pagina.

<!-- slide light | eyebrow: 07 - Autenticazione | src: https://docs.databricks.com/aws/en/dev-tools/auth/, https://docs.databricks.com/aws/en/dev-tools/cli/authentication -->
## Login con OAuth, non con token

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### OAuth U2M
Tu, nel browser. Quello che usiamo oggi.
</div>
<div class="card" markdown="1">
#### OAuth M2M
Service principal. Modulo 11.
</div>
<div class="card" markdown="1">
#### PAT (legacy)
La doc consiglia OAuth al suo posto.
</div>
</div>

Note: Free Edition non ha account console, quindi il setup di service principal non lo promettiamo lì.

<!-- slide light | eyebrow: 08 - Primo login | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles -->
## Primo login, con un profilo con nome

```
databricks auth login --host <workspace-url> --profile <your-profile>
```

- La CLI ti guida in un login dal browser.
- Salva un **profilo** in `.databrickscfg` nella tua home: solo host e nome. Di default (CLI 1.0.0 e successive) il token va nell'archivio sicuro del sistema operativo.
- I token OAuth scadono dopo un'ora. Rifai il login quando richiesto.

<div class="callout warn" markdown="1">
Non aprire, incollare né committare quel file. Questo corso non lo legge mai.
</div>

Note: La doc dice che puoi accettare il nome proposto o scriverne uno tuo.

<!-- slide light | eyebrow: 09 - Profili | src: https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles, https://docs.databricks.com/aws/en/dev-tools/auth/env-vars -->
## Profili: un nome per workspace

<div class="terminal" markdown="1">
$ databricks auth profiles

$ databricks bundle validate --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏷️ Nessun profilo
La CLI usa `DEFAULT`.
</div>
<div class="card" markdown="1">
#### 🎯 Scegline uno
`--profile` per comando, o `DATABRICKS_CONFIG_PROFILE`.
</div>
</div>

<div class="joke" markdown="1">
Abitudine: scrivi sempre `--profile`. Il te di domani ringrazia.
</div>

Note: La doc non dice la precedenza tra --profile e la variabile d'ambiente. Non insegnarne una.

<!-- slide light | eyebrow: 10 - Bundle in 60 secondi | src: https://docs.databricks.com/aws/en/dev-tools/bundles/, https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks -->
## Un bundle in 60 secondi

<div class="flow" markdown="1">
<span class="step">init</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step gold">deploy</span><span class="arrow">→</span><span class="step">run</span><span class="arrow">→</span><span class="step">destroy</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📄 Un file
Un solo `databricks.yml` alla radice, altri YAML con `include`.
</div>
<div class="card" markdown="1">
#### 🧱 Template
`databricks bundle init` mostra i template di default.
</div>
</div>

Note: Il modulo 09 va a fondo. Oggi servono solo i verbi.

<!-- slide light | eyebrow: 11 - Template | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
## Template per `bundle init`

| Template | Cosa ottieni |
|---|---|
| `default-minimal` | Bundle vuoto, senza codice di esempio |
| `default-python` | Job e pipeline ETL, richiede uv |
| `default-sql` | Job che esegue SQL su un warehouse |
| `pydabs` | default-python, configurato in Python |

La doc non elenca le domande di questi template. Leggile a schermo e rispondi.

Note: Ce ne sono altri (default-scala, dbt-sql, mlops-stacks). Prova default-minimal in una cartella di prova, poi passa alla cartella del lab.

<!-- slide dark | eyebrow: 12 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/settings, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Live: il bundle hello

```yaml
bundle:
  name: hello_academy
include:
  - resources/*.yml
variables:
  greeting:
    default: Hello from the Academy
targets:
  dev:
    mode: development
    default: true
  prod:
    mode: production
```

Un job in `resources/hello_job.yml` esegue `src/hello.py`. Catalog e schema sono variabili, i target sono dev e prod.

Note: Apri la cartella del lab e passa i tre file. Evidenzia il riferimento ${var.greeting}.

<!-- slide dark | eyebrow: 13 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: validate, deploy, run, destroy

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev --profile &lt;your-profile&gt;

$ databricks bundle deploy   -t dev --profile &lt;your-profile&gt;

$ databricks bundle run hello_job -t dev --profile &lt;your-profile&gt;

$ databricks bundle destroy  -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }


- Root path di default nel workspace: `~/.bundle/<bundle name>/<target>`.
- `destroy` elimina in modo permanente job, pipeline e artifact deployati.

Note: Free Edition e bundle: la doc tace, quindi proviamo dal vivo e diciamo il risultato ad alta voce.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ⏰ Login scaduto
I token OAuth scadono dopo un'ora. Rifai il login.
</div>
<div class="card" markdown="1">
#### 🎯 Niente `--profile`
È finita su `DEFAULT`, forse il workspace sbagliato.
</div>
<div class="card" markdown="1">
#### 🚧 Quota
Oltre la quota il compute si ferma per il giorno. I dati restano.
</div>
</div>

<div class="callout warn" markdown="1">
I vecchi tutorial dicono "Databricks Asset Bundles" o versioni 0.2xx: nomi e versioni sono cambiati. E niente dati veri in Free Edition.
</div>

<div class="joke" markdown="1">
Morale: l'inferno è caldo, il nome del profilo non è opzionale.
</div>

Note: Chiedi quale la sala ha già incontrato.

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Mini quiz

1. Quale metodo di autenticazione consiglia la doc al posto dei personal access token?
2. Cosa usa la CLI se non passi un profilo?
3. Puoi usare cluster personalizzati su Free Edition?

Note: Risposte nella slide dopo.

<!-- slide light | eyebrow: 16 - Quiz risposte | src: https://docs.databricks.com/aws/en/dev-tools/cli/authentication, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Quiz: risposte

1. **OAuth** (i PAT sono legacy nella doc).
2. Il profilo **DEFAULT**.
3. **No.** Solo serverless; le configurazioni di compute personalizzate non sono supportate.

Note: Collega ogni risposta alla slide.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/, https://docs.databricks.com/aws/en/dev-tools/cli/authentication -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Deployer del Primo Giorno
- Sai registrarti a Free Edition e citarne i limiti.
- Sai installare la CLI e fare login OAuth con un profilo con nome.
- Sai fare validate, deploy, run e destroy di un hello job da un bundle.
- Prossimo: il lab, la teoria, poi modulo 01 o 09.
</div>
