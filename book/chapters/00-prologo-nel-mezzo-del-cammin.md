---
kind: chapter
ref: P
label: Prologo
part: Prologo: la selva oscura
title: Nel mezzo del cammin di nostra pipeline
stage: prima materia
modules: 00, 01
status: bozza di Fase 1 (nessuna revisione indipendente ancora)
shelf_life: Nomi dei tipi di compute, limiti del serverless, stato della Free Edition. Rischio alto. Riguardare per prime le note sulla Free Edition e sui limiti serverless.
---

<div class="epigraph" markdown="1">

*Nel mezzo del cammin di nostra vita*
*mi ritrovai per una selva oscura,*
*ché la diritta via era smarrita.*

<span class="cite">Dante, Inferno I 1-3</span>[^dante1]

<div class="remake" markdown="1">

**Rifacimento.**
*Tra login e profili, selva oscura;*
*poi validate, deploy: il job di prova;*
*e con destroy, pulita è la radura.*

<span class="cite">In breve: dalla selva di login e profili alla radura, con un job di prova. Terzina nostra, stato `draft`.</span>[^canti]

</div>

</div>

<div class="station" id="s-p-1">Stazione P.1 · modulo 00 · Il primo giorno</div>

## Lunedì

Il primo lunedì di Sara a DataDevilAngel comincia con un badge, un portatile nuovo e una cartella che si chiama `final_v2_DEFINITIVO`. Nella cartella c'è un file. Il file si chiama Gigi.

Nessuno sa dire chi l'abbia scritto. Tutti sanno che gira ogni notte da nove anni e che, se si ferma, qualcuno riceve una telefonata. Chi ha lasciato il lavoro prima di lei ha scritto nel passaggio di consegne una riga sola: "Non toccare Gigi". Sara la legge due volte. Poi apre il portatile, perché è lunedì e i portatili sono lì per questo.

Il portatile ha un browser. Il browser ha una pagina di Databricks. La pagina ha, a occhio, trecento cose cliccabili e nessuna che dica dove si trova lei.

Questo è il capitolo sul dove: dove gira il tuo codice e dove stanno i tuoi dati. Non è una domanda da filosofi. È la prima che ti fanno quando qualcosa va storto, e di solito la fanno alle tre di notte.

## La domanda

Sara fa quello che fa chiunque il primo giorno: lancia una query per vedere se funziona. Una tabella di esempio, dieci righe, un clic. Funziona. Per un attimo si sente un'ingegnera.

Chi guida il team passa dietro la sua scrivania, guarda lo schermo e fa due domande.

"Questa query dove è girata?"

"E i dati dove stanno?"

Sara apre la bocca. Le viene in mente una risposta sola, ed è la risposta che hanno tutti: "Nel cloud."

È una risposta vera e non serve a niente. È come dire che l'auto va "su strada" a chi ti chiede se il serbatoio è pieno.

Quello che segue è la risposta che Sara avrebbe voluto avere. Serve una mappa, e la mappa ha pochi posti.

## Il tentativo di Gigi

Sara fa la cosa ragionevole: cerca la risposta nel codice. Apre Gigi.

Gigi è lungo. I commenti sono di tre epoche diverse, e uno dice solo `NON CAMBIARE`, senza dire cosa. A metà c'è un percorso scritto a mano, con il nome di un server che a nessuno dice più niente. Gigi sa dove gira, nello stesso modo in cui un pesce sa dov'è l'acqua: benissimo, e senza saperlo spiegare.

Sara richiude il file con cautela, come si chiude la porta di una stanza dove dorme qualcuno. Il codice di Gigi non le dirà dove sta il suo calcolo. Questa informazione non sta nel codice, sta nella piattaforma, e bisogna imparare a leggerla.

<div class="station" id="s-p-2">Stazione P.2 · modulo 01 · La mappa</div>

## Chi sta dentro cosa

