<!-- slide title | eyebrow: 13 - Operate -->
# Chi può fare cosa, <span class="accent">e chi paga il conto</span>

Compute policy, tag, tabelle di billing, secret e identità di esecuzione, prima che arrivi la fattura.

Note: Circa 55 minuti. Cast: Sara, junior data engineer a DataDevilAngel (fittizia), e Gigi, lo script legacy. In questo modulo non ci sono prezzi, tariffe DBU o quote, di proposito: cambiano e dipendono dal contratto. Ogni affermazione tecnica ha il link alla documentazione ufficiale; il lab usa solo dati sintetici.

<!-- slide dark | eyebrow: Il Ritorno - Canto 5 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_VII -->
<p class="canto-verse">Qui vid’i’ gente più ch’altrove troppa,<br>e d’una parte e d’altra, con grand’urli,<br>voltando pesi per forza di poppa.</p>

<small>Dante, Inferno VII, vv. 25-27</small>

**Rifacimento:** La policy è la guardia vigilante,<br>ogni spesa ha il suo tag e il suo padrone,<br>il budget suona, ma non è un idrante.<br>Il job in prod non gira per persone:<br>ha un nome suo; se Sara se ne va<br>tutto prosegue in qualunque stagione.

<small>*In breve: Contro il troppo di Dante: la policy fa da guardia, i tag danno un padrone a ogni spesa, il budget avvisa e non spegne; il job in prod gira con un’identità sua.*</small>

Rubedo, l’arrossamento: sicurezza e costi.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/admin/usage/ -->
## La missione di Sara

<p class="mission">La bolletta cloud di DataDevilAngel è raddoppiata da quando il team è cresciuto. Il capo fa tre domande: quale job è stato, chi lo ha lanciato, e perché c'è una password in un notebook?</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😬 Oggi
Ognuno crea il compute che vuole. Niente è taggato. I job girano come Sara.
</div>
<div class="card" markdown="1">
#### 😇 Obiettivo
Binari sul compute, tag sull'uso, una risposta SQL a "chi ha pagato questo" e un job di prod con la sua identità.
</div>
</div>

<div class="joke" markdown="1">
Gigi ha un budget illimitato. Si chiama "il weekend di Sara".
</div>

Note: La documentazione presenta la gestione dei costi come un insieme di strumenti (policy, tag, budget, system table, dashboard). Li vediamo nell'ordine in cui servono a Sara.

<!-- slide light | eyebrow: 02 - Mappa | src: https://docs.databricks.com/aws/en/admin/usage/, https://docs.databricks.com/aws/en/security/ -->
## Quattro domande, quattro cassette degli attrezzi

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧱 Cosa si può creare?
Compute policy
</div>
<div class="card" markdown="1">
#### 🏷️ Di chi è questo uso?
Tag e serverless usage policy
</div>
<div class="card" markdown="1">
#### 🔎 Quanto, chi, quando?
System table di billing, budget, dashboard
</div>
<div class="card" markdown="1">
#### 🔐 Chi può entrare?
Secret, service principal, `run_as`, permessi
</div>
</div>

Note: La pagina sui costi elenca proprio questi strumenti. L'hub sicurezza ha le sue sezioni: autenticazione e controllo accessi, networking, sicurezza dei dati e cifratura, gestione dei secret, compliance. Qui tocchiamo ciò che un data engineer gestisce ogni giorno.

<!-- slide light | eyebrow: 03 - Compute | src: https://docs.databricks.com/aws/en/compute/choose-compute, https://docs.databricks.com/aws/en/compute/serverless/ -->
## Serverless o classic? La docs ha una tabella

| Carico | Serverless | Classic |
|---|---|---|
| Job | "Consigliato per la maggior parte dei carichi automatici" | Jobs compute: per job non SQL che richiedono impostazioni che serverless non ha |
| Pipeline | Consigliato per la maggior parte dei carichi automatici | Se manca una funzione in serverless, o per il Hive metastore legacy |
| Notebook | In generale consigliato | All-purpose: ad esempio API RDD o R |

- Serverless: l'infrastruttura la gestisce Databricks, niente provisioning nel tuo account cloud.
- All-purpose classic per job automatici: "Generally avoid" (in generale da evitare).

<div class="callout tip" markdown="1">
Prima di spostare un job, leggi la pagina delle limitazioni di serverless. R, per dirne una, non è supportato.
</div>

Note: Formulazioni dalla pagina di selezione del compute (parafrasate in italiano). La pagina su serverless non descrive il billing a parole, quindi non diciamo nulla su come è fatturato, a parte "interroga system.billing.usage". Quale costa meno dipende dal carico: misuralo (slide "quale job è stato").

