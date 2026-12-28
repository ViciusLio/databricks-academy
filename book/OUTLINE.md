# Indice del libro (bozza di Fase 1)

Titolo di lavoro: **La Grande Opera dei Dati** (vedi `BIBLE.md`, sezione titoli).
Struttura: prologo (la selva oscura, capitoli 1-2), quattro libri sulle fasi alchemiche (Inferno, Purgatorio, Paradiso, Il Ritorno), epilogo, appendici. Numeri di capitolo provvisori. Parole = obiettivo per il testo principale, note e riquadri compresi.
Fonti dei capitoli: i moduli in `modules/NN-*` (slide, teoria, `sources.yml`, lab). Epigrafi: solo da `docs/CANTI.md`, riprese tali e quali (versi aperti su it.wikisource.org il 2026-12-22, terzine nostre in stato `draft` fino all'approvazione del proprietario).

Ogni capitolo ha: scena per Sara, moduli di appoggio, riquadro **Per chi smanetta** (con riga "Da chiedere al team dati"), riquadro **Sotto il cofano**, figure, epigrafe, lunghezza, e una riga "vita utile" (che invecchia per prima).

---

## Prologo (testo introduttivo)
Testo breve (circa 1.200 parole): chi è Sara, chi è Gigi, cosa fa l'allarme delle 3, come si legge il libro (storia, riquadri, appendici, note), cosa significa "controllato il", e la dichiarazione onesta: nessun lab è stato eseguito su un workspace, e la Free Edition non è confermata per CLI e bundle. Nessuna epigrafe propria (apre il capitolo 1).

## Prologo: la selva oscura (prima materia)  [moduli 00, 01, 02]

### Cap. 1 · Nel mezzo del cammin di nostra pipeline  (CAPITOLO DI PROVA, già scritto)
- Moduli: 01 (principale), 00 (scena del primo giorno, Free Edition).
- Epigrafe: Inferno I 1-3 (modulo 00) e, a metà capitolo, Inferno I 13-15 (modulo 01), con le terzine nostre.
- Scena: primo lunedì di Sara. Lancia una query e il manager chiede dove sia girata e dove stiano i dati. "Nel cloud" non basta.
- Per chi smanetta: la mappa in quattro domande (chi gestisce cosa, dove stanno i dati, chi paga il calcolo, dove guardo). Da chiedere al team dati: "Il nostro calcolo è serverless o classic, e dove stanno i dati?"
- Sotto il cofano: control plane e compute plane, i due tipi di compute, storage del workspace, l'avvio dei warehouse.
- Figura: la mappa a due piani (SVG, già nel capitolo).
- Vita utile: nomi dei prodotti e dei tipi di compute, limiti serverless, stato Free Edition. Alta.
- Lunghezza: 3.400 parole.

### Cap. 2 · Le chiavi della selva  (Unity Catalog, governance)
- Moduli: 02.  Epigrafe: Inferno III 95-96 ("vuolsi così colà...").
- Scena: DataDevilAngel è cresciuta; gli analisti hanno copie private delle tabelle, nessuno sa chi legge le email dei clienti, e un auditor chiede da dove viene un numero.
- Per chi smanetta: cosa significa chiedere accesso a una tabella, perché una colonna può essere mascherata, come si legge il lineage. Da chiedere: "Chi è il proprietario di questa tabella e come si richiede l'accesso?"
- Sotto il cofano: catalog.schema.table, GRANT, REVOKE, SHOW GRANTS, masks e filtri, lineage.
- Figura: l'albero catalog, schema, tabella con i permessi che scendono.
- Vita utile: sintassi dei permessi e delle maschere; media. Lunghezza: 3.600.

*Nota di struttura:* gli appunti di setup del modulo 00 (CLI, profilo, hello job) vanno in appendice A, per non spezzare la storia. Il capitolo 1 racconta il primo giorno; l'appendice dà i comandi.

## Libro primo: Inferno (nigredo: il grezzo)  [moduli 03, 04]

### Cap. 3 · Le tabelle che ricordano  (Delta Lake)
- Moduli: 03.  Epigrafe: Inferno V 122-123 (ricordarsi del tempo felice).
- Scena: la tabella degli ordini viene sovrascritta da un caricamento sbagliato; Sara la recupera e ne impedisce il bis.
- Per chi smanetta: "il time travel" come rete di sicurezza, cosa chiedere perché un errore sia recuperabile. Da chiedere: "Per quanto tempo possiamo tornare indietro su questa tabella?"
- Sotto il cofano: log delle transazioni, RESTORE, clustering, manutenzione.
- Figura: la linea del tempo delle versioni con il punto di ritorno.
- Vita utile: funzioni di ottimizzazione e clustering; media. Lunghezza: 3.400.

### Cap. 4 · Cadono i file come le foglie  (ingestion)
- Moduli: 04.  Epigrafe: Inferno III 112-114 (le foglie d'autunno).
- Scena: i file del partner arrivano ogni notte; il giorno in cui una colonna cambia nome.
- Per chi smanetta: cosa è un connettore, cosa chiedere quando una fonte nuova entra nel sistema, perché "un file elaborato una volta sola" è una promessa da verificare. Da chiedere: "Cosa succede se il fornitore cambia il formato?"
- Sotto il cofano: Auto Loader, checkpoint, COPY INTO, Lakeflow Connect, federation (solo ciò che dice il modulo).
- Figura: i file che scendono dal volume al bronze, con il checkpoint come registro.
- Vita utile: nomi dei connettori e stato di rilascio (Preview, Beta); alta. Lunghezza: 3.600.

## Libro secondo: Purgatorio (albedo: la pulizia)  [moduli 05, 07, 08]

### Cap. 5 · Dichiarare, non comandare  (Lakeflow pipelines)
- Moduli: 05.  Epigrafe: Purgatorio I 1-3.
- Scena: Sara eredita Gigi, catena di 14 notebook che alle 3 si ferma per un file sbagliato, e la riscrive come pipeline.
- Per chi smanetta: la differenza tra "dimmi come" e "dimmi cosa"; cosa sono le expectations. Da chiedere: "Quali controlli di qualità scattano prima che il dato arrivi al mio report?"
- Sotto il cofano: tabelle dichiarative, expectations, refresh.
- Figura: i 14 notebook di Gigi contro il grafo dichiarato.
- Vita utile: nomi (DLT, Lakeflow Spark Declarative Pipelines) e sintassi; alta. Lunghezza: 3.600.

### Cap. 6 · Il lavoro che si sveglia da solo  (Lakeflow Jobs)
- Moduli: 07.  Epigrafe: Purgatorio IV 89-90.
- Scena: i numeri freschi devono essere ai manager entro le 6, ma quattro notebook partono a mano e falliscono in silenzio.
- Per chi smanetta: cosa chiedere a un job (a che ora, cosa succede se cade, chi viene avvisato). Da chiedere: "Chi riceve l'avviso se il job di stanotte fallisce?"
- Sotto il cofano: task, trigger, retry, repair, for-each, notifiche.
- Figura: il job a quattro task con il repair sul task caduto.
- Vita utile: opzioni dei trigger; media. Lunghezza: 3.300.

### Cap. 7 · Il fuoco dei test  (trasformazioni e test)
- Moduli: 08.  Epigrafe: Purgatorio XXVII 10-11.
- Scena: correggere una join in un notebook di 600 celle senza rompere tre report.
- Per chi smanetta: perché un test è una promessa scritta; cosa vuol dire "è passato in staging". Da chiedere: "Quale test fallirebbe se questo numero fosse sbagliato?"
- Sotto il cofano: SQL e PySpark, test unitari, dbt su Databricks.
- Figura: la scala test, staging, produzione.
- Vita utile: strumenti di test e integrazione dbt; media. Lunghezza: 3.600.

## Libro terzo: Paradiso (citrinitas: l'oro)  [moduli 06, 14]

### Cap. 8 · Bronzo, argento, oro  (medallion)
- Moduli: 06.  Epigrafe: Paradiso I 1-3.
- Scena: la dashboard del fatturato cambia nella notte; ordini annullati, righe cancellate e quantità sbagliate arrivano dai file grezzi.
- Per chi smanetta: i tre strati come linguaggio comune tra team dati e business. Da chiedere: "Questo numero viene dal bronze, dal silver o dal gold?"
- Sotto il cofano: CDC, SCD, deduplica, quarantena.
- Figura: i tre strati con una riga d'ordine che sale.
- Vita utile: sintassi CDC e nomi; media. Lunghezza: 4.000.

### Cap. 9 · Beatrice risponde  (Genie e AI/BI)
- Moduli: 14.  Epigrafe: Purgatorio VI 44-46 (Beatrice).
- Scena: i manager chiedono a Genie "quale negozio ha venduto di più la settimana scorsa?" e ricevono una risposta sicura ma strana.
- Per chi smanetta: **il capitolo del lettore B**. Cosa può fare da solo: farsi una dashboard, fare domande a Genie, capire quando la risposta è sbagliata. Da chiedere: "Con che dati risponde Genie, e chi ne cura i commenti?"
- Sotto il cofano: Genie space, istruzioni, metric view, commenti di colonna.
- Figura: dal dato sporco alla risposta strana, con la radice nei dati.
- Vita utile: nomi (Genie, Genie Agents) e funzioni in Beta; molto alta. Lunghezza: 3.800.

## Libro quarto: Il Ritorno (rubedo: scendere e condividere)  [moduli 09, 10, 11, 12, 13, 15, 99; slot per 16, 17]

### Cap. 10 · Il grimorio  (bundle: base e avanzato)
- Moduli: 09, 10.  Epigrafi: Inferno II 7-9 e Paradiso XXXIII 85-87.
- Scena: il job notturno va in un secondo workspace entro venerdì, ma Sara l'ha costruito cliccando, e solo Gigi sa come funziona.
- Per chi smanetta: cosa è un bundle in una frase (la ricetta scritta); perché "ripetibile" interessa a chi paga. Da chiedere: "Se il workspace saltasse domani, in quanto lo riavremmo identico?" 
- Sotto il cofano: databricks.yml, target, variabili, risorse, presets, include, template.
- Figura: l'anatomia di un bundle (rimanda all'appendice B).
- Vita utile: nome (ex Asset Bundles), versioni della CLI, schema; alta. Lunghezza: 4.500.

### Cap. 11 · Il robot e la sua porta  (CI/CD)
- Moduli: 11.  Epigrafe: Inferno II 1-3.
- Scena: Sara ha deployato venerdì sul target sbagliato; ora ogni modifica è rivista e testata, e a fare il deploy è un'identità che non è una persona.
- Per chi smanetta: perché il deploy non lo fa una persona; cosa chiedere alla revisione. Da chiedere: "Chi può portare una modifica in produzione, e chi la rivede?"
- Sotto il cofano: GitHub Actions, service principal, OIDC, environments.
- Figura: il flusso PR, validate, main, deploy.
- Vita utile: azioni e opzioni di autenticazione; alta. Lunghezza: 4.000.
- Nota: il modulo ha `free_edition: none`.

### Cap. 12 · Chi ha fatto cosa  (audit e observability)
- Moduli: 12.  Epigrafe: Inferno V 4-6 (Minosse).
- Scena: lunedì i margini sono sbagliati e la bolletta ha una sorpresa; Sara deve scoprire chi ha cambiato cosa e quanto è costato.
- Per chi smanetta: cosa si può chiedere di sapere (chi, quando, quanto); cosa è lineage. Da chiedere: "Possiamo vedere chi ha cambiato questa tabella la settimana scorsa?"
- Sotto il cofano: system tables, lineage, data quality, monitoring.
- Figura: dal log alla risposta, con le tre domande.
- Vita utile: schema delle system tables, stato dei monitor; alta. Lunghezza: 3.400.

### Cap. 13 · Chi paga  (sicurezza e costi)
- Moduli: 13.  Epigrafe: Inferno VII 25-27.
- Scena: la bolletta cloud è raddoppiata; nessuno sa quale job sia stato, chi l'abbia lanciato, né perché.
- Per chi smanetta: tag, budget e policy come linguaggio per parlare di costo senza litigare. Da chiedere: "Chi è il proprietario di questo costo, e c'è un budget con un avviso?"
- Sotto il cofano: cluster policy, serverless budget policy, tag, budget (solo ciò che il modulo conferma).
- Figura: la catena job, tag, riga di fatturazione.
- Vita utile: strumenti per i costi; alta. Lunghezza: 3.600.

### Cap. 14 · Condividere  (sharing)
- Moduli: 15.  Epigrafe: Paradiso I 10-12.
- Scena: un team partner vuole la tabella gold; un altro vuole partire da una pipeline come quella di Sara.
- Per chi smanetta: i due modi di condividere (con chi ha Databricks e con chi no), cosa non si condivide; "certified" è un tag, non un timbro. Da chiedere: "Con chi stiamo condividendo questa tabella, e chi l'ha autorizzato?"
- Sotto il cofano: Delta Sharing, share, recipient, commenti e tag, template.
- Figura: i due tipi di recipient.
- Vita utile: Delta Sharing e funzioni correlate; alta. Lunghezza: 3.600.

### Cap. 15 · Governare tutto questo  (SLOT: modulo 16, governance, in scrittura)
- Moduli: 16 (quando sarà su main).  Epigrafe: da definire con la checklist di `docs/CANTI.md`; si apre il verso su it.wikisource.org.
- Scheda da compilare a modulo concluso: scena, riquadri, figura. Lunghezza prevista: 3.600.
- Stato: il testo di questo capitolo si scrive solo dopo il merge del modulo 16, perché i fatti vengono dal suo `sources.yml`.

### Cap. 16 · La fabbrica degli agenti  (SLOT: modulo 17, Agent Factory, in scrittura)
- Moduli: 17 (quando sarà su main).  Epigrafe: da definire (stessa procedura).
- Lunghezza prevista: 3.800. Vita utile: molto alta (prodotti e nomi in movimento).
- Stato: come sopra.

### Cap. 17 · La Grande Opera  (capstone)
- Moduli: 99.  Epigrafi: Inferno XXXIV 137-139 (apertura) e Paradiso XXXIII 144-145 (chiusura).
- Scena: DataDevilAngel vuole il data product degli ordini in produzione, sorvegliato e documentato; Sara lo consegna da sola e poi lo insegna a una collega.
- Per chi smanetta: la lista di tutto ciò che è bene si veda in un data product consegnato. Da chiedere: "Dov'è la documentazione di questo data product e chi la aggiorna?"
- Sotto il cofano: l'architettura end to end (dal modulo 99), la matrice delle competenze.
- Figura: l'intero percorso su un'unica pagina, dalla selva alla radura.
- Vita utile: ereditata da tutti gli altri capitoli; alta. Lunghezza: 4.500.

## Epilogo: uscire a riveder le stelle
Circa 1.200 parole. Sara, un lunedì senza allarme. Cosa è provato e cosa no; cosa fare dopo (indicazioni ufficiali del modulo 99, "E adesso?"). Nessuna morale.

---

## Appendici (peso tecnico)

| | Titolo | Contenuto | Si appoggia a | Parole |
|---|---|---|---|---|
| A | CLI e bundle passo per passo | Installare la CLI, login OAuth con profilo (`--profile <your-profile>`), `bundle init`, validate, deploy, run, destroy; trappole. Nessun comando contatta un workspace da qui senza avvertenza. | 00 (teoria, lab), 09 (lab), 11 (lab) | 3.500 |
| B | Anatomia di un bundle | Il `databricks.yml` riga per riga; target, variabili, risorse, include, presets, substitutions; figura. | 09, 10 | 3.000 |
| C | Cheatsheet SQL e Python | Sintassi verificate nei moduli: Delta (RESTORE, DESCRIBE), Auto Loader, pipeline dichiarative, expectations, CDC, test. Ogni voce con link. | 03, 04, 05, 06, 08 | 3.500 |
| D | Checklist | Parte 1, per chi costruisce: pre-deploy, CI, sicurezza, costi, go-live. Parte 2, per chi chiede: 12 domande da portare al team dati. | 05, 07, 11, 12, 13, 99 | 2.000 |
| E | Glossario | Termini e nomi di prodotto cambiati (Lakeflow, Genie Agents, Declarative Automation Bundles, ex Asset Bundles) con data del cambio e link. | tutti | 3.000 |
| F | Quiz e risposte | Quiz di ogni modulo, con risposta e link alla fonte. | `theory.it.md` di 00-15, 99 | 4.000 |
| G | Il percorso Free Edition | Cosa la documentazione dice di Free Edition e cosa no; cosa provare per primo; limiti. Tutto ciò che tocca CLI e bundle è **[non verificato]**. | 00, `free_edition` di ogni module.yml | 1.800 |
| H | Un solo grande bundle: guida al deploy | **SLOT**: guida in scrittura da un'altra sessione; l'appendice la include o la richiama quando sarà su main. | (da definire) | 3.000 (previsti) |
| I | Fonti e mappa dei fatti | Come leggere le note; tabella di tutti i claim del libro e del loro stato; l'elenco dei `unverified`. | tutti i `sources.yml` | 2.500 |

Appendici: circa 26.300 parole.

## Dove si incastrano i moduli non ancora su main
- **Modulo 16 (governance)**: capitolo 15, tra Condividere e La Grande Opera; l'appendice D si arricchisce di una checklist di governo.
- **Modulo 17 (Agent Factory)**: capitolo 16, subito prima del capitolo conclusivo; l'appendice E riceve i nuovi termini.
- **Guida al deploy di un grande bundle**: appendice H; il capitolo 10 vi rimanda in una nota.
Se i moduli 16 e 17 non arrivano in tempo, il libro regge senza: i capitoli 15 e 16 sono autonomi e la numerazione si ricalcola in `build_book.py` (l'ordine è dal nome del file).

## Lunghezza stimata

| Blocco | Parole |
|---|---|
| Prologo + epilogo | 2.400 |
| Capitoli 1-17 (media 3.700) | circa 63.000 |
| Appendici | circa 26.300 |
| Frontespizio, note del lettore, indici | 1.500 |
| **Totale** | **circa 93.000** |

Con la composizione tipica (A5, 320 parole a pagina) sono circa 290 pagine. Le note a piè di pagina sono contate nei capitoli, gli indici no. Se il proprietario vuole un libro più snello: si toglie l'appendice F (quiz) e si porta la C a un sunto, e si scende a circa 85.000 parole.

## Copertura dei moduli

| Modulo | Capitolo | Modulo | Capitolo |
|---|---|---|---|
| 00 | 1 + appendici A, G | 09 | 10 + appendici A, B |
| 01 | 1 | 10 | 10 + appendice B |
| 02 | 2 | 11 | 11 |
| 03 | 3 | 12 | 12 |
| 04 | 4 | 13 | 13 |
| 05 | 5 | 14 | 9 |
| 06 | 8 | 15 | 14 |
| 07 | 6 | 99 | 17 |
| 08 | 7 | 16, 17 | 15, 16 (slot) |

## Ordine di scrittura consigliato (Fase 2)
1. Capitolo 9 (Genie: è dove il lettore B misura il libro), poi 3 e 5.
2. Appendici A e B subito dopo il capitolo 10, che le richiama.
3. Capitoli 15 e 16 solo dopo il merge dei moduli 16 e 17.
4. Una passata di tono sull'intero libro alla fine, con le liste di `BIBLE.md`.

## Rischi di struttura
- Il modulo 11 (CI/CD) ha un `sources.yml` che oggi non si legge come YAML valido (errore a riga 49 colonna 3); prima di scrivere il capitolo 11 va sistemato in un PR del modulo.
- Gli ordini di modulo e di libro in `NARRATIVE.md` non coincidono con l'ordine di lettura utile a un lettore di business: i capitoli 8 e 9 vengono dopo gli strumenti per scelta, perché chi chiede capisca da dove nasce il dato.