Si parte dal contenitore più grande. Si chiama **account** ed è il livello più alto: qui si gestiscono le identità e gli accessi, i workspace, i metastore di Unity Catalog e l'utilizzo (fatturazione, regole, controlli).[^account] Un account può contenere più workspace e più metastore.

Il **workspace** è la stanza dove si lavora davvero. Ci si carica un file, ci si esplora una tabella, si schedula un job, si addestra un modello.[^workspace] È la pagina che Sara ha aperto stamattina.

I dati non vivono nel workspace. Vivono sotto il **metastore** di Unity Catalog, e la documentazione dice una cosa comoda: un metastore può essere collegato a più workspace della stessa region, che così vedono gli stessi dati.[^metastore] Un dato, più stanze che lo guardano. Per indirizzarlo si usano tre nomi, uno dentro l'altro, nell'ordine `catalog.schema.oggetto`.[^tre-livelli]

Quindi, in due righe: l'account contiene i workspace; i workspace guardano i dati attraverso un metastore; i dati hanno un indirizzo a tre pezzi.

Sara si segna la frase sul retro di un volantino aziendale. Poi, siccome non è la risposta alla domanda ("dove è girata?"), continua a leggere.

## La plancia e la sala macchine

Qui serve un'immagine, e la prendiamo in prestito dalla marina. È un'analogia nostra, la documentazione non la usa: l'importante è che regga.

Databricks ha una **plancia** e una **sala macchine**.

La plancia si chiama **control plane**. Sono i servizi che Databricks gestisce per te nel suo account, e l'applicazione web, cioè la pagina che Sara ha davanti, ne fa parte.[^control] Quando clicchi, stai parlando con la plancia.

La sala macchine si chiama **compute plane**. È il posto dove i dati vengono davvero elaborati. E qui la mappa si divide in due, perché le sale macchine sono due.[^plane]

- Il **serverless compute plane** sta nell'account Databricks. Non crei niente e non gestisci niente: le risorse le alloca Databricks, e nel tuo account cloud non compare nulla.[^serverless-no-prov]
- Il **classic compute plane** sta nel tuo account cloud. Le risorse sono tue, le vedi nel tuo account, le configuri tu.

![La mappa a due piani: plancia, due sale macchine, i dati](../figures/ch01-mappa-due-piani.svg)

La figura ha un difetto onesto: è uno schema. Mostra chi sta dove, non quanto è grosso o quanto costa. Per quelli servono altre pagine, e le trovi più avanti.

Una nota di metodo, prima di andare avanti. Le due sale macchine sono due scelte diverse, e per rispondere a chi ti interroga conta sapere quale hai scelto. La mappa non ti dice dove sei. Ti dice dove cercare.

Con questa mappa la prima domanda ha una risposta di una riga. La query di Sara è girata in una sala macchine, e a seconda di quale, sta nel suo account o in quello di Databricks. Per sapere quale, guarda il tipo di compute che ha usato. Se non lo sa, la prima cosa da imparare è dove si legge.

## Dove stanno davvero i dati

La seconda domanda ("e i dati dove stanno?") ha una trappola, ed è la più comune.

Il workspace ha un suo storage, e dentro ci sono cose che si dividono in due famiglie. Da una parte i file del workspace: notebook, query e dashboard, alert, repository, librerie, piccoli file. Dall'altra i dati di sistema: risultati delle query e dei job, revisioni dei notebook, log dei cluster.[^storage] La documentazione aggiunge una frase che vale la pena tenere a mente: queste due famiglie sono separate dalle tue tabelle e dai tuoi volume.

Quindi se qualcuno ti dice "i dati sono nel workspace", chiedi quali. I risultati di ieri sono nel workspace. Gli ordini dei clienti, quelli, stanno sotto Unity Catalog, in tabelle e volume. I volume servono per i dati che non sono a tabella: file di vario genere, con permessi governati come il resto.[^volumi]

