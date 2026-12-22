<!-- slide title | eyebrow: 14 - Operare -->
# Genie <span class="accent">e AI/BI</span>

Tabelle gold con cui si può parlare. Sistema i dati e le risposte si sistemano da sole.

Note: Circa 50 minuti. Prerequisiti: basi di Unity Catalog (02), gold del medallion (06), primo bundle (09). Tutti i dati sono sintetici. I nomi dei prodotti sono stati controllati nella documentazione live il 2026-12-22: cambiano in fretta, quando hai dubbi dì "controlla la pagina".

<!-- slide dark | eyebrow: Paradiso - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_VI -->
<p class="canto-verse">non ti fermar, se quella nol ti dice<br>che lume fia tra ’l vero e lo ’ntelletto.<br>Non so se ’ntendi: io dico di Beatrice;</p>

<small>Dante, Purgatorio VI, vv. 44-46</small>

**Rifacimento:** Se Genie sbaglia, cerca la radice:<br>chiarisci i nomi, e scrivi un buon commento,<br>e il vero arriva al manager, felice.

<small>*In breve: Beatrice è il lume tra il vero e l’intelletto, ma se Genie sbaglia la radice è nei dati: nomi chiari e commenti, e la risposta torna.*</small>

Citrinitas, l’alba dorata: Genie e AI/BI.

<!-- slide dark | eyebrow: 01 - Missione | src: https://docs.databricks.com/aws/en/genie-agents/best-practices -->
## La missione di Sara

<p class="mission">I manager di DataDevilAngel chiedono a Genie: "Quale negozio ha venduto di più la settimana scorsa?" Risponde in due secondi, con grande sicurezza, e il numero sembra strano. Sara apre la tabella gold. Colonne chiamate c1, c2 e amt_x. Nessun commento. Genie ha fatto del suo meglio.</p>

<div class="flow" markdown="1">
<span class="step">tabelle gold</span><span class="arrow">→</span><span class="step">?</span><span class="arrow">→</span><span class="step gold">un manager che si fida della risposta</span>
</div>

<div class="joke" markdown="1">
Gigi, lo script legacy, si offre di rispondere a tutte le domande con "42". È molto coerente.
</div>

Note: La lezione del modulo: la qualità delle risposte parte dal modello dei dati, non dalla chat. Lo scenario è inventato.

<!-- slide light | eyebrow: 02 - Nomi | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/release-notes/product/2026/july -->
## Come si chiama oggi Genie?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 💬 Genie One
Un'interfaccia semplificata per gli utenti di business per scoprire e usare i dati.
</div>
<div class="card" markdown="1">
#### 🧩 Genie Agents
Ambienti per dominio dove i team dati configurano dati affidabili, metriche e regole di business. Questa è la **tua** parte.
</div>
<div class="card" markdown="1">
#### 🧑‍💻 Genie Code
L'assistente AI per codice e dati, per chi sviluppa dentro il workspace.
</div>
</div>

- **I Genie Spaces ora si chiamano Genie Agents** (release note di luglio 2026). La documentazione dice che le funzionalità non cambiano.
- Vecchi tutorial, nomi di API e alcune chiavi del bundle dicono ancora "space".

<div class="callout tip" markdown="1">
"AI/BI" è ancora il nome della sezione della documentazione che raggruppa dashboard, Genie Agents, Unity Catalog semantics e Genie One.
</div>

Note: Non insegnare "AI/BI Genie" come nome di prodotto: la pagina di Genie non lo usa. Genie Code è il nuovo nome del Databricks Assistant (release note di marzo 2026, vedi docs/FACTS.md).

<!-- slide light | eyebrow: 03 - Come funziona | src: https://docs.databricks.com/aws/en/genie-agents/ -->
## Un Genie Agent è una chat curata

<div class="flow" markdown="1">
<span class="step">tabelle, viste, metric view UC</span><span class="arrow">→</span><span class="step gold">Genie Agent</span><span class="arrow">→</span><span class="step">risposte in linguaggio naturale + SQL</span>
</div>

Un team dati cura l'agent con:

- dataset registrati in Unity Catalog
- query SQL di esempio
- espressioni SQL per il significato di business
- istruzioni testuali

<div class="callout tip" markdown="1">
Il primo punto lo fai prima che qualcuno apra la chat. È anche quello che conta di più (slide dopo).
</div>

