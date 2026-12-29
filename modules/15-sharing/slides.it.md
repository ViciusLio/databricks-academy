<!-- slide title | eyebrow: 15 - Operare -->
# Condividere: <span class="accent">la via del ritorno</span>

I dati e il sapere escono dalla torre. Condividi una tabella gold, documentala e dai agli altri team un template.

Note: Circa 50 minuti. Prerequisiti: Unity Catalog (02), gold medallion (06), bundle (09, 10), Genie e dashboard (14). Tutti i dati sono sintetici. Oggi le pagine dei docs su Delta Sharing si intitolano "OpenSharing" e i percorsi URL dicono ancora delta-sharing: i nomi cambiano, quindi di' "guardiamo la pagina" quando non sei sicuro. I fatti sono stati letti sui docs live il 2026-12-22.

<!-- slide dark | eyebrow: Il Ritorno - Canto 6 | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_I -->
## Canto 6: la via del ritorno

<p class="mission">Veramente quant’io del regno santo<br>ne la mia mente potei far tesoro,<br>sarà ora materia del mio canto.</p>

*Dante, Paradiso, canto I, versi 10-12.*

<div class="joke" markdown="1">
**Rifacimento:** Quel che serbai nel gold è condiviso:<br>un buon modello per chi viene dopo,<br>ogni colonna ha il suo senso preciso.

*In breve: Il tesoro nel gold si condivide, con un template per chi viene dopo e un significato preciso per ogni colonna.*
</div>

Stadio: **rubedo**, il rossore. Nella tradizione, l'Opera è compiuta quando torna nel mondo. Qui: condividere quello che hai costruito.

Note: 20 secondi. Il verso è stato copiato da it.wikisource.org (Paradiso I, versi 10-12). Il rifacimento è nostro e non contiene affermazioni tecniche.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/delta-sharing/ -->
## La missione di Sara

<p class="mission">Un team partner di DataDevilAngel vuole la tabella gold degli ordini. Sara gli manda un CSV ogni lunedì. Un altro team vuole costruire la sua pipeline "come quella di Sara", e Sara spiega la struttura delle cartelle a voce, ogni volta, a ogni persona.</p>

<div class="flow" markdown="1">
<span class="step">tabella gold + un bundle</span><span class="arrow">→</span><span class="step">?</span><span class="arrow">→</span><span class="step gold">persone che si arrangiano da sole</span>
</div>

<div class="joke" markdown="1">
Gigi, lo script legacy, si candida a sistema di condivisione aziendale. "Condivide" copiando il file in tre posti e dimenticando quali.
</div>

Note: Lo scenario è inventato. La lezione: condividere è un prodotto a sé (accessi, documentazione, un modo per partire), non un favore fatto a mano.

<!-- slide light | eyebrow: 02 - Nomi | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/opensharing/ -->
## Un'idea, due tipi di recipient

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏢 Databricks-to-Databricks
Il recipient ha un workspace su un metastore Unity Catalog. **Nessun token né file di credenziali**: i dati condivisi compaiono nel suo workspace.
</div>
<div class="card" markdown="1">
#### 🌍 Open sharing
Chiunque abbia un client che parla il protocollo. Accesso con **bearer token** (file di credenziali più link di attivazione) o federazione OIDC.
</div>
</div>

- I docs ora chiamano la piattaforma **OpenSharing**. I percorsi URL `/delta-sharing/` e alcuni nomi di eventi di audit tengono il vecchio nome.
- Serve un workspace con Unity Catalog per **gestire** share e recipient con UC. La FAQ dice che non serve UC per condividere o consumare.

<div class="callout tip" markdown="1">
Termini: il **provider** condivide, uno **share** è il gruppo di asset con un nome, un **recipient** è l'oggetto che rappresenta chi riceve.
</div>

Note: Condivisione di notebook, volumi e modelli AI solo Databricks-to-Databricks (pagina overview). L'email sharing è Beta: non insegnarlo come GA.

<!-- slide light | eyebrow: 03 - Cosa | src: https://docs.databricks.com/aws/en/delta-sharing/create-share -->
## Cosa può stare in uno share?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📊 Dati
Tabelle e partizioni, streaming table, viste, materialized view, metric view, interi schemi.
</div>
<div class="card" markdown="1">
#### 📁 File e codice
Volumi, notebook, UDF Python.
</div>
<div class="card" markdown="1">
#### 🧠 Asset AI
Modelli AI, Genie Agents e altro, secondo la pagina.
</div>
</div>