C'è anche un vecchio modo di mettere i file, la root di DBFS e i mount. La documentazione lo chiama un pattern deprecato.[^dbfs] Non è un reato usarlo. Ma non si comincia da lì.

Una raccomandazione che riguarda i workspace classic, e che Sara può dimenticare finché non serve: lo storage del workspace non si cancella e non si modifica, perché il workspace non si recupera più.[^no-delete]

## Il colle e le due case

<div class="epigraph" markdown="1">

*Ma poi ch'i' fui al piè d'un colle giunto,*
*là dove terminava quella valle*
*che m'avea di paura il cor compunto,*

<span class="cite">Dante, Inferno I 13-15</span>[^dante2]

<div class="remake" markdown="1">

**Rifacimento.**
*Databricks regge il piano di controllo;*
*l'app web ci vive; il calcolo ha due case:*
*studia la mappa, prima del tracollo.*

<span class="cite">Terzina nostra, stato `draft`.</span>[^canti]

</div>

</div>

Il calcolo ha due case, dicevamo, e per scegliere in quale abitare non serve essere esperti. Serve sapere come si chiamano.

Il **serverless** è la casa in affitto, con il portiere. Non provisioni nulla nel tuo account cloud, e ha una particolarità: è "versionless", gira sempre sull'ultima versione del runtime.[^serverless] Per i job, Databricks raccomanda proprio il serverless per tutti i task.[^job-serverless] Il serverless è disponibile di default nella maggior parte dei workspace.

Il **classic** è la casa di proprietà: sta nel tuo account cloud e la configuri tu. Sul classic la documentazione raccomanda la modalità standard, salvo che serva una funzione che la modalità standard non supporta.[^access-mode]

Poi c'è un terzo inquilino, che la documentazione tiene in una famiglia a parte: lo **SQL warehouse**. Se è serverless, la documentazione dà un avvio tipico tra 2 e 6 secondi. Se è pro o classic, circa 4 minuti.[^warehouse] Sono numeri "tipici", e noi li riportiamo come tali: nessun esperimento nostro.

Quale scegliere? La regola più semplice: parti dal serverless e passa al resto quando hai un motivo che sai dire ad alta voce. Per esempio una funzione che il serverless non offre. Di limiti ne ha, e la documentazione li tiene in una pagina a parte (qualcuno li vedrai nel riquadro tecnico più sotto).

## Lakehouse, in una frase

La parola è **lakehouse**. Ti capiterà di leggerla ovunque. Suona da brochure, ma la definizione è abbastanza chiara. La documentazione lo descrive come un sistema di gestione dei dati che unisce i vantaggi dei data lake e dei data warehouse.[^lakehouse] Sotto ci sono Delta Lake e Unity Catalog, e questi due nomi hanno già deciso due capitoli: quello sulle chiavi (Unity Catalog) e quello sulle tabelle (Delta).

Una cosa che non diremo, perché non l'abbiamo trovata scritta: che "c'è una sola copia dei dati". Nel modulo che sta dietro a questo capitolo quella frase era stata scritta e poi corretta: la pagina dice che la piattaforma serve più carichi di lavoro (BI, data engineering, machine learning) su dati governati, e questo è quello che c'è.[^lakehouse-correct]

## E se provi a casa

Se vuoi seguire il libro con un tuo workspace gratuito, esiste la **Free Edition**: una versione senza costi per studenti, docenti e hobbisti.[^free] La documentazione dice cosa ti dà e cosa no. Ha solo compute serverless, non accetta configurazioni di compute personalizzate, ed è per uso non commerciale.[^free-limits]

Poi c'è quello che la documentazione non dice, e che dobbiamo scrivere con chiarezza. Le pagine su Free Edition non nominano la Databricks CLI, né i bundle, né il catalogo di dati d'esempio `samples`. Non sappiamo se funzionano.[^free-unknown] Non li abbiamo provati noi, e nessun lab di questo libro è stato eseguito su un workspace. Se lo provi, segnalalo: è una riga da aggiornare.