Note: L'utente di business ha bisogno di SELECT sulle tabelle collegate e di CAN VIEW o CAN RUN sull'agent (pagina set-up). Per crearlo serve un SQL warehouse pro o serverless.

<!-- slide light | eyebrow: 04 - Preparare | src: https://docs.databricks.com/aws/en/genie-agents/best-practices -->
## I commenti sono il miglioramento più economico

La documentazione: descrizioni di qualità di tabelle e colonne in Unity Catalog sono fondamentali per l'accuratezza.

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😶 Prima
`gold_t7`
`c1`, `c2`, `amt_x`

Nessun commento.
</div>
<div class="card" markdown="1">
#### 😇 Dopo
`gold_orders`
`store_id`, `order_date`, `order_total_eur`

Ognuna con un commento di una riga: unità, tasse, cosa è escluso.
</div>
</div>

- Nomi e descrizioni chiari aiutano a ottenere buone risposte. Controlla ogni descrizione generata dall'AI prima di tenerla.
- Le modifiche fatte dentro l'agent non sovrascrivono i metadati di Unity Catalog.

Note: Convenzioni di naming oltre "chiaro" non sono definite dalla documentazione. La nostra regola del lab: parole di business, unità nel nome, un solo significato per colonna. Dì che è nostra.

<!-- slide light | eyebrow: 05 - Forma | src: https://docs.databricks.com/aws/en/genie-agents/best-practices, https://docs.databricks.com/aws/en/genie-agents/set-up, https://docs.databricks.com/aws/en/genie-agents/tune-quality -->
## Dai a Genie una scrivania piccola e pulita

| Cosa dice la documentazione | Numero |
|---|---|
| Tabelle, viste o metric view per agent | fino a 50 |
| Buona pratica | cinque tabelle o meno, meno colonne |
| Istruzioni per agent | 100 |

- Fai join in anticipo o de-normalizza con viste o metric view per togliere le ambiguità.
- Nascondi le colonne che l'agent non serve.
- Warehouse: pro o serverless; serverless consigliato per le prestazioni.

<div class="joke" markdown="1">
Scrivania in disordine, assistente confuso. Perfino un angelo perde l'aureola.
</div>

Note: Limiti letti il 2026-12-22. Possono cambiare: fai controllare la pagina set-up.

<!-- slide light | eyebrow: 06 - Metric view | src: https://docs.databricks.com/aws/en/uc-semantics/metric-views/, https://docs.databricks.com/aws/en/uc-semantics/metric-views/create -->
## Definisci "fatturato" una volta sola

Una **metric view** separa misure e dimensioni: definisci la metrica una volta, la raggruppi come vuoi in fase di query.

```sql
CREATE OR REPLACE VIEW revenue_metrics
WITH METRICS LANGUAGE YAML AS $$
version: 1.1
source: main.genie_lab_dev.gold_orders
dimensions:
  - name: Order Month
    expr: DATE_TRUNC('MONTH', order_date)
measures:
  - name: Total Revenue
    expr: SUM(order_total_eur)
$$
```

- Lo YAML sta tra i delimitatori `$$`. `fields` è un sinonimo di `dimensions` nella documentazione.
- Per crearla serve un Databricks Runtime recente o uno SQL warehouse: controlla la pagina create.

Note: Le metric view ora stanno sotto "Unity Catalog semantics". Due funzioni sono Beta (join in fase di query, relazioni tra metric view): non le usiamo. La view del lab usa un normale `joins` dentro lo YAML.

<!-- slide dark | eyebrow: 07 - Query | src: https://docs.databricks.com/aws/en/uc-semantics/metric-views/query -->
## MEASURE() oppure niente

<div class="terminal" markdown="1">
SELECT `Order Month`, MEASURE(`Total Revenue`)

FROM revenue_metrics GROUP BY ALL;
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ✅ Regola
Le misure in una query usano `MEASURE`.
</div>
<div class="card" markdown="1">
#### 🚫 Regola
`SELECT *` non è supportato su una metric view.
</div>
<div class="card" markdown="1">
#### 🔌 Dove
SQL editor, notebook, dashboard, Genie Agents, alert, JDBC/ODBC.
</div>
</div>

Note: Nelle dashboard la documentazione dice che MEASURE() viene applicata in automatico e i metadati (sinonimi, nomi visualizzati, formati) compaiono nell'interfaccia.

<!-- slide light | eyebrow: 08 - Dashboard | src: https://docs.databricks.com/aws/en/dashboards/, https://docs.databricks.com/aws/en/dashboards/limits -->
## Le dashboard AI/BI in un minuto