- **Un solo metastore per share.** Uno share contiene asset di un solo metastore Unity Catalog.
- I privilegi restano tuoi: se perdi SELECT su una tabella condivisa, il recipient perde l'accesso.

Note: L'elenco è quello della pagina create-share al 2026-12-22 (cita anche tabelle Iceberg gestite, foreign table, agent skill e FeatureSpec). Ricontrolla prima di promettere un tipo: l'elenco cresce. Alcuni tipi richiedono un recipient Databricks-to-Databricks.

<!-- slide dark | eyebrow: 04 - Guardalo accadere | src: https://docs.databricks.com/aws/en/delta-sharing/create-share, https://docs.databricks.com/aws/en/delta-sharing/create-recipient, https://docs.databricks.com/aws/en/delta-sharing/grant-access -->
## Quattro istruzioni

<div class="flow" markdown="1">
<span class="step">CREATE SHARE</span><span class="arrow">→</span><span class="step">ADD TABLE</span><span class="arrow">→</span><span class="step">CREATE RECIPIENT</span><span class="arrow">→</span><span class="step gold">GRANT</span>
</div>

<div class="terminal" markdown="1">
CREATE SHARE IF NOT EXISTS orders_gold_share COMMENT "Gold orders, synthetic";

ALTER SHARE orders_gold_share ADD TABLE main.gold_sales.store_order AS gold_sales.store_order;
</div>
{: .fragment }

<div class="terminal" markdown="1">
CREATE RECIPIENT IF NOT EXISTS partner_team USING ID '&lt;sharing-identifier&gt;';

GRANT SELECT ON SHARE orders_gold_share TO RECIPIENT partner_team;
</div>
{: .fragment }

Note: Sintassi dalle tre pagine dei docs (create-share, create-recipient, grant-access). SELECT è l'unico privilegio che puoi dare su uno share. Il sharing identifier del recipient (cloud:region:uuid) lo fornisce il recipient: `SELECT CURRENT_METASTORE();` dal suo lato. Per un recipient open con token, leggi la pagina create-recipient per la forma esatta: non la insegniamo a memoria. `AS gold_sales.store_order` espone la tabella con un nome fisso qualificato con lo schema (pagina ALTER SHARE), così il recipient non vede il prefisso dev.

<!-- slide light | eyebrow: 05 - Chi può | src: https://docs.databricks.com/aws/en/delta-sharing/create-share, https://docs.databricks.com/aws/en/delta-sharing/create-recipient, https://docs.databricks.com/aws/en/delta-sharing/grant-access -->
## Chi può fare cosa

| Passo | I docs chiedono |
|---|---|
| Creare uno share | `CREATE SHARE` sul metastore |
| Metterci una tabella | owner dello share, più `USE CATALOG`, `USE SCHEMA`, `SELECT` sulla tabella |
| Creare un recipient | metastore admin, oppure `CREATE RECIPIENT` |
| Dare lo share | metastore admin, oppure (`USE SHARE` e `SET SHARE PERMISSION`, o owner dello share) e (`USE RECIPIENT` o owner del recipient) |

<div class="callout tip" markdown="1">
Storico: le tabelle condivise da compute con Databricks Runtime 16.2 o superiore hanno `WITH HISTORY` di default. Le versioni precedenti usano `WITHOUT HISTORY`.
</div>

Note: Leggi le frasi esatte sui privilegi nelle pagine prima di un audit. Streaming table: WITH HISTORY non ha effetto (pagina D2D).

<!-- slide light | eyebrow: 06 - L'altro lato | src: https://docs.databricks.com/aws/en/opensharing/read-data-databricks, https://docs.databricks.com/aws/en/opensharing/recipient, https://docs.databricks.com/aws/en/delta-sharing/create-share -->
## Il recipient la monta come catalog

<div class="terminal" markdown="1">
CREATE CATALOG IF NOT EXISTS partner_orders USING SHARE &lt;provider-name&gt;.orders_gold_share;
</div>

- Il recipient ha bisogno di `USE PROVIDER` per vedere provider e share, e di `CREATE CATALOG` per creare il catalog (oppure è metastore admin).
- Per leggere una tabella condivisa serve `SELECT`. Gli utenti hanno solo lettura.
- **Revocare** ferma i nuovi accessi: `REVOKE SELECT ON SHARE ... FROM RECIPIENT ...`. I cloud token già emessi restano validi fino a un'ora.
- I bearer token dell'open sharing valgono al massimo un anno e il file di credenziali si scarica una volta sola.