<!-- slide light | eyebrow: 04 - Policy | src: https://docs.databricks.com/aws/en/admin/compute-policies/, https://docs.databricks.com/aws/en/admin/clusters/policies -->
## Una compute policy è un binario

<div class="flow" markdown="1">
<span class="step">L'admin scrive la policy</span><span class="arrow">→</span><span class="step gold">La assegna a un gruppo</span><span class="arrow">→</span><span class="step">L'utente crea compute</span><span class="arrow">→</span><span class="step">Solo impostazioni ammesse</span>
</div>

- Controlla chi può creare compute e con quali configurazioni. Le policy classic coprono all-purpose e jobs compute.
- I workspace admin hanno permessi su tutte le policy. Gli altri devono riceverne una.
- Chi non ha nessuna policy non vede il menu delle policy.
- Le serverless compute policy esistono ma sono in Private Preview: non sono in questo modulo.

<div class="joke" markdown="1">
Una policy è un'aureola: tiene in ordine le ali. Nessuno vola con un cluster da 400 nodi se le regole dicono no.
</div>

Note: Non confondere le compute policy con le serverless usage policy (slide sui tag): la docs le tratta come concetto separato, con un ID separato. "Max compute resources per user" è un'impostazione della policy, ma Databricks non termina proattivamente le risorse per rispettare il limite.

<!-- slide light | eyebrow: 05 - Regole | src: https://docs.databricks.com/aws/en/admin/clusters/policy-definition, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Le regole di una policy, e una policy in un bundle

```yaml
resources:
  cluster_policies:
    angel_jobs_policy:
      name: angel-jobs-policy
      max_clusters_per_user: 2
      definition: |
        {
          "autotermination_minutes": { "type": "range", "maxValue": 60, "defaultValue": 30 },
          "custom_tags.cost_center": { "type": "allowlist", "values": ["datadevilangel-dev", "datadevilangel-prod"] }
        }
      permissions:
        - level: CAN_USE
          group_name: data-engineers
```

Tipi di regola: `fixed`, `forbidden`, `allowlist`, `blocklist`, `regex`, `range`, `unlimited`. Tag: `custom_tags.<nome>`.

Note: `cluster_policy` è una risorsa di bundle dalla CLI 1.14.0 e richiede il direct deployment engine (bundle.engine: direct). In permissions è supportato solo CAN_USE. defaultValue non si applica ai cluster creati con la Clusters API, salvo apply_policy_default_values a true. È il bundle del lab.

<!-- slide light | eyebrow: 06 - Tag | src: https://docs.databricks.com/aws/en/admin/account-settings/usage-detail-tags, https://docs.databricks.com/aws/en/admin/usage/budget-policies -->
## Tag: un nome su ogni centesimo

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🖥️ Compute classic
Custom tag su compute, pool e warehouse. Le compute policy possono imporli. Si propagano all'uso.
</div>
<div class="card" markdown="1">
#### ☁️ Serverless
Le serverless usage policy aggiungono tag all'uso degli utenti assegnati. I tag finiscono in `custom_tags`. Public Preview.
</div>
</div>

- Chiavi e valori: lettere, numeri e `+ - = . , _ : @`. Niente spazi, niente `/`.
- Un custom tag con la stessa chiave di un tag di default prende il prefisso `x_`.

<div class="callout warn" markdown="1">
Le usage policy non taggano il compute classic, e una modifica vale solo per l'uso che parte dopo.
</div>

Note: Non usare la chiave Name su un cluster: la docs avverte che cambiarla fa perdere a Databricks il tracciamento del cluster. Chi ha una sola usage policy la riceve in automatico; con più policy sceglie. Per crearle serve un workspace admin.

<!-- slide light | eyebrow: 07 - Budget | src: https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/admin/usage/ -->
## Budget: un rilevatore di fumo, non uno sprinkler

<div class="flow" markdown="1">
<span class="step">L'account admin crea il budget</span><span class="arrow">→</span><span class="step">Ambito: workspace, tag</span><span class="arrow">→</span><span class="step gold">Soglia</span><span class="arrow">→</span><span class="step">Email</span>
</div>

- I budget servono a monitorare l'uso nell'account. Li creano e gestiscono gli account admin (i workspace admin solo per budget limitati ai loro workspace, via Governance Hub).
- Fino a quattro soglie mensili, ognuna può mandare email.
- Non tengono conto di crediti e sconti negoziati.
- "Block usage" esiste solo per i budget Unity Gateway. Nemmeno i rate limit di serverless sono un tetto rigido.

<div class="callout danger" markdown="1">
Non usare un budget come tetto assoluto di spesa. Lo dice la docs.
</div>

Note: L'email può arrivare in ritardo rispetto all'uso. I trigger webhook sono Beta. Le usage dashboard (account console) sono un'altra vista; l'accesso segue i grant sulle tabelle system.billing.

