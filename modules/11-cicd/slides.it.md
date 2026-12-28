<!-- slide title | eyebrow: 11 - CI/CD -->
# Fai il merge, <span class="accent">il robot serve in tavola</span>

Da una pull request a un bundle deployato, con GitHub Actions e una chiave che non apre tutte le porte.

Note: Circa 55 minuti. Personaggi: Sara, data engineer junior di DataDevilAngel (fittizia), e Gigi, lo script legacy. Prerequisito: modulo 09 (bundle, target, variabili). Tutto è placeholder: in questo modulo non compare nessun host, client id o secret reale. Nome del prodotto: Declarative Automation Bundles (DABs), prima Databricks Asset Bundles. La pagina GitHub Actions della documentazione è etichettata Public Preview, dillo.

<!-- slide dark | eyebrow: Il Ritorno - Canto 3 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_II -->
<p class="canto-verse">Lo giorno se n’andava, e l’aere bruno<br>toglieva li animai che sono in terra<br>da le fatiche loro; e io sol uno</p>

<small>Dante, Inferno II, vv. 1-3</small>

**Rifacimento:** Cala la sera: il robot non si stanca;<br>un nome tutto suo, e nessun segreto;<br>se lo spegni, a nessuno nulla manca.

<small>*In breve: Il robot lavora anche di sera, con un’identità sua (service principal) e, con OIDC, senza segreti Databricks da custodire; spegnerlo non toglie nulla a nessun utente.*</small>

Rubedo, l’arrossamento: CI/CD con GitHub Actions.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd -->
## La missione di Sara

<p class="mission">Venerdì scorso Sara ha lanciato <code>deploy</code> dal portatile sul target sbagliato. DataDevilAngel vuole che ogni modifica sia rivista, testata e rilasciata da un robot, e il robot non deve avere le chiavi sia del paradiso sia degli inferi.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Oggi
Deploy a mano, "da me funziona", un login personale che fa lavoro di produzione.
</div>
<div class="card" markdown="1">
#### 🤖 Obiettivo
PR: test e validate. Merge: deploy su dev, poi su prod quando un umano dice sì.
</div>
</div>

<div class="joke" markdown="1">
Gigi non ha mai sbagliato un deploy. Gigi non è nemmeno mai stato deployato.
</div>

Note: Chiedi chi ha deployato almeno una volta nell'ambiente sbagliato. La documentazione indica i bundle come l'approccio consigliato per il CI/CD su Databricks; questo modulo è la versione GitHub Actions di quell'idea.

<!-- slide light | eyebrow: 02 - Concetto | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd, https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows -->
## Il ciclo in cinque caselle

<div class="flow" markdown="1">
<span class="step">Git</span><span class="arrow">→</span><span class="step">test</span><span class="arrow">→</span><span class="step">validate + plan</span><span class="arrow">→</span><span class="step gold">deploy</span><span class="arrow">→</span><span class="step">run</span>
</div>

- Il workflow semplice della documentazione: compila e testa, valida il bundle, fai il deploy.
- Parte su una pull request o su un commit su main.
- Databricks consiglia una strategia trunk-based, così `main` resta sempre rilasciabile.

<div class="callout tip" markdown="1">
Ogni passo del ciclo è un comando CLI che conosci dal modulo 09. La CI li lancia al posto tuo.
</div>

Note: Fonte: la pagina CI/CD workflows elenca compila e testa, valida il bundle, deploya il bundle. Run e monitor vengono dal flusso generale della pagina CI/CD. Trunk-based è un consiglio della documentazione, non una legge.

<!-- slide light | eyebrow: 03 - Due workflow | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/github -->
## Due workflow, due mestieri

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔍 Su pull request
Unit test, `bundle validate`, `bundle plan` su dev. Non si deploya nulla. Check rosso vuol dire "non ancora".
</div>
<div class="card" markdown="1">
#### 🚀 Su push a main
`bundle deploy` su dev, uno smoke run, poi `bundle deploy` su prod dopo approvazione.
</div>
</div>

La documentazione Databricks mostra la stessa divisione: un workflow per le pull request verso `main`, uno per i push su `main`. I file stanno in `.github/workflows`.

<div class="callout warn" markdown="1">
In questo corso i file pronti da copiare stanno in `lab/ci/`, non in `.github/`. Copiali nel tuo repository, mai in questo.
</div>

Note: L'esempio della documentazione lancia un deploy dev su pull_request (opened, synchronize) e un deploy prod su push a main. Noi scegliamo di non deployare da una PR: la PR fa solo validate e plan. È una nostra scelta di design, non una regola della documentazione.

<!-- slide light | eyebrow: 04 - Ambienti | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments -->
## Stessi nomi da entrambe le parti: dev e prod