Note: Tutto da pagine recipient, read-data-databricks e create-share. Audit: gli eventi di sharing sono nella system table di audit (modulo 12), vedi la pagina di audit di OpenSharing.

<!-- slide light | eyebrow: 07 - Documenta | src: https://docs.databricks.com/aws/en/comments/, https://docs.databricks.com/aws/en/database-objects/tags -->
## Una tabella condivisa che si spiega da sola

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📝 Commenti
Su ogni oggetto securable e sulle colonne. Li legge chi ha `BROWSE`. Controlla i suggerimenti generati dall'AI prima di tenerli.
</div>
<div class="card" markdown="1">
#### 🏷️ Tag
Chiave e valore su catalog, schema, tabelle, colonne e altro. Servono `APPLY TAG` più `USE SCHEMA` e `USE CATALOG`, oppure essere owner.
</div>
</div>

<div class="terminal" markdown="1">
ALTER TABLE main.gold_sales.store_order ALTER COLUMN order_total_eur COMMENT 'Total in euro, tax included';
</div>
{: .fragment }

<div class="callout warn" markdown="1">
Salvare un commento esegue un ALTER, che può disturbare pipeline e job che leggono la tabella.
</div>

Note: Limiti dei tag nei docs: 50 per oggetto, chiavi e valori fino a 256 caratteri. Il markdown in un commento si vede in Catalog Explorer, non nell'output di DESCRIBE.

<!-- slide light | eyebrow: 08 - Certified | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data, https://docs.databricks.com/aws/en/uc-semantics/domains -->
## "Certified" è un tag, non un timbro

<div class="terminal" markdown="1">
SET TAG ON TABLE main.gold_sales.store_order `system.certification_status` = `certified`;
</div>

- La chiave è il governed tag di sistema `system.certification_status`. Valori: `certified` o `deprecated`.
- Serve `ASSIGN` su quel governed tag, più `APPLY TAG`, `USE SCHEMA` e `USE CATALOG`.
- **Domains e subdomains** raggruppano gli asset per scopo di business nella pagina Discover, costruiti sui governed tag.

<div class="joke" markdown="1">
Una tabella certified non è una tabella passata dal sacerdote. È passata da un data owner.
</div>

Note: La battuta non contiene affermazioni. Sintassi di ricerca nella pagina: `type:table certificationStatus:certified`. L'API REST dei domini è Public Preview e i nuovi domini partono come bozza: dillo se insegni i domini.

<!-- slide light | eyebrow: 09 - Self-service | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/dashboards/ -->
## Per chi non scrive SQL

<div class="flow" markdown="1">
<span class="step">gold documentato</span><span class="arrow">→</span><span class="step">Genie Agent</span><span class="arrow">→</span><span class="step gold">una manager che si risponde da sola</span>
</div>

- **Genie One** permette agli utenti di business di esplorare dashboard AI/BI e dati. I **Genie Agents** li configurano i team dati.
- Dashboard: le dashboard AI/BI pubblicate sono l'altra strada self-service.
- Tutto su Genie, metric view e dashboard è nel **modulo 14**. Qui non lo ripetiamo: rimando.

<div class="callout tip" markdown="1">
Buoni commenti aiutano due volte: li legge Genie, e li legge il prossimo ingegnere.
</div>

Note: Beatrice, nella nostra storia, è Genie. La storia è cornice: i fatti sono sulla pagina Genie. I Genie Agents compaiono anche nell'elenco degli asset condivisibili (pagina create-share): guarda le condizioni.

<!-- slide light | eyebrow: 10 - Bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Cosa deploya un bundle per lo sharing

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ✅ Nel bundle
`jobs` che costruiscono la tabella, `schemas`, `volumes`, `dashboards`, `genie_spaces`, `genie_agents`.
</div>
<div class="card" markdown="1">
#### 🖱️ SQL, UI, CLI
Share, recipient, grant sugli share. Nell'elenco delle risorse al 2026-12-22 non c'è una chiave `share` o `recipient`.
</div>
</div>

- Quindi il lab tiene le istruzioni dello share in un **file SQL**, versionato accanto al bundle, eseguito da una persona o da un job.
- Prima di fidarti di una chiave, chiedi alla CLI: `databricks bundle schema`.