- Creazione assistita dall'AI, una libreria di visualizzazioni, bozze su cui collaborare, poi **pubblichi**.
- I dataset arrivano da tabelle, viste o query personalizzate.
- Le dashboard pubblicate si possono condividere con le persone dell'account, anche senza accesso al workspace.
- Gestibili come codice con le Declarative Automation Bundles (documentazione, "Automate and integrate").

| Limite documentato | Valore |
|---|---|
| Pagine per dashboard | 15 |
| Dataset per dashboard | 100 |
| Widget per pagina | 100 |
| Righe di tabella mostrate | 100.000 |

Note: Pagina dei limiti aggiornata il 25 nov 2026 secondo la documentazione. La maggior parte dei grafici mostra fino a 15.000 righe. La scelta dei permessi dati alla pubblicazione (condivisi o individuali) è nella documentazione sulla condivisione: leggila prima di pubblicare.

<!-- slide light | eyebrow: 09 - Quale usare | src: https://docs.databricks.com/aws/en/ai-bi/concepts -->
## Dashboard o Genie?

La documentazione li chiama due esperienze di prodotto complementari.

| | Dashboard | Genie Agent |
|---|---|---|
| Conosci già le domande | ✅ | |
| Le persone fanno domande nuove | | ✅ |
| Stessa immagine per tutti | ✅ | |
| Servono tabelle e metriche curate | sì | sì |

<div class="callout tip" markdown="1">
Regola pratica nostra (non della documentazione): una domanda che si fa ogni lunedì è un riquadro di dashboard. Una domanda fatta una volta è una chat.
</div>

<div class="joke" markdown="1">
Le dashboard sono le sacre pergamene. Genie è chiedere al coro.
</div>

Note: Le righe della tabella sono una nostra sintesi delle due esperienze, non una tabella della documentazione.

<!-- slide light | eyebrow: 10 - Bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Cosa può deployare oggi un bundle

| Chiave YAML | Cos'è | CLI indicata nella pagina |
|---|---|---|
| `dashboards` | dashboard AI/BI (`.lvdash.json`) | 0.232.0 (campi) |
| `genie_spaces` | Genie space (vecchio nome) | 1.3.0 |
| `genie_agents` | Genie Agent (nuovo nome) | 1.29.0 |

- Entrambe le chiavi Genie sono nella tabella delle risorse della documentazione. La pagina non dice quale sostituisce l'altra: **controllala** prima di scegliere.
- Le risorse Genie richiedono il deployment engine `direct` (modulo 09 e FACTS).
- Metric view e tabelle si creano con SQL (un job), non con una chiave di risorsa dedicata in questo lab.

<div class="callout warn" markdown="1">
Lo schema della nostra CLI locale (v1.14.0) conosce `genie_spaces` ma non `genie_agents`. CLI vecchia, chiavi vecchie.
</div>

Note: Versioni rilette parola per parola sulla pagina delle risorse il 2026-12-22 (campi dashboard 0.232.0, genie_spaces 1.3.0, genie_agents 1.29.0). La pagina è lunga e cambia: riaprila prima di promettere una CLI minima.

<!-- slide light | eyebrow: 11 - Generate | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Non scrivere il JSON a mano

<div class="flow" markdown="1">
<span class="step">costruisci nella UI</span><span class="arrow">→</span><span class="step">bundle generate</span><span class="arrow">→</span><span class="step">review in Git</span><span class="arrow">→</span><span class="step gold">deploy</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle generate dashboard --existing-id <id> --profile <your-profile>

$ databricks bundle generate genie-space --existing-id <id> --profile <your-profile>
</div>

- Scrive lo YAML della risorsa in `resources` e il file di definizione (`*.lvdash.json`, `*.geniespace.json`) in `src`.
- Senza binding, il deploy crea un oggetto **nuovo**, non aggiorna. `--bind` è elencato per `generate dashboard`; per `genie-space` la pagina non elenca `--bind`: usa `bundle deployment bind` (vedi la pagina).

Note: Nomi dei sottocomandi dalla pagina bundle-commands. La pagina non indica una versione CLI. Il comando "genie-space" nella descrizione parla di Genie agent: è la stessa cosa, con il nuovo nome.

<!-- slide dark | eyebrow: 12 - Guardalo in azione | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Il ciclo del lab

