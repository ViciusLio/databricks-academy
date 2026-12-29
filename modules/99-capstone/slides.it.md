<!-- slide title | eyebrow: 99 - Capstone -->
# La Grande Opera, <span class="accent">dai file a un prodotto che puoi consegnare</span>

Un bundle, nove passi, un collega che lo fa girare senza di te.

Note: Progetto finale, circa 3 ore. Riusa i moduli da 00 a 15 e non insegna funzionalità nuove. Cast: Sara, data engineer junior di DataDevilAngel (fittizia), e Gigi, lo script legacy. Tutto è sintetico; ogni comando CLI porta un profilo segnaposto. Nulla del lab è stato eseguito dall'autore su un workspace.

<!-- slide dark | eyebrow: Il Ritorno - Canto 9 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_XXXIV -->
<p class="canto-verse">tanto ch’i’ vidi de le cose belle<br>che porta ’l ciel, per un pertugio tondo.<br>E quindi uscimmo a riveder le stelle.</p>

<small>Dante, Inferno XXXIV, vv. 137-139</small>

**Rifacimento:** Uscimmo a rivedere un giorno raro:<br>nessun allarme: il lavoro è già in prod;<br>ben scritto, controllato, e il cielo è chiaro.

<small>*In breve: Dante esce a riveder le stelle; Sara esce a rivedere un giorno raro, un lunedì senza allarmi, con il lavoro in prod, scritto e controllato.*</small>

Rubedo, l’arrossamento: il capstone, l’Opera compiuta.

Note: 20 secondi. Il verso è un’epigrafe, non la lezione. Testo copiato da it.wikisource.org (pagina in parte rivista lì).

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## La missione di Sara

<p class="mission">DataDevilAngel vuole il data product degli ordini in produzione, sorvegliato e documentato. Sara deve consegnarlo da sola, poi insegnare a un collega a farlo girare.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧩 La regola
Nessun trucco nuovo. Ogni pezzo viene da un modulo che hai già fatto.
</div>
<div class="card" markdown="1">
#### 🏁 Finito quando
Un collega fa il deploy su dev dal tuo README, senza chiamarti.
</div>
</div>

<div class="joke" markdown="1">
Gigi è in pensione. Manda una cartolina da un cron job.
</div>

Note: Chiedi chi ha un progetto che sa far girare una sola persona. Il capstone è la cura.

<!-- slide light | eyebrow: 02 - Architettura | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Il prodotto in una pagina

<div class="flow" markdown="1">
<span class="step">land</span><span class="arrow">→</span><span class="step">build</span><span class="arrow">→</span><span class="step">orchestrate</span><span class="arrow">→</span><span class="step gold">serve</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step">ship</span><span class="arrow">→</span><span class="step">watch</span><span class="arrow">→</span><span class="step">share</span>
</div>

| Strato | Risorsa del bundle | Rivedi |
|---|---|---|
| Storage | `schemas`, `volumes` | 02, 10 |
| Ingestion | file in un volume, letti dalla pipeline | 04 |
| Build | pipeline: bronze, silver, gold | 05, 06 |
| Orchestrazione | job con 3 task, schedule in pausa | 07 |
| Servizio | metric view, dashboard, Genie | 14 |
| Operatività | query di audit e costi, `run_as` | 12, 13 |

Il medallion è un pattern consigliato, non un obbligo.

Note: Un bundle, nove passi; ogni passo del lab ha un checkpoint e una riga "bloccato? modulo N". Cartella del lab: modules/99-capstone/lab. Etichetta onesta: il bundle supera il controllo di schema offline e nessuno l'ha ancora eseguito su un workspace. La tabella è anche nella pagina di teoria.

<!-- slide light | eyebrow: 03 - Passi 1-2 | src: https://docs.databricks.com/aws/en/volumes/, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Land: schema, volume, file sintetici

```yaml
resources:
  schemas:
    landing: {catalog_name: ${var.catalog}, name: "${var.env_prefix}landing"}
    # ... and bronze, silver, gold_sales, gold_shared the same way
  volumes:
    capstone_feed:
      catalog_name: ${var.catalog}
      schema_name: ${resources.schemas.landing.name}
      name: capstone_feed
      volume_type: MANAGED
```