| Target del bundle | Environment GitHub | Contiene |
|---|---|---|
| `dev` | `dev` | variabile host, secret client id, nessuna approvazione |
| `prod` | `prod` | host e client id propri, required reviewers |

- Un job che nomina un environment deve superare le protection rule di quell'environment prima di partire o leggere i suoi secret.
- Databricks consiglia workspace separati per dev, staging e prod.

<div class="joke" markdown="1">
Due cancelli, due chiavi, un angelo molto annoiato con la lista degli ospiti.
</div>

Note: Documentazione GitHub: required reviewers (fino a 6, ne basta una approvazione), prevent self-review opzionale, regole sui branch di deploy, secret e variabili per environment. Attenzione al piano: protection rule e secret nei repository privati richiedono un piano a pagamento, controlla la pagina GitHub per il tuo piano.

<!-- slide light | eyebrow: 05 - Installare la CLI | src: https://github.com/databricks/setup-cli, https://docs.databricks.com/aws/en/dev-tools/ci-cd/github -->
## Installa la CLI e fissane la versione

```yaml
steps:
  - uses: actions/checkout@v4
  # tag di esempio: scegli la release che hai testato
  - uses: databricks/setup-cli@v1.32.0
  - run: databricks -v
```

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏷️ `@main`
Sempre l'ultima CLI. Comodo, ma lo stesso workflow può comportarsi diversamente la settimana dopo.
</div>
<div class="card" markdown="1">
#### 📌 `@<tag>` o `version:`
Una release fissa. Stessa ricetta ogni volta; la cambi tu, di proposito.
</div>
</div>

Note: Il README mostra tre forme: @main, un tag di release come @v1.32.0, oppure @main con `with: version: 1.32.0`. v1.32.0 è il tag usato negli esempi del README; non abbiamo confermato che sia l'ultima release, è solo un tag d'esempio. Le pagine della documentazione usano per lo più @main; fissare la versione è un nostro consiglio (l'esempio JAR della documentazione fissa un tag con il commento "Pin to a specific version").

<!-- slide light | eyebrow: 06 - Identità | src: https://docs.databricks.com/aws/en/dev-tools/auth/service-principals, https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m -->
## Chi è il robot? Un service principal

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔑 Token personale
Legato a una persona. Se ne va con lei.
</div>
<div class="card" markdown="1">
#### 🤝 OAuth M2M
Service principal + secret OAuth in GitHub. Funziona, ma devi custodire e ruotare un secret.
</div>
<div class="card" markdown="1">
#### 🎟️ Federazione OIDC
Service principal + fiducia nel token di GitHub. **Nessun secret Databricks da salvare.** È il consiglio della documentazione.
</div>
</div>

- Un service principal ha permessi propri e si può disattivare senza toccare nessun utente.
- Un service principal può avere fino a cinque secret OAuth. I limiti di durata dei secret cambiano con regole a date nel 2027: controlla la pagina.

Note: Documentazione: Databricks consiglia OAuth M2M rispetto ai PAT per il CI/CD, e consiglia la workload identity federation per l'autenticazione CI/CD perché elimina i secret Databricks. Le durate dei secret hanno cambi con date nel 2027, quindi la slide dice solo "controlla la pagina".

<!-- slide light | eyebrow: 07 - OIDC passo 1 | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github -->
## OIDC, passo 1: una federation policy

<div class="terminal" markdown="1">
$ databricks account service-principal-federation-policy create &lt;sp-numeric-id&gt; --json '{

&nbsp;&nbsp;"oidc_policy": {

&nbsp;&nbsp;&nbsp;&nbsp;"issuer": "https://token.actions.githubusercontent.com",

&nbsp;&nbsp;&nbsp;&nbsp;"audiences": ["&lt;your-account-id&gt;"],

&nbsp;&nbsp;&nbsp;&nbsp;"subject": "repo:&lt;org&gt;/&lt;repo&gt;:environment:prod" } }'
</div>

- Issuer: il servizio di token di GitHub. Audience: Databricks consiglia l'account ID.
- Entity type: Databricks consiglia **Environment**.
- È un comando a livello account: serve l'account console.

<div class="callout tip" markdown="1">
Quel `subject` è il formato vecchio. La prossima slide parla di quello nuovo.
</div>

Note: Comando e campi dalla pagina provider-github, con placeholder. Nessun profilo mostrato perché è un passo amministrativo a livello account; eseguilo con il tuo profilo da account admin e aggiungi --profile <your-profile> come sempre. Free Edition non ha l'account console, quindi questo passo lì non si può fare (documentazione: "No access to the account console or account-level APIs").