<!-- slide light | eyebrow: 08 - System table | src: https://docs.databricks.com/aws/en/admin/system-tables/billing -->
## `system.billing.usage`: le ricevute

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧾 Chi e cosa
`sku_name`, `usage_date`, `usage_quantity`, `usage_unit`, `custom_tags`, `billing_origin_product`
</div>
<div class="card" markdown="1">
#### 🔗 Quale job
`usage_metadata.job_id`, `job_run_id`, `dlt_pipeline_id`, `warehouse_id`, `cluster_id`
</div>
<div class="card" markdown="1">
#### 👤 Quale identità
`identity_metadata.run_as`, `owned_by`, `created_by`
</div>
</div>

- I record compaiono in genere entro 12 ore (la FAQ serverless dice fino a 24 ore: aspettati un ritardo).
- Le correzioni aggiungono una riga RETRACTION e una RESTATEMENT: **somma, poi scarta gli zeri**.

Note: job_id e job_run_id sono valorizzati solo per job serverless e jobs compute, non per all-purpose. Il vecchio campo budget_policy_id è deprecato a favore di usage_policy_id. Permessi: USE CATALOG su system, USE SCHEMA, SELECT. Gli account admin hanno accesso di default. Interrogare è gratis, il compute che usi no.

<!-- slide dark | eyebrow: 09 - Dal vivo 1 | src: https://docs.databricks.com/aws/en/admin/system-tables/billing -->
## Dal vivo: "quale job è stato?"

<div class="terminal" markdown="1">
SELECT usage_metadata.job_id, usage_date, SUM(usage_quantity) AS quantity

FROM system.billing.usage

GROUP BY usage_metadata.job_id, usage_date

HAVING SUM(usage_quantity) != 0

ORDER BY quantity DESC;
</div>
{: .fragment }

<div class="terminal" markdown="1">
job_id | usage_date | quantity

(una riga per job e giorno: i tuoi, sintetici nel lab)
</div>
{: .fragment }

<div class="joke" markdown="1">
La query è più corta della riunione che ne parla.
</div>
{: .fragment }

Note: Stessa forma dell'esempio della docs (SUM più HAVING usage_quantity != 0), raggruppata per giorno. L'output è illustrativo, non catturato. Eseguila nel SQL editor. Niente prezzi: per trasformare la quantità in denaro la docs rimanda a list_prices, e gli sconti non ci sono, quindi lo lasciamo al controllo di gestione.

<!-- slide light | eyebrow: 10 - Secret | src: https://docs.databricks.com/aws/en/security/secrets/, https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes -->
## Secret: fuori dal notebook, dentro uno scope

<div class="terminal" markdown="1">
$ databricks secrets create-scope choir --profile &lt;your-profile&gt;

$ databricks secrets put-acl choir data-engineers READ --profile &lt;your-profile&gt;
</div>

```python
password = dbutils.secrets.get(scope="choir", key="db_password")
```

<div class="callout warn" markdown="1">
I permessi valgono per l'intero scope, non per un singolo secret. La redaction è un tentativo, solo per valori letterali, e la docs dice che non può impedire del tutto di vedere i secret. I nomi degli scope sono leggibili da tutti nel workspace.
</div>

Note: La docs elenca due archivi: workspace secret scope e secret in Unity Catalog. Il comando put-secret e la forma {{secrets/scope/key}} nella Spark config sono nelle pagine ufficiali; quest'ultima è Public Preview e i secret non sono oscurati negli stream stdout e stderr del driver. I valori restituiti da REST API e CLI non sono oscurati.

<!-- slide light | eyebrow: 11 - Identità | src: https://docs.databricks.com/aws/en/admin/users-groups/service-principals, https://docs.databricks.com/aws/en/dev-tools/bundles/run-as -->
## Chi esegue il job? Non Sara

<div class="flow" markdown="1">
<span class="step">Sara fa il deploy</span><span class="arrow">→</span><span class="step gold">run_as: service principal</span><span class="arrow">→</span><span class="step">Il job gira con la sua identità</span>
</div>

```yaml
targets:
  prod:
    mode: production
    run_as:
      service_principal_name: "<application-id>"
```

- Un service principal è un'identità per automazione e accesso solo via API.
- Se il job gira come service principal, non fallisce quando una persona se ne va.
- `run_as` di primo livello e dei target accetta `user_name` o `service_principal_name`, non gruppi (il `run_as` del singolo job può accettare anche `group_name`). I non admin possono impostare solo la propria email.

Note: La docs definisce un service principal per la produzione il modo più sicuro. La pagina non dice che mode production lo richieda. Chi lo imposta ha bisogno del ruolo Service Principal User; il ruolo manager non lo eredita. Il lab usa il tuo utente, così gira senza diritti admin.