Un task Python scrive file JSON (batch 1, poi batch 2) nel volume, come farebbe un sistema a monte.

<div class="callout tip" markdown="1">
Bloccato? Modulo 02 (schema, volume), 04 (ingestion), 10 (riferimenti tra risorse).
</div>

Note: Come nel lab del modulo 06, copiato e non condiviso. Seed fisso, qualche riga volutamente sbagliata nel batch 1.

<!-- slide light | eyebrow: 04 - Passo 3 | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Build: bronze, silver, gold

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🥉 Bronze
Grezzo, solo append, tutto come testo. Qui non si perde nulla.
</div>
<div class="card" markdown="1">
#### 🥈 Silver
Tipizzato e controllato. Le expectations scartano le righe sbagliate, che finiscono in una tabella di quarantena. AUTO CDC tiene lo stato corrente.
</div>
<div class="card" markdown="1">
#### 🥇 Gold
Materialized view: una piccola stella e il fatturato giornaliero.
</div>
</div>

Azioni delle expectations: warn, drop, fail.

<div class="callout tip" markdown="1">
Bloccato? Modulo 05 (expectations), 06 (quarantena, AUTO CDC), 08 (test).
</div>

Note: I file SQL stanno in src/transformations. Il batch 2 porta un aggiornamento, una cancellazione e un evento in ritardo.

<!-- slide light | eyebrow: 05 - Passo 4 | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/jobs/ -->
## Orchestrate: un job, quattro task

<div class="flow" markdown="1">
<span class="step">land_files</span><span class="arrow">→</span><span class="step gold">refresh_pipeline</span><span class="arrow">→</span><span class="step">apply_governance</span><span class="arrow">→</span><span class="step">publish_metrics</span>
</div>

```yaml
- task_key: refresh_pipeline
  depends_on: [{task_key: land_files}]
  pipeline_task:
    pipeline_id: ${resources.pipelines.great_work_pipeline.id}
```

`apply_governance` aggiunge commenti di colonna e tag. L'ultimo task fa fallire il job se una tabella gold è vuota, poi definisce la metric view. La schedule esiste ed è **in pausa**.

<div class="callout tip" markdown="1">
Bloccato? Modulo 07 (task, parametri, schedule).
</div>

Note: Il parametro `batch` sceglie quali file atterrano. Riattiva la schedule solo di proposito.

<!-- slide light | eyebrow: 06 - Passo 5 | src: https://docs.databricks.com/aws/en/uc-semantics/metric-views/query, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Serve: una sola definizione di fatturato

<div class="terminal" markdown="1">
SELECT `Order Date`, MEASURE(`Total Revenue`)

FROM &lt;catalog&gt;.&lt;gold_sales_schema&gt;.dda_revenue_metric

GROUP BY ALL
</div>

- Le misure si definiscono una volta e si leggono con `MEASURE()`. `SELECT *` non è supportato su una metric view.
- Dashboard o Genie Agent: costruiscili nella UI, poi portali nel bundle con `databricks bundle generate dashboard` o `generate genie-space`.

<div class="callout tip" markdown="1">
Bloccato? Modulo 14. Il lab non include un file dashboard di proposito: generi la tua.
</div>

Note: Beatrice (Genie) risponde dalla luce, ma solo se le tabelle gold hanno nomi chiari e commenti. Le chiavi delle risorse Genie dipendono dalla versione della CLI: vedi il modulo 14.

<!-- slide light | eyebrow: 07 - Passo 6 | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Deploy: prima dev, poi prod

| | `dev` | `prod` |
|---|---|---|
| Mode | `development` | `production` |
| Schemi | `dev_bronze`, `dev_silver`, `dev_gold_sales` ... | `bronze`, `silver`, `gold_sales` ... |
| Nomi | prefisso `[dev <tu>]` | nessun prefisso |
| Schedule | in pausa | definita, in pausa qui |
| Identità | tu | `run_as` (si consiglia un service principal) |

<div class="callout tip" markdown="1">
Bloccato? Modulo 09, 10, 13.
</div>

