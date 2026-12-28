# Indice del libro (bozza di Fase 1, rivista dopo le decisioni del proprietario)

Titolo di lavoro: **La Grande Opera dei Dati** (titoli alternativi in `BIBLE.md`). Lingua: italiano per ora, inglese più avanti. Veste grafica: quella delle slide (`site/theme.css`, vedi `build_book.py`).
Fonti dei capitoli: i moduli `modules/NN-*` (slide, teoria, `sources.yml`, lab). Epigrafi: solo da `docs/CANTI.md`, tali e quali (versi aperti su it.wikisource.org il 2026-12-22; terzine nostre in stato `draft`).

## 1. Quanti capitoli? Tre opzioni (la scelta finale è del proprietario)

Cosa abbiamo verificato sulle fonti (letto il 2026-12-28 su Wikipedia, non su un'edizione critica: serve una fonte più forte prima di stampare):
- Le fasi: nigredo, albedo, citrinitas, rubedo sono quattro; dopo il XV secolo molti autori comprimono la citrinitas nella rubedo e contano tre fasi. <https://en.wikipedia.org/wiki/Magnum_opus_(alchemy)>
- Le dodici fasi attribuite a George Ripley (*The Compound of Alchemy*, 1471; titolo latino *Liber duodecim portarum*, "le dodici porte"), nell'ordine di quella pagina: calcinazione, soluzione, separazione, congiunzione, putrefazione, congelazione, cibazione, sublimazione, fermentazione, esaltazione, moltiplicazione, proiezione. Stessa pagina, e <https://en.wikipedia.org/wiki/George_Ripley_(alchemist)> per titolo e data.
- Le *sette* operazioni: **le pagine lette non ne danno una lista**. La stessa pagina dice che le operazioni si raggruppano spesso in sette o dodici, ma che nomi, numero e ordine non sono coerenti tra gli autori, e riporta un altro schema (quattordici fasi). Quindi una lista di sette non possiamo scriverla "nella tradizione" senza una fonte che la dia: **non la inventiamo**.
- Il raggruppamento delle dodici porte in quattro terne (una per fase) è **nostro**, non della tradizione; nel libro si scrive "nella tradizione, dodici porte; qui le abbiamo raggruppate così".

| | A. Dodici capitoli (4 fasi x 3 operazioni) + prologo + epilogo | B. Sette capitoli (sette operazioni) | C. Un capitolo per modulo (19) con numerazione dei libri |
|---|---|---|---|
| Struttura | Prologo (2 stazioni), 12 capitoli in 4 libri da 3, epilogo; 1 o 2 moduli per capitolo come "stazioni" numerate | 7 capitoli di circa 12.000 parole, ciascuno con 2 o 3 stazioni | Prologo e quattro libri, 19 capitoli, 1 modulo ciascuno |
| Pro | Numero con un senso (12 porte, 4 fasi x 3) e fonte citabile; capitoli di taglia media; nessun modulo si perde; 4 libri = 4 fasi, 3 capitoli per libro è un ritmo facile da ricordare | Il più compatto; "sette" è un numero forte | Mappa 1 a 1 con il repository: facilissimo da tenere allineato, un capitolo per sessione di lavoro, ogni capitolo ha un solo `sources.yml` |
| Contro | Capitoli con 2 moduli diventano lunghi (fino a 5.500 parole); alcune assegnazioni operazione-modulo sono giochi di cornice, non logica forte; sposta il modulo 02 dal prologo (vedi sotto) | **Nessuna lista di sette sorgentata**: bisognerebbe trovare e citare una fonte; capitoli troppo lunghi per un lettore business; 19 moduli in 7 contenitori | Il numero 19 non significa niente; capitoli molto disuguali; perde la cornice alchemica come struttura |
| Rischio sui fatti | Basso per Databricks (nessun cambio nei moduli); medio per l'alchimia (fonte secondaria da rinforzare) | Alto per l'alchimia (fonte mancante) | Nullo |
| Impatto su lavoro già fatto | Il capitolo di prova diventa il Prologo (nessun testo da riscrivere) | Riscrittura dell'indice | Nessuno |

**Raccomandazione: A.** Il numero 12 ha una fonte citabile e un senso narrativo; è la cornice che il proprietario voleva; l'unica difficoltà (capitoli a due moduli) si governa con le stazioni numerate. Condizioni: (1) riaprire una fonte più forte per le dodici porte e il loro ordine prima della stampa; (2) il proprietario conferma lo spostamento del modulo 02 (Unity Catalog) dal prologo al libro dell'Inferno; (3) alle porte non attribuiamo significati tecnici: sono una cornice. Se la fonte più forte non si trova, il ripiego è C, che non porta nessuna affermazione alchemica nella struttura.

## 2. Struttura raccomandata (opzione A)

Numerazione: **P** per il prologo, **1-12** per i capitoli, **E** per l'epilogo; dentro ogni capitolo le *stazioni* si numerano `N.1`, `N.2` e ognuna porta il numero del modulo ("Stazione 5.1 · modulo 07"). Ogni stazione ha gli stessi quattro elementi, sempre nello stesso ordine: scena (testo), **Per chi smanetta** (`.callout warn`, con la riga "Da chiedere al team dati"), **Sotto il cofano** (`.card`), **Nel repo** (`.card`, richiama modulo e lab), e a fine capitolo **Badge sbloccato** (`.badge-slide`, dal `module.yml`).

| Libro | Fase | Cap. | Porta (Ripley, ordine della fonte) | Titolo di lavoro | Stazioni (moduli) | Epigrafe (CANTI.md) | Parole |
|---|---|---|---|---|---|---|---|
| Prologo: la selva oscura | prima materia | P | (nessuna) | Nel mezzo del cammin di nostra pipeline | P.1 modulo 00 · P.2 modulo 01 | Inferno I 1-3 e I 13-15 | 3.400 (**scritto**) |
| I. Inferno | nigredo | 1 | Calcinazione | Le tabelle che ricordano | 1.1 modulo 03 (Delta) | Inferno V 122-123 | 3.600 |
| | | 2 | Soluzione | Cadono i file come le foglie | 2.1 modulo 04 (ingestion) | Inferno III 112-114 | 3.600 |
| | | 3 | Separazione | Le chiavi della selva | 3.1 modulo 02 (Unity Catalog) | Inferno III 95-96 | 3.600 |
| II. Purgatorio | albedo | 4 | Congiunzione | Dichiarare, non comandare | 4.1 modulo 05 (pipelines) | Purgatorio I 1-3 | 3.600 |
| | | 5 | Putrefazione | Il lavoro che si sveglia da solo | 5.1 modulo 07 (jobs) | Purgatorio IV 89-90 | 3.300 |
| | | 6 | Congelazione | Il fuoco dei test | 6.1 modulo 08 (test) | Purgatorio XXVII 10-11 | 3.600 |
| III. Paradiso | citrinitas | 7 | Cibazione | Bronzo, argento, oro | 7.1 modulo 06 (medallion) | Paradiso I 1-3 | 4.000 |
| | | 8 | Sublimazione | Beatrice risponde | 8.1 modulo 14 (Genie, AI/BI) | Purgatorio VI 44-46 | 3.800 |
| | | 9 | Fermentazione | Agenti con un umano che approva | 9.1 modulo 16 (governance, **slot**) · 9.2 modulo 17 (fabbrica agentica, **slot**) | da definire (checklist CANTI.md) | 5.000 |
| IV. Il Ritorno | rubedo | 10 | Esaltazione | Il grimorio | 10.1 modulo 09 · 10.2 modulo 10 (bundle) | Inferno II 7-9 e Paradiso XXXIII 85-87 | 4.500 |
| | | 11 | Moltiplicazione | Il robot e il registro | 11.1 modulo 11 (CI/CD) · 11.2 modulo 12 (audit) | Inferno II 1-3 e Inferno V 4-6 | 5.500 |
| | | 12 | Proiezione | Chi paga, chi riceve | 12.1 modulo 13 (sicurezza e costi) · 12.2 modulo 15 (condividere) | Inferno VII 25-27 e Paradiso I 10-12 | 5.000 |
| Epilogo | pietra filosofale, il ritorno | E | (nessuna) | La pietra | E.1 modulo 99 (capstone) | Inferno XXXIV 137-139 e Paradiso XXXIII 144-145 | 4.500 |

Nota: l'assegnazione porta-capitolo è una **cornice**, non un argomento (per esempio la putrefazione è il job che cade alle 3 di notte, la congelazione il test che fissa il risultato). Se una porta non regge per un capitolo, si cambia l'abbinamento senza toccare i fatti.

**Mappa moduli, tutti i 19 (00-17 e 99):**

| Modulo | Dove | Modulo | Dove |
|---|---|---|---|
| 00 welcome | P.1 + appendici A e G | 10 dabs-advanced | 10.2 |
| 01 platform | P.2 | 11 cicd | 11.1 |
| 02 unity-catalog | 3.1 (**spostato dal prologo**) | 12 audit-observability | 11.2 |
| 03 delta | 1.1 | 13 security-cost | 12.1 |
| 04 ingestion | 2.1 | 14 genie-aibi | 8.1 |
| 05 pipelines | 4.1 | 15 sharing | 12.2 |
| 06 medallion | 7.1 | 16 governance | 9.1 (**slot**) |
| 07 orchestration | 5.1 | 17 agent factory | 9.2 (**slot**) |
| 08 transformations | 6.1 | 99 capstone | E.1 |
| 09 dabs-101 | 10.1 + appendici A e B | guida al deploy di un grande bundle | appendice H (**slot**) |

**Dove si incastrano i moduli non ancora su main** (su `origin/main` al 2026-12-28 ci sono solo i moduli 00-15 e 99): 16 e 17 nel capitolo 9 (Fermentazione, ultimo libro del Paradiso), la guida di deploy nell'appendice H. Vale la collocazione nei libri: i campi `book`/`stage` dei `module.yml` di 16 e 17 non sono ancora noti; se i loro autori li mettono nel Ritorno, il capitolo 9 si riduce a una stazione (modulo 16 o 17 come stazione 9.1) e l'altro modulo passa al capitolo 12. Se non arrivano in tempo, i capitoli 9 e l'appendice H restano slot e il libro regge.

Variante da decidere con il proprietario: tenere il modulo 02 nel prologo (come in `docs/NARRATIVE.md`) e portare il libro Inferno a due capitoli. Perderebbe la regolarità 3 x 4.

## 3. Prologo e Introduzione (fuori dai dodici)
- **Prima di cominciare** (pagine di servizio): Nota sul metodo, Il progetto online, Note legali, Introduzione "Chi lavora con questa piattaforma, oggi e domani" (già scritte, vedi `book/front/`).
- **Introduzione, sezione "oggi e domani"**: la parte "oggi" riporta cosa dicono le pagine ufficiali (figure tecniche, persone di business, Genie One/Agents/Code, Agent Bricks, approvazioni); la parte "domani" è per dichiarazione una lettura nostra (quattro scenari, senza cifre). **Vita utile: la più corta del libro** (ogni pochi mesi). Da riaprire pagina per pagina prima della stampa: oggi le fonti sono state lette tramite riassunti automatici.

## 4. Appendici (peso tecnico)

| | Titolo | Contenuto | Si appoggia a | Parole |
|---|---|---|---|---|
| A | CLI e bundle passo per passo | Installare la CLI, login OAuth con profilo (`--profile <your-profile>`), `bundle init`, validate, deploy, run, destroy. Nessun comando contatta un workspace senza avvertenza. | 00, 09, 11 | 3.500 |
| B | Anatomia di un bundle | `databricks.yml` riga per riga; target, variabili, risorse, include, presets. | 09, 10 | 3.000 |
| C | Cheatsheet SQL e Python | Sintassi verificate nei moduli, ciascuna con link. | 03, 04, 05, 06, 08 | 3.500 |
| D | Checklist | Parte 1 per chi costruisce; parte 2, 12 domande per chi chiede al team dati. | 05, 07, 11, 12, 13, 99 | 2.000 |
| E | Glossario | Termini e nomi cambiati (Lakeflow, Genie Agents ex Genie Spaces, Declarative Automation Bundles ex Asset Bundles) con data e link. | tutti | 3.000 |
| F | Quiz e risposte | Quiz di ogni modulo con risposte e link. | `theory.it.md` | 4.000 |
| G | Percorso Free Edition | Cosa dice la documentazione e cosa no; tutto ciò che tocca CLI e bundle è **[non verificato]**. | 00 | 1.800 |
| H | Un solo grande bundle: guida al deploy | **SLOT**, guida in scrittura altrove. | da definire | 3.000 |
| I | Fonti, mappa dei fatti, indice dei richiami ai moduli | Come leggere le note; elenco degli `unverified`; indice modulo → capitolo. | tutti | 2.500 |

## 5. Lunghezza stimata

| Blocco | Parole |
|---|---|
| Pagine di servizio e introduzione | circa 3.400 |
| Prologo | 3.400 |
| Capitoli 1-12 | circa 49.000 |
| Epilogo | 4.500 |
| Appendici | circa 26.300 |
| **Totale** | **circa 87.000** |

Formato brossura 6 x 9 pollici (vedi sezione 7): a circa 380 parole per pagina sono circa 230-260 pagine con le note. Se serve più snello: si toglie l'appendice F e si riassume la C (circa 80.000 parole).

## 6. Scheda per capitolo (da compilare in Fase 2)
Ogni capitolo ha: scena per Sara, moduli, fatti con nota, riquadro **Per chi smanetta** (riga "Da chiedere al team dati"), **Sotto il cofano**, **Nel repo**, **Badge sbloccato**, figura (diagrammi da fare: ad esempio la linea del tempo delle versioni di Delta nel capitolo 1, i file che scendono nel bronze con il checkpoint nel 2, l'albero catalog-schema-tabella con i permessi nel 3, il grafo dichiarato contro i notebook di Gigi nel 4, il job con repair nel 5, la scala test-staging-prod nel 6, i tre strati nel 7, dal dato sporco alla risposta strana di Genie nell'8, il ciclo agente-approvazione nel 9 (dopo i moduli 16 e 17), l'anatomia di un bundle nel 10, il flusso PR-validate-deploy nell'11, la catena job-tag-fatturazione e i due tipi di recipient nel 12, l'intero percorso su una pagina nell'epilogo) e riga **vita utile**. Le righe di vita utile: nomi di prodotto e funzioni in anteprima invecchiano per primi (capitoli 4, 8, 9, 10, 12); sintassi e permessi sono a media durata (1, 3, 6); la cornice narrativa non invecchia.

## 7. Pubblicazione su Amazon (KDP): checklist per il proprietario

Letto il 2026-12-28 sulle pagine ufficiali KDP (letture fatte da un agente di fetch; le pagine non lette sono dichiarate). Dettagli, formati e opzioni di licenza in `book/PUBLISHING.md`. Non compiliamo nessun modulo KDP e non scriviamo cifre di royalty o prezzi.

1. **Decidere titolo, sottotitolo e descrizione** che rappresentino davvero il libro: KDP non ammette contenuti descrittivi pensati per ingannare i clienti ([Content Guidelines](https://kdp.amazon.com/en_US/help/topic/G200672390)). Un libro con Sara e Gigi non va presentato come manuale ufficiale Databricks.
2. **Dichiarazione AI**: il testo è AI-generated nel senso KDP (creato da uno strumento AI, anche se poi modificato); va dichiarato nel modulo ([stessa pagina](https://kdp.amazon.com/en_US/help/topic/G200672390)). La pagina "Nota sul metodo" è pronta; la stampa è una decisione tua. Le immagini (SVG) sono nostre, anch'esse create da strumento AI: da dichiarare come tali.
3. **Diritti**: KDP non accetta contenuti protetti da copyright disponibili liberamente sul web se non li fornisce il titolare. Il testo è nostro; il materiale del repository è tuo; niente documentazione copiata. La **licenza** è decisa (MIT per il codice, CC BY-NC-SA 4.0 per i testi; l'edizione dell'autore e la copertina restano fuori): vedi `PUBLISHING.md`, sezione 4.
4. **Account KDP, dati fiscali e pagamento**: aprire l'account e compilare i dati fiscali. Le pagine su tasse e pagamenti non sono state lette da noi: leggile sul sito KDP prima di procedere.
5. **ISBN**: facoltativo o meno secondo il formato e il paese; la pagina KDP sull'ISBN non è stata letta da noi: da leggere.
6. **Revisione umana** e riempimento dei segnaposto (licenza, titolare del diritto d'autore, nota sul metodo).
7. **Esecuzione dei lab su un workspace** o dichiarazione esplicita che non sono eseguiti (la bozza lo dichiara).
8. **Riletta dei link** delle note con `python scripts/check_links.py` (link rot) e riapertura delle pagine "ereditate".
9. **Copertina**: eBook, immagine JPEG o TIFF, dimensione ideale 2.560 x 1.600 pixel, almeno 1.000 x 625, RGB ([eBook cover](https://kdp.amazon.com/en_US/help/topic/G200645690)); brossura, PDF di copertina con sguardo al margine di abbondanza e al dorso (la pagina sulla copertina della brossura non è stata letta da noi; serve il numero di pagine finale).
10. **Categorie, parole chiave, prezzo, territori e royalty**: scelte tue. Non scriviamo cifre; le regole di KDP si leggono sulle sue pagine.
11. **Anteprima** nel Previewer di KDP (eBook) e nel controllo di KDP (brossura), correzione, e solo alla fine **Pubblica**.
12. **Dopo**: aggiornare titolo e descrizione se i nomi dei prodotti cambiano, e rileggere la Nota sul metodo a ogni edizione.

## 8. Rischi di struttura
- `modules/11-cicd/sources.yml` non si legge come YAML valido (riga 49, colonna 3): da sistemare in un PR del modulo prima di scrivere il capitolo 11.
- Le dodici porte vengono da una fonte secondaria (Wikipedia): va aggiunta una fonte più forte, o la cornice si presenta come "nostra".
- I capitoli 9 e l'appendice H dipendono da lavori in corso altrove.