Note: Elenco risorse riletto il 2026-12-22 (44 chiavi, vedi docs/FACTS.md). La risorsa `catalogs` ha campi per un catalog OpenSharing (nomi di provider e share) secondo un riassunto della pagina: UNVERIFIED, non insegnato. Requisiti del direct engine per alcune chiavi: moduli 10 e 14.

<!-- slide light | eyebrow: 11 - Template | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
## Scrivi la struttura una volta sola

<div class="flow" markdown="1">
<span class="step">databricks_template_schema.json</span><span class="arrow">+</span><span class="step">template/</span><span class="arrow">→</span><span class="step gold">bundle init</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle init &lt;path-or-git-url-of-your-template&gt; --profile &lt;your-profile&gt;
</div>
{: .fragment }

- I template custom usano il templating Go. Il file schema fa le domande (properties, default, messaggi).
- Con un URL Git il file schema deve stare nella radice.
- Gli admin possono puntare una cartella del workspace a template custom (Settings, Development).

Note: Sintassi dalla pagina templates. I dettagli del modulo 10 (template) non si ripetono. Flag come `--branch` o `--output-dir` non sono in quella pagina: guarda `databricks bundle init --help` prima di insegnarli.

<!-- slide light | eyebrow: 12 - Persone | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/, https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews -->
## La parte umana (la nostra pratica)

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📖 Runbook
Una pagina: cosa fa il job, di chi è, cosa fare alle 3 di notte.
</div>
<div class="card" markdown="1">
#### 🧭 Onboarding
Chi arriva: `bundle init` dal template, deploy su dev, apre una PR.
</div>
<div class="card" markdown="1">
#### 👀 Peer review
Le modifiche a bundle e share passano da una pull request.
</div>
</div>

- Queste tre sono **una nostra raccomandazione**, non una regola dei docs. I docs coprono gli strumenti: CI/CD con i bundle (modulo 11) e le review delle pull request su GitHub.

<div class="joke" markdown="1">
Il miglior runbook è quello che Gigi non può cancellare, perché Gigi non sa leggere.
</div>

Note: Sii onesto in aula: le pratiche umane sono opinione. I fatti dei docs sono solo la pagina CI/CD e quella sulle review di GitHub.

<!-- slide light | eyebrow: 13 - Trappole | src: https://docs.databricks.com/aws/en/delta-sharing/create-share, https://docs.databricks.com/aws/en/comments/, https://docs.databricks.com/aws/en/database-objects/tags -->
## Dove Sara si è scottata

- **Ha perso il proprio SELECT** sulla tabella: anche il recipient ha perso l'accesso.
- **Ha revocato uno share** pensando fosse istantaneo: i token cloud già emessi vivono fino a un'ora.
- **Share tra metastore diversi:** uno share ne contiene uno solo.
- **Refuso in un commento** salvato su una tabella molto usata: un ALTER è partito sotto un job vivo.
- **Chiave di tag con un trattino:** i docs vietano alcuni caratteri nelle chiavi.
- **Ha scritto il template** e non ha mai lanciato `bundle init` su di esso. Il bug l'ha trovato il primo utente.

Note: Ogni punto corrisponde a un'affermazione in sources.yml. L'ultimo è una nostra pratica, non una regola dei docs.

<!-- slide light | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/delta-sharing/grant-access -->
## Mini quiz

1. Che differenza c'è tra un recipient Databricks-to-Databricks e uno open?
2. Qual è l'unico privilegio che puoi dare su uno share?
3. Da quanti metastore può attingere uno share?
4. Quale chiave di tag marca una tabella come certified?
5. La pagina delle risorse elenca una chiave di bundle per gli share?

<div class="callout tip" markdown="1">
Le risposte nella slide dopo. Prima prova tu.
</div>

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/delta-sharing/grant-access, https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Risposte al quiz

1. D2D richiede un workspace Unity Catalog e nessun token. Open usa un bearer token o federazione OIDC.
2. `SELECT`.
3. Uno.
4. `system.certification_status`, valore `certified`.
5. No (verificato 2026-12-22): share e recipient stanno in SQL, UI e CLI.

Note: La domanda 5 dipende dal tempo: riapri la pagina e lo schema del bundle prima di rispondere in aula.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Costruttore di Ponti
- Sai creare uno share, un recipient e un grant in SQL.
- Sai documentare e certificare un data product come descrivono i docs.
- Sai dare agli altri team un template di bundle.
- Prossimo passo: il lab e la pagina di teoria.
</div>