Note: Il production mode vuole pipeline con development false e controlla il branch Git. Il lab usa il tuo utente come run_as per restare semplice; la prod vera usa un service principal.

<!-- slide light | eyebrow: 08 - Passo 7 | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.databricks.com/aws/en/dev-tools/ci-cd/github -->
## Ship: la CI come template

<div class="flow" markdown="1">
<span class="step">pull request</span><span class="arrow">→</span><span class="step">validate + plan</span><span class="arrow">→</span><span class="step">merge</span><span class="arrow">→</span><span class="step gold">deploy dev</span><span class="arrow">→</span><span class="step">approvazione</span><span class="arrow">→</span><span class="step">deploy prod</span>
</div>

- Due file in `lab/ci/`. Qui non fanno nulla: copiali in `.github/workflows/` del tuo repository.
- Autenticazione con workload identity federation, nessun token salvato.

<div class="callout tip" markdown="1">
Bloccato? Modulo 11 (subject OIDC, environments, CLI con versione fissata).
</div>

Note: Host e client id vengono dalle impostazioni dell'environment GitHub, mai dal file. Fissa la versione di setup-cli a un tag che hai provato.

<!-- slide light | eyebrow: 09 - Passo 8 | src: https://docs.databricks.com/aws/en/admin/system-tables/audit-logs, https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/system-tables/jobs -->
## Watch: tre domande

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕵️ Chi l'ha toccato?
`system.access.audit`
</div>
<div class="card" markdown="1">
#### 💥 Cosa è fallito?
`system.lakeflow.job_run_timeline`
</div>
<div class="card" markdown="1">
#### 💸 Quanto è costato?
`system.billing.usage`, sommato così le correzioni si compensano
</div>
</div>

Bloccato? Moduli 12 e 13. Per le system table l'accesso va concesso.

<div class="joke" markdown="1">
L'alert delle 3 di notte ora deve prenotare una riunione.
</div>

Note: Template SQL in lab/sql, non eseguiti dall'autore. Leggi le righe prima di fidarti di un filtro. I record compaiono tipicamente entro ore, non subito.

<!-- slide dark | eyebrow: 10 - Guardalo accadere | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Dal vivo: tutto il giro

<div class="terminal" markdown="1">
$ cd modules/99-capstone/lab

$ databricks bundle validate -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

$ databricks bundle run great_work_run -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
run URL: https://&lt;workspace&gt;/...   (illustrativo, non catturato da una run vera)
</div>
{: .fragment }

Note: Catalog diverso da main? Aggiungi --var="catalog=<your-catalog>" a ogni comando. Batch 2: vedi il README per --params e la sua cautela.

<!-- slide light | eyebrow: 11 - Errori | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🎯 Target sbagliato
Ha dimenticato `-t`. Ora `summary` viene prima di `destroy`.
</div>
<div class="card" markdown="1">
#### 🧹 Schema rimasti
`destroy` rimuove job, pipeline e artifact. La documentazione tace sulle tabelle.
</div>
<div class="card" markdown="1">
#### 😴 "Non parte mai"
Il dev mode mette in pausa le schedule.
</div>
<div class="card" markdown="1">
#### 📂 CI morta
I file di workflow fuori da `.github/workflows/` non fanno nulla.
</div>
</div>

<div class="joke" markdown="1">
Morale: una Grande Opera che gira solo sul tuo portatile è un hobby.
</div>

Note: Ogni carta è un comportamento documentato nei moduli 09 e 11. Free Edition: CLI e bundle hanno funzionato lì nella nostra prova del 2026-12-29 (docs/LAB_TEST_LOG.md).

<!-- slide light | eyebrow: 12 - Autovalutazione | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Autovalutazione: la matrice delle competenze

- La pagina di teoria ha una riga per ogni outcome dei moduli da 00 a 15. Spunta solo quello che sai fare **senza guardare**.
- Ogni casella vuota indica il modulo da riaprire.
- Obiettivo: nessuna casella vuota in 09, 10, 11 prima di dire "fatto".

<div class="callout tip" markdown="1">
Un nostro consiglio, non una regola: ordina le caselle vuote per modulo e rifai quel lab, non tutto il corso.
</div>