**[non verificato]** CLI e bundle su Free Edition. Provali prima di prometterli a qualcuno.

## Chi paga

Ultima domanda, che il manager non ha fatto ma che arriva sempre: chi paga il calcolo? Qui il libro è breve, perché i prezzi non li scriviamo (cambiano e non ci appartengono: la pagina dei prezzi di Databricks è l'unica fonte).

Una cosa utile, però, si può dire. Per il serverless la documentazione suggerisce di stimare il costo eseguendo un carico rappresentativo e guardando la tabella di sistema `system.billing.usage`. L'uso può comparire con un ritardo fino a 24 ore.[^billing] Il {{cap:12}} riprende il filo.

## La risposta

Il giorno dopo, Sara risponde alle due domande. Le scrive su un foglio, in italiano normale.

*La query è girata nella sala macchine serverless, quindi nell'account Databricks e non nel nostro. I dati stanno nelle tabelle di Unity Catalog, che sono una cosa diversa dallo storage del workspace. Quello che non so ancora è chi paga quella sala macchine, e lo chiedo.*

Chi guida il team legge, annuisce, e dice soltanto: "Bene. Adesso chiedilo."

Sara spegne il portatile. In una cartella chiamata `final_v2_DEFINITIVO`, Gigi gira ancora.

<div class="callout warn" markdown="1">

#### Per chi smanetta: la mappa in quattro domande

Non serve sapere cosa sia un control plane per capire come funziona la piattaforma sotto i tuoi dashboard. Bastano quattro domande, che puoi fare a chiunque del team dati:

1. **Dove gira il calcolo?** Serverless (lo gestisce Databricks) o classic (sta nel nostro account cloud)?
2. **Dove stanno i dati?** Sotto Unity Catalog, con un indirizzo del tipo `catalog.schema.tabella`. Se qualcuno risponde "nel workspace", chiedi quali dati.
3. **Chi paga il calcolo?** Per il serverless esiste una tabella di consumi che il team dati può interrogare (con un ritardo che può arrivare a 24 ore).
4. **Chi vede gli stessi dati?** Un metastore può servire più workspace della stessa region: se due team litigano su un numero, controlla prima se guardano la stessa tabella.

Quello che puoi fare da solo: portare queste quattro domande a ogni nuova richiesta di dati.

**Da chiedere al team dati:** "Il nostro calcolo è serverless o classic, e dove stanno i dati che usa questo report?"

</div>

<div class="card" markdown="1">

#### Sotto il cofano: i limiti del serverless e un primo comando

**Limiti da conoscere prima di spostare del codice vecchio.** Un elenco parziale, preso dalla pagina ufficiale dei limiti:[^limiti] R non è supportato; solo l'API Spark Connect, quindi niente RDD; niente Scala né R nei notebook; Spark UI e log di Spark non sono disponibili; la modalità ANSI è attiva di default (cast non validi e overflow danno errore invece di restituire NULL); il fuso orario di sessione è UTC di default. Tra i trigger di streaming sono ammessi `Trigger.AvailableNow()` e il deprecato `Trigger.Once()`; `ProcessingTime` e `Continuous` no.[^streaming] La pagina originale ne elenca altri: leggila prima di migrare.

**Le due famiglie di cluster classic.** Standard (multiutente, con isolamento Lakeguard) e dedicated (un solo utente o un gruppo).[^access-mode] Con la scelta automatica, un runtime di machine learning o un'istanza GPU portano a dedicated.

**Un primo comando.** La documentazione indica come esempio questa query sui dati di esempio. Il catalogo `samples` e lo schema `nyctaxi` sono elencati nella pagina dei dataset; non abbiamo verificato che esistano nel tuo workspace.[^samples]

```sql
-- Dieci righe dalla tabella d'esempio della documentazione.
SELECT * FROM samples.nyctaxi.trips LIMIT 10;

-- La sintassi per vedere le colonne (DESC è un'abbreviazione valida).
DESCRIBE TABLE samples.nyctaxi.trips;
```

Non abbiamo eseguito questi comandi su un workspace: la sintassi è quella indicata dalla documentazione.[^describe] I comandi per la CLI, con il segnaposto `--profile <your-profile>`, stanno nell'appendice A.

**Il nome che cambia.** Il progetto che nel {{cap:10}} chiamiamo "il grimorio" era noto come Databricks Asset Bundles. Dal 16 marzo 2026 la documentazione lo chiama Declarative Automation Bundles.[^rename] Se trovi tutorial più vecchi, cerca con entrambi i nomi e rileggi i comandi nella documentazione attuale.

</div>


<div class="card" markdown="1">

#### Nel repo
Le slide, la teoria e il lab di queste due stazioni: {{modulo:00}} (setup, CLI, profili, hello job) e {{modulo:01}} (platform, compute, dati d'esempio). I comandi passo per passo sono nell'appendice A. Il progetto online, come segnalare errori e le versioni aggiornate sono nella pagina "Il progetto online".

</div>

<div class="badge-slide" markdown="1">

### Badge sbloccati
**Deployer del Primo Giorno** (modulo 00) e **Navigatore della Platform** (modulo 01). Ora sai dire dove è girata una query e dove stanno i dati. Il badge del primo giorno, a rigore, lo ottieni solo dopo aver eseguito il hello job: noi non l'abbiamo ancora fatto, e lo scriviamo.

</div>

[^dante1]: Dante Alighieri, *Inferno*, canto I, vv. 1-3. Testo aperto su it.wikisource.org il 2026-12-22 (registro in `docs/CANTI.md`): <https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_I>.
[^canti]: Terzine nostre, in stato `draft` fino all'approvazione del proprietario. Registro delle terzine, schema delle rime e autovalutazione in `docs/CANTI.md`. Non portano nessuna affermazione tecnica.
[^account]: Databricks, *High-level architecture* (account, workspace, metastore, utilizzo): <https://docs.databricks.com/aws/en/getting-started/overview>. Controllato il 2026-12-28.
[^workspace]: Stessa pagina di *High-level architecture*. Controllato il 2026-12-28 (la parte sul workspace come ambiente di collaborazione è nel claim 2 di `modules/01-platform/sources.yml`, controllato il 2026-12-22).
[^metastore]: Stessa pagina: un metastore collegato a più workspace della stessa region. Controllato il 2026-12-28.
[^tre-livelli]: Stessa pagina: namespace a tre livelli, catalog, schema, oggetto. Controllato il 2026-12-28.
[^control]: Stessa pagina: l'applicazione web sta nel control plane, nell'account Databricks. Controllato il 2026-12-28.
[^plane]: Stessa pagina: serverless compute plane nell'account Databricks, classic compute plane nell'account cloud del cliente (la pagina AWS nomina AWS; le pagine Azure e GCP non sono state controllate). Controllato il 2026-12-28.
[^serverless-no-prov]: Databricks, *Connect to serverless compute*: risorse gestite da Databricks, nulla provisionato nell'account cloud del cliente: <https://docs.databricks.com/aws/en/compute/serverless/>. Controllato il 2026-12-28.
[^storage]: *High-level architecture*, sezione sullo storage del workspace (workspace file system data e workspace system data, entrambi separati dai dati del cliente). Controllato il 2026-12-28.
[^volumi]: Databricks, *Databricks components* (volumi per i dati non tabellari): <https://docs.databricks.com/aws/en/getting-started/concepts>. Data ereditata dal modulo 01, claim 9, controllato il 2026-12-22.
[^dbfs]: Stessa pagina *Databricks components*: DBFS root e mount come pattern deprecato. Data ereditata dal modulo 01, 2026-12-22.
[^no-delete]: *High-level architecture*: non cancellare né modificare lo storage del workspace in un workspace classic, perché non è recuperabile. Data ereditata dal modulo 01, claim 7, 2026-12-22.
[^dante2]: Dante Alighieri, *Inferno*, canto I, vv. 13-15, stessa pagina, aperta il 2026-12-22: <https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_I>.
[^serverless]: *Connect to serverless compute*: serverless "versionless", gira sull'ultimo runtime; disponibile di default nella maggior parte dei workspace. Controllato il 2026-12-28 (versionless e ultimo runtime); la parte sulla disponibilità di default è ereditata dal modulo 01, 2026-12-22.
[^job-serverless]: Databricks, *Run your Lakeflow Jobs with serverless compute*: <https://docs.databricks.com/aws/en/jobs/run-serverless-jobs>. Data ereditata dal modulo 01, claim 17, 2026-12-22.
[^access-mode]: Databricks, *Compute configuration*: <https://docs.databricks.com/aws/en/compute/configure>, e *Classic compute*: <https://docs.databricks.com/aws/en/compute/use-compute>. Data ereditata dal modulo 01, claim 14 e 34, 2026-12-22.
[^warehouse]: Databricks, *SQL warehouse types*: avvio tipico del serverless tra 2 e 6 secondi, di pro e classic circa 4 minuti: <https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types>. Controllato il 2026-12-28.
[^lakehouse]: Databricks, *What is a data lakehouse?* (definizione; Delta Lake e Unity Catalog tra le tecnologie chiave): <https://docs.databricks.com/aws/en/lakehouse/>. Controllato il 2026-12-28 per la definizione; Delta Lake e Unity Catalog da modulo 01, claim 8, 2026-12-22. Parafrasi nostra; la pagina dice "benefits" dove noi scriviamo "vantaggi".
[^lakehouse-correct]: Correzione registrata in `modules/01-platform/sources.yml`, claim 30 (stato `corrected`, 2026-12-22): la frase "una sola copia dei dati" non è sulla pagina.
[^free]: Databricks, *Free Edition*: <https://docs.databricks.com/aws/en/getting-started/free-edition>. Data ereditata dal modulo 00, 2026-12-22.
[^free-limits]: Databricks, *Free Edition limitations*: <https://docs.databricks.com/aws/en/getting-started/free-edition-limitations>. Solo serverless, configurazioni di compute personalizzate non supportate, uso non commerciale. Controllato il 2026-12-28.
[^free-unknown]: Stessa pagina dei limiti: la pagina, riletta il 2026-12-28, non nomina la CLI, i bundle né il catalogo `samples`. **[non verificato]** se funzionino: `modules/00-welcome/sources.yml` e `modules/01-platform/sources.yml` (claim 28) lo segnano `unchecked`.
[^billing]: *Connect to serverless compute*, sezione sulle domande frequenti sui costi: usare `system.billing.usage`, con ritardo fino a 24 ore. Controllato il 2026-12-28. Nessun prezzo citato: pagina dei prezzi di Databricks, <https://www.databricks.com/product/pricing>.
[^limiti]: Databricks, *Serverless compute limitations*: <https://docs.databricks.com/aws/en/compute/serverless/limitations>. Data ereditata dal modulo 01, claim 13, 2026-12-22. Elenco parziale.
[^streaming]: Stessa pagina dei limiti serverless. Data ereditata dal modulo 01, claim 35, 2026-12-22.
[^samples]: Databricks, *Sample datasets*: <https://docs.databricks.com/aws/en/discover/databricks-datasets>. Data ereditata dal modulo 01, claim 24, 2026-12-22. La disponibilità in un workspace specifico non è verificata.
[^describe]: Databricks, *DESCRIBE TABLE*: <https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-aux-describe-table>. Data ereditata dal modulo 01, claim 40, 2026-12-22. Non eseguito su un workspace.
[^rename]: Databricks, *Declarative Automation Bundles release notes*: <https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles>. Il cambio di nome è del 16 marzo 2026. Controllato il 2026-12-28.