<!-- slide light | eyebrow: 12 - Minimo privilegio | src: https://docs.databricks.com/aws/en/dev-tools/bundles/permissions, https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/ -->
## Minimo privilegio, edizione bundle

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📜 Permessi del bundle
Livello alto: `CAN_VIEW`, `CAN_MANAGE`, `CAN_RUN`. Principal: `user_name`, `group_name` o `service_principal_name`.
</div>
<div class="card" markdown="1">
#### 🎯 Livello risorsa
Un job ha livelli propri (es. `CAN_MANAGE_RUN`). Il livello risorsa vince su quello alto.
</div>
<div class="card" markdown="1">
#### 🗄️ Lato dati
Grant Unity Catalog: `USE CATALOG`, `USE SCHEMA`, `SELECT`. Gli owner hanno tutti i privilegi sui loro oggetti.
</div>
</div>

<div class="callout tip" markdown="1">
Consiglio nostro, non regola della docs: assegna ai gruppi, dai a ogni identità solo ciò che serve al suo lavoro.
</div>

Note: Voci dello stesso livello si combinano nel livello più alto. Alcuni livelli di risorsa non si possono applicare dal mapping di primo livello. Gli esempi della docs assegnano a gruppi; la dicitura minimo privilegio non è nella pagina dei privilegi, quindi resta una nostra raccomandazione.

<!-- slide dark | eyebrow: 13 - Dal vivo 2 | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Dal vivo: il deploy della policy

<div class="terminal" markdown="1">
$ cd modules/13-security-cost/lab

$ databricks bundle validate -t dev --profile &lt;your-profile&gt;
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile &lt;your-profile&gt;

Deployment complete!   (il testo varia con la versione della CLI)
</div>
{: .fragment }

<div class="terminal" markdown="1">
Workspace > Compute > Policies: angel-jobs-policy
</div>
{: .fragment }

Note: Serve una CLI con il direct engine e il permesso di creare policy (un workspace admin, secondo la docs). Il gruppo nella voce CAN_USE deve esistere: altrimenti cambia la variabile team_group. Output illustrativo.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/security/secrets/workspace-secret-scopes, https://docs.databricks.com/aws/en/admin/usage/budget-policies, https://docs.databricks.com/aws/en/admin/system-tables/billing -->
## Dove Sara si è scottata

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🚨 "Abbiamo un budget"
Manda email. Non è un tetto.
</div>
<div class="card" markdown="1">
#### ➕ Somme sbagliate
Le correzioni aggiungono righe RETRACTION e RESTATEMENT. Ha tolto il filtro sugli zeri e ha contato due volte.
</div>
<div class="card" markdown="1">
#### 🏷️ Tag mai arrivati
Una usage policy tagga solo l'uso serverless che parte dopo la modifica.
</div>
<div class="card" markdown="1">
#### 🔑 "Oscurato, quindi sicuro"
La redaction è best effort. Con i permessi sull'intero scope, chi legge uno li legge tutti.
</div>
</div>

<div class="joke" markdown="1">
Morale: il job più economico è quello che nessuno può far partire per sbaglio.
</div>

Note: Ogni card corrisponde a un comportamento documentato. Chiedi alla sala quale hanno già incontrato.

<!-- slide dark | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Mini quiz

1. Arriva una correzione in `system.billing.usage`. Come ottieni la quantità giusta?
2. Un budget standard può fermare la spesa?
3. Cosa serve per fare il deploy di una risorsa `cluster_policy`?

Note: Le risposte nella slide successiva.

<!-- slide light | eyebrow: 16 - Risposte | src: https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/account-settings/budgets, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Risposte

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
`SUM(usage_quantity)` e `HAVING ... != 0`: la retraction annulla l'originale.
</div>
<div class="card" markdown="1">
#### 2
No. Manda email. "Block usage" è solo per i budget Unity Gateway.
</div>
<div class="card" markdown="1">
#### 3
Il direct deployment engine (`bundle.engine: direct`), CLI 1.14.0 o successiva.
</div>
</div>

Altre cinque domande sono nella pagina di teoria.

Note: Il quiz completo da 5 domande con risposte è in theory.it.md.

<!-- slide dark | eyebrow: 17 - Badge | src: https://docs.databricks.com/aws/en/admin/usage/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Angelo Custode del Budget
- Sai spiegare e definire una compute policy, anche come risorsa di bundle.
- Sai rispondere a "quale job, chi, quando" dalle system table di billing.
- Sai tenere secret e identità fuori dai guai: scope, `run_as`, permessi.
- Prossimo: README del lab, la pagina di teoria, poi il modulo 12 (audit) e l'11 (CI/CD). Gigi ha finalmente ricevuto un'aureola (e un tag).
</div>

Note: Stessi risultati di module.yml.