Note: La matrice è generata dagli outcome dei module.yml, così resta onesta quando i moduli cambiano.

<!-- slide dark | eyebrow: 13 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/uc-semantics/metric-views/query -->
## Mini quiz

1. `--var` e un valore in `variables` del target sono in disaccordo. Chi vince?
2. Nomina le tre azioni delle expectations.
3. Come si legge una misura da una metric view?

Note: Risposte nella prossima slide. Altre sette domande nella pagina di teoria.

<!-- slide light | eyebrow: 14 - Risposte | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/uc-semantics/metric-views/query -->
## Risposte

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
Il flag `--var`.
</div>
<div class="card" markdown="1">
#### 2
Warn, drop, fail.
</div>
<div class="card" markdown="1">
#### 3
Con `MEASURE()`.
</div>
</div>

Note: Dieci domande con risposte e link sono nella pagina di teoria.

<!-- slide dark | eyebrow: 15 - Il Ritorno | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_XXXIII -->
## Rubedo: l'Opera torna sulla terra

<p class="canto-verse">sì come rota ch’igualmente è mossa,<br>l’amor che move il sole e l’altre stelle.</p>

<small>Dante, Paradiso XXXIII, vv. 144-145</small>

**Rifacimento:** Come una ruota che gira pian piano,<br>dal README chiunque la rimette in moto,<br>e il buon lavoro, poi, passa di mano.

<small>*In breve: Come la ruota mossa ugualmente: dal README chiunque può riavviare il lavoro, che così passa di mano senza chiamare Sara.*</small>

Nella tradizione la rubedo è l'ultima fase. La nostra è pratica: la conoscenza è scritta (bundle), protetta (audit, costi) e condivisa.

Note: Solo epigrafe. Dante finisce in Paradiso; il nostro quarto libro scende di nuovo, vedi docs/NARRATIVE.md.

<!-- slide light | eyebrow: 16 - Insegnalo | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Sara insegna a un collega

Cinque minuti, niente slide, una lavagna.

1. Disegna il prodotto: file, pipeline, job, servizio (4 riquadri).
2. Di' dove `dev` e `prod` differiscono (3 cose).
3. Mostra un checkpoint che fallisce apposta e come lo leggi.
4. Il collega esegue `validate` e `deploy -t dev` dal tuo README.
5. Scrive la frase che non era chiara. Tu correggi il README.

<div class="callout tip" markdown="1">
Se non sai spiegare un riquadro, riapri il modulo indicato nella tabella. È lo scopo dell'esercizio.
</div>

Note: Insegnare è l'ultimo test. Il README del prodotto è il risultato che resta.

<!-- slide light | eyebrow: 17 - E adesso? | src: https://www.databricks.com/learn/training/home, https://www.databricks.com/learn/certification, https://docs.databricks.com/aws/en/getting-started/ -->
## E adesso?

- Pagina ufficiale del **training**: corsi gratuiti on demand e percorsi per ruolo, incluso un percorso Data Engineer. Gli elenchi cambiano, leggi la pagina.
- Pagina ufficiale delle **certificazioni**: nomina gli esami "Databricks Certified Data Engineer Associate" e "Databricks Certified Data Engineer Professional". Costi e contenuti: leggi la pagina, non li copiamo.
- **Getting started della documentazione**: rimanda al training gratuito e ai tutorial Lakeflow.

<div class="callout warn" markdown="1">
Non insegniamo per un esame. Questo corso non è una guida all'esame.
</div>

Note: Tutto letto dal vivo il 2026-12-22. Solo indicazioni, nessun numero.

<!-- slide dark | eyebrow: 18 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Magnum Opus
- Sai assemblare un data product end to end come un unico bundle con target dev e prod.
- Sai consegnarlo con la CI, sorvegliarlo con query di audit e costi e documentarlo.
- Sai insegnarlo a un collega. È la vera prova.
- Prossimi passi: condividerlo (modulo 15), la pagina di teoria (matrice e quiz da 10 domande), poi un tuo progetto. Gigi manda una cartolina.
</div>

Note: Stessi outcome del module.yml. Chiudi con la frase poco chiara del collega.