<!-- slide dark | eyebrow: 08 - La trappola del subject | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.github.com/en/actions/reference/security/oidc -->
## Il subject deve coincidere, carattere per carattere

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕰️ Repository più vecchi
`repo:<org>/<repo>:environment:prod`
</div>
<div class="card" markdown="1">
#### 🆕 Dal 15 luglio 2026
`repo:<org>@<org-id>/<repo>@<repo-id>:environment:prod`
</div>
</div>

- Databricks confronta il subject con il `sub` del token in modo **esatto**.
- I repository nuovi, rinominati o trasferiti hanno ID numerici nel subject. Quelli vecchi possono aderire a richiesta.
- Non disponibile su GitHub Enterprise Server.

<div class="callout danger" markdown="1">
I vecchi post mostrano solo la prima forma. Copia il formato dalla documentazione aggiornata, poi confrontalo con il tuo repo.
</div>

Note: Databricks scrive "created, renamed, or transferred on or after July 15, 2026"; GitHub scrive "created after July 15, 2026". Noi diciamo "dal 15 luglio 2026" e invitiamo a verificare sul proprio repo. L'adesione al formato immutabile si fa nelle impostazioni OIDC dell'organizzazione o del repo. Gli ID negli esempi (123456, 456789) sono valori di esempio della documentazione.

<!-- slide light | eyebrow: 09 - OIDC passo 2 | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github -->
## OIDC, passo 2: il workflow

```yaml
permissions:
  id-token: write      # il job può chiedere un token a GitHub
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: prod  # diventa ...:environment:prod nel subject
    env:
      DATABRICKS_AUTH_TYPE: github-oidc
      DATABRICKS_HOST: ${{ vars.DATABRICKS_HOST }}
      DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
```

Poi la CLI prende da sola il token di GitHub e lo scambia con un token OAuth di Databricks.

<div class="joke" markdown="1">
Nessuna password da ruotare, nessuna password da perdere. A Sara mancano un po' i suoi sacri rotoli.
</div>

Note: Esattamente le tre variabili e il permesso della documentazione. L'esempio della documentazione tiene il client id come secret e l'host come variabile; copiamo quello. Il client id è l'application ID del service principal. Nessun valore qui è reale.

<!-- slide light | eyebrow: 10 - Chiavi e cancelli | src: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments, https://docs.databricks.com/aws/en/dev-tools/auth/service-principals -->
## Chiavi e cancelli

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔒 I secret restano in GitHub
Mai nel corpo dello YAML. I secret di un environment li leggono solo i job che usano quell'environment.
</div>
<div class="card" markdown="1">
#### 🧑‍⚖️ Approvazione per prod
Required reviewers (e se vuoi "prevent self-review") sull'environment `prod`.
</div>
<div class="card" markdown="1">
#### 🌿 Regola sui branch
Limita quali branch possono deployare su `prod`.
</div>
<div class="card" markdown="1">
#### 🪪 Una identità per target
Il robot dev non può toccare prod, perché ha un suo service principal e una sua policy. (Scelta nostra.)
</div>
</div>

<div class="callout warn" markdown="1">
Un workflow che nomina un environment inesistente lo crea, senza regole. Può farlo chiunque possa modificare i workflow. Solo gli admin configurano le regole.
</div>

Note: Le prime tre card vengono dalla pagina GitHub sugli environment e dalla pagina Databricks sui service principal ("non inserire il token nel corpo del file, usa i GitHub encrypted secrets"). La quarta card è un nostro consiglio, dichiarato come tale.

<!-- slide light | eyebrow: 11 - Testa prima di deployare | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Prima il controllo più economico

<div class="flow" markdown="1">
<span class="step">pytest</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step">plan</span><span class="arrow">→</span><span class="step gold">deploy dev</span><span class="arrow">→</span><span class="step">smoke run</span>
</div>

- `pytest`: logica Python pura, nessun workspace, pochi secondi.
- `bundle validate`: la configurazione è corretta, avvisa sulle proprietà sconosciute.
- `bundle plan`: cosa cambierebbe, senza cambiare nulla.
- Smoke run: il job parte davvero, in dev, prima che lo veda prod.

Note: La documentazione elenca test automatici con pytest e bundle validate tra i principi di CI. L'ordine per costo è una nostra scelta didattica. Il commento nell'esempio della documentazione dice che la validazione avviene anche durante il deploy; un validate separato dà un errore prima e a costo minore. Esiste anche un comando Beta per gli unit test delle pipeline (databricks pipelines test) descritto nella pagina GitHub Actions; qui non lo usiamo.

<!-- slide dark | eyebrow: 12 - Guardalo in azione 1 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Una pull request, dal posto del robot

<div class="terminal" markdown="1">
$ python -m pytest -q