<div class="flow" markdown="1">
<span class="step">deploy del job</span><span class="arrow">→</span><span class="step">run</span><span class="arrow">→</span><span class="step">crea agent + dashboard</span><span class="arrow">→</span><span class="step gold">generate + deploy</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle run build_gold -t dev --profile <your-profile>

*Built gold_orders (2000 rows), gold_stores (4 rows) and view revenue_metrics*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle summary -t dev --profile <your-profile>

*(elenca il job e le risorse generate)*
</div>
{: .fragment }

Note: Gli output attesi sono scritti dal codice e dalla documentazione, non da una esecuzione. Se la chiave Genie viene rifiutata, la CLI è troppo vecchia: dillo e prosegui con la dashboard.

<!-- slide light | eyebrow: 13 - Costi | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/release-notes/product/2026/july -->
## Limiti e costi: solo quello che dice la documentazione

- L'uso di Genie One e Genie Agents da parte degli utenti è **gratuito fino al 31 gennaio 2027**. I service principal sono esclusi e vengono fatturati.
- Genie Code è a consumo, con una quota gratuita mensile per utente (pagina Genie).
- I Genie Agents richiedono uno SQL warehouse pro o serverless: quel calcolo è un altro discorso.
- Cosa succede ai prezzi dopo il 31 gennaio 2027: **non indicato**.

<div class="callout warn" markdown="1">
Non promettere un prezzo. Rileggi la pagina di Genie il giorno in cui pianifichi il rollout.
</div>

Note: Letto il 2026-12-22. Le release note di luglio contengono anche una correzione di fatturazione e voci su budget e uso gratuito che si leggono in modo diverso tra loro (15 vs 21 luglio): leggile prima di contare sui budget per Genie. Cita la pagina, mai un numero a memoria.

<!-- slide light | eyebrow: 14 - Trappole | src: https://docs.databricks.com/aws/en/genie-agents/best-practices, https://docs.databricks.com/aws/en/genie-agents/set-up, https://docs.databricks.com/aws/en/genie-agents/tune-quality, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Dove Sara si è scottata

- **Niente commenti, nomi criptici.** Genie tira a indovinare, e le ipotesi suonano sicure.
- **Cinquanta tabelle in un solo agent.** La documentazione dice cinque o meno.
- **Row filter su una tabella.** L'intera tabella esce dal prompt matching (i column mask escludono solo le colonne mascherate).
- **Fidarsi delle descrizioni scritte dall'AI** senza leggerle.
- **SELECT mancante** per l'utente finale: non vede nulla, o un errore.
- **`bundle generate` senza binding**, poi deploy: compare un secondo oggetto (`--bind` per le dashboard, `bundle deployment bind` negli altri casi).
- **CLI vecchia, chiave nuova:** `genie_agents` rifiutata dallo schema.

Note: Comportamento di row filter e mask, permessi utente e nota su bind vengono dalle pagine set-up, tune-quality e bundle-commands. Il "le ipotesi suonano sicure" del primo punto è una nostra osservazione, non della documentazione.

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/genie-agents/best-practices -->
## Mini quiz

1. Come si chiamano ora i Genie Spaces?
2. Cita due cose che fai in Unity Catalog per aiutare Genie a rispondere bene.
3. Cosa deve usare una query su una metric view per le misure?
4. Quale comando trasforma una dashboard esistente in file del bundle?

<div class="callout tip" markdown="1">
Risposte nella slide dopo. Prima prova tu.
</div>

Note: Due minuti a coppie.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/uc-semantics/metric-views/query, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Risposte al quiz

1. Genie Agents (release note di luglio 2026).
2. Per esempio: commenti a tabelle e colonne, nomi di colonna chiari, poche tabelle, una metric view per pre-unire e definire le misure.
3. La funzione `MEASURE`. `SELECT *` non è supportato.
4. `databricks bundle generate dashboard --existing-id <id>` (`--bind` collega la dashboard, così il deploy la aggiorna invece di crearne una copia).

Note: Per la domanda 2 accetta due qualsiasi dalla pagina best-practices.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
<div class="badge-slide" markdown="1">
### 🏅 Badge sbloccato: Sussurratore di Genie
- Sai nominare la famiglia Genie di oggi e cosa è cambiato rispetto ai Genie spaces.
- Sai preparare tabelle gold e una metric view perché Genie risponda bene.
- Sai dire quali risorse deploya un bundle e generarne i file.
- Prossimo passo: il lab e la pagina di teoria.
</div>