....  4 passed
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev

*Validation OK!*   (illustrativo)
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle plan -t dev

create jobs.orders_report   (illustrativo)
</div>
{: .fragment }

<div class="joke" markdown="1">
Il check verde è un'aureola: dice solo che il coro si è presentato.
</div>
{: .fragment }

Note: Gli output sono illustrativi, nella forma degli esempi della documentazione, non catturati da un'esecuzione. In CI non c'è --profile: il job prende l'identità dalle variabili DATABRICKS_*. Sul tuo portatile aggiungi sempre --profile <your-profile>.

<!-- slide dark | eyebrow: 13 - Guardalo in azione 2 | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/github, https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments -->
## Un merge su main

<div class="flow" markdown="1">
<span class="step">push su main</span><span class="arrow">→</span><span class="step">deploy dev</span><span class="arrow">→</span><span class="step">smoke run</span><span class="arrow">→</span><span class="step gold">⏸ approvazione</span><span class="arrow">→</span><span class="step">deploy prod</span>
</div>

<div class="terminal" markdown="1">
deploy-prod   In attesa di revisione dai required reviewers
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle plan -t prod

$ databricks bundle deploy -t prod
</div>
{: .fragment }

- `needs:` fa aspettare prod dopo dev. Un gruppo `concurrency` tiene i deploy uno alla volta.
{: .fragment }

Note: La scritta "in attesa di revisione" è parafrasata: GitHub dice che un job deve rispettare le protection rule prima di partire. Mostra l'interfaccia vera del tuo repo dal vivo se puoi. Anche gli esempi della documentazione usano un gruppo di concurrency.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.github.com/en/actions/reference/security/oidc -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧩 Subject sbagliato
Ha copiato un subject in formato vecchio per un repo nuovo. L'autenticazione è fallita finché non ha letto il vero `sub` del token.
</div>
<div class="card" markdown="1">
#### 🎲 `@main` ovunque
La CLI è cambiata sotto i piedi tra due esecuzioni. Ora il tag è fissato.
</div>
<div class="card" markdown="1">
#### 🚦 PR senza environment
Il subject del token nomina `pull_request`, non l'environment. La sua policy non corrispondeva più.
</div>
<div class="card" markdown="1">
#### ⌨️ Prompt in un robot
Alcuni passi possono chiedere un'approvazione e non c'è nessuno. `--auto-approve` esiste, ma solo dopo un plan riletto.
</div>
</div>

<div class="joke" markdown="1">
Morale: un robot con una chiave è un collega. Un robot con tutte le chiavi è un colpo di scena.
</div>

Note: Card 3: la documentazione GitHub dice che il subject contiene pull_request solo quando il job non referenzia un environment. Card 4: --auto-approve salta le approvazioni interattive; se un deploy le chiede dipende da cosa cambia (documentazione: alcuni deploy possono richiedere approvazioni). Lascia la slide come conversazione: chiedi quale hanno già visto.

<!-- slide dark | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://github.com/databricks/setup-cli -->
## Mini quiz

1. Quale variabile d'ambiente del workflow fa usare alla CLI il login GitHub OIDC?
2. Un repo è stato creato ad agosto 2026. Cosa cambia nel subject della federation policy?
3. Quale comando mostra cosa farebbe un deploy senza cambiare nulla?

Note: Le risposte nella slide successiva. Fai rispondere a coppie per un minuto.

<!-- slide light | eyebrow: 16 - Risposte | src: https://docs.databricks.com/aws/en/dev-tools/auth/provider-github, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Risposte

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`DATABRICKS_AUTH_TYPE: github-oidc`, con `id-token: write` nei permessi.
</div>
<div class="card" markdown="1">
#### 2
Il subject include gli ID numerici di org e repo, per esempio `repo:<org>@<org-id>/<repo>@<repo-id>:environment:prod`.
</div>
<div class="card" markdown="1">
#### 3
`databricks bundle plan`.
</div>
</div>

Altre cinque domande sono nella pagina di teoria.

Note: La pagina di teoria ha il quiz completo da 5 domande con le risposte.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Pilota di Pipeline
- Sai costruire un workflow che testa, valida e pianifica un bundle a ogni pull request.
- Sai deployare un bundle su dev e prod da main con la CLI a versione fissa.
- Sai configurare un service principal con OIDC e scrivere il subject giusto per il tuo repository.
- Sai tenere separati secret e approvazioni per ogni target con gli environment di GitHub.
- Prossimi passi: il lab in `lab/`, la pagina di teoria, poi il modulo 12. Gigi chiede di essere deployato anche lui.
</div>

Note: Stessi risultati di module.yml. Indirizza verso lab/README.md e i workflow pronti in lab/ci/.
