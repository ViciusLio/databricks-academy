# Bibbia del libro

Stato: Fase 1, rivista dopo le decisioni del proprietario (italiano per ora; veste grafica identica alle slide; struttura ordinata; numero di capitoli con senso alchemico, vedi `OUTLINE.md`; pubblicabile su Amazon KDP; riferimenti al progetto GitHub). Lingua di lavoro: italiano (termini tecnici in inglese). L'edizione inglese segue dopo; vedi "Cosa cambia in traduzione".
Il libro nasce dall'Academy (`modules/`) e ne eredita le regole: nessuna invenzione, solo documentazione ufficiale letta dal vivo, dati sintetici, nessun progetto esterno (vedi `CLAUDE.md`, `docs/VERIFICATION.md`, `docs/STYLE.md`, `docs/NARRATIVE.md`).

## 1. La promessa, in tre righe

1. Segui Sara, junior data engineer, dal primo giorno nella selva dei clic fino a una pipeline rivista, protetta e condivisa.
2. A ogni tappa capisci cosa fa la piattaforma, cosa chiedere al team dati e cosa puoi fare da solo.
3. Ogni fatto ha un link alla documentazione ufficiale e una data di controllo; quello che non abbiamo potuto provare lo dichiariamo.

## 2. Pubblico e percorsi di lettura

Un solo libro, due lettori, la stessa storia. I capitoli principali sono prosa con casi concreti. Ogni capitolo ha due strati laterali, riconoscibili a colpo d'occhio, e le parti pesanti stanno nelle appendici.

### Lettore A: la persona tecnica (data engineer, analista diventato engineer)
Vuole profondità e riferimenti. Legge tutto, nell'ordine, e usa le appendici come banco di lavoro.
- Percorso: prologo, poi i capitoli in ordine; ogni riquadro **Sotto il cofano**; appendici A (CLI e bundle passo per passo), B (anatomia di un bundle), C (cheatsheet SQL e Python), D (checklist), F (quiz con risposte), G (percorso Free Edition).
- Cosa ne esce: sa fare, sa dire dove sta scritto, sa cosa non è stato provato.

### Lettore B: lo "smanettone" di business (curioso, pratico, non engineer)
Vuole capire cosa fa la piattaforma, cosa chiedere al team dati e cosa può fare da sé (Genie, dashboard, dati condivisi).
- Percorso corto, letto per intero: il prologo (la mappa), il capitolo 3 (chi vede cosa), 7 (bronze, silver, gold), 8 (Genie e dashboard), 9 (agenti con un umano che approva, quando sarà scritto), 11 (audit), 12 (costi e condivisione) e l'epilogo (la Grande Opera); negli altri legge l'apertura e il riquadro **Per chi smanetta**.
- Ogni riquadro **Per chi smanetta** chiude con una riga **Da chiedere al team dati**: una domanda concreta, da portare in riunione.
- Può saltare ogni **Sotto il cofano** senza perdere il filo. Glossario (appendice E) e checklist per chi chiede (appendice D, parte 2) sono pensati per lui.

Regola di scrittura: la storia principale non deve mai richiedere di aprire un riquadro. Un riquadro aggiunge, non spiega quello che il testo ha lasciato in sospeso.

## 3. Titoli proposti (cinque)

| # | Titolo | Sottotitolo | Nota |
|---|---|---|---|
| 1 | **La Grande Opera dei Dati** | Il viaggio di Sara dalla selva oscura alla pipeline in produzione | Il più fedele alla cornice alchemica; sobrio |
| 2 | **Nel mezzo del cammin di nostra pipeline** | Databricks raccontato a chi lo usa e a chi lo ordina | Gioco sul primo verso; si capisce subito il tono |
| 3 | **Solve et coagula** | Dissolvere i dati grezzi, rimetterli insieme: una guida a Databricks per ingegneri e curiosi | Motto dell'Academy; più colto, meno immediato |
| 4 | **Allarme alle tre** | Come Sara ha smesso di temere il telefono e ha imparato Databricks | Il più commerciale; mette il cattivo in copertina |
| 5 | **La Commedia dei Dati** | Un'ascensione in quattro libri, con Sara, Gigi e un allarme alle 3 di notte | Chiaro, ma "Commedia" porta un confronto impegnativo |

Raccomandazione (non decisione): 1 come titolo, con il sottotitolo del 4 per la quarta di copertina. Il titolo definitivo è una domanda aperta per il proprietario.

## 4. Regole di tono

Il tono è professionale per natura e buffo per abitudine, mai il contrario. Frasi brevi. Prima il caso concreto, poi il concetto. Il sorriso viene dalle nostre abitudini (cliccare, fidarsi, rimandare), mai dalle persone e mai dagli strumenti.

### Dieci "fai" (prima → dopo)

1. **Apri con una scena, non con una definizione.**
   Prima: "Un workspace è l'ambiente di collaborazione di Databricks."
   Dopo: "Il lunedì Sara apre la pagina e trova trecento cose cliccabili. Nessuna dice dove sia lei."
2. **Un'idea per paragrafo.**
   Prima: "Il control plane gestisce la web app e inoltre c'è il compute plane che, a seconda che sia serverless o classic, sta in account diversi, e poi lo storage."
   Dopo: "Il control plane è la plancia. Il compute plane è la sala macchine. Prima la plancia."
3. **Numeri piccoli e veri, o nessun numero.**
   Prima: "Migliaia di aziende risparmiano milioni."
   Dopo: "Il serverless parte in pochi secondi, dice la documentazione. Il nostro portatile ci mette di più a svegliarsi."
4. **Il verbo concreto al posto del sostantivo astratto.**
   Prima: "Si procede alla realizzazione della configurazione dell'ambiente."
   Dopo: "Sara crea il profilo."
5. **Ironia sulle nostre abitudini.**
   Prima: "I vecchi script sono scritti male."
   Dopo: "Gigi funziona da nove anni. Nessuno sa perché, e nessuno ha il coraggio di chiederglielo."
6. **Il tecnico è detto una volta, con il suo nome inglese.**
   Prima: "Il piano di controllo (o control plane, ossia piano di controllo)."
   Dopo: "Il control plane."
7. **Le domande al lettore sono vere.**
   Prima: "Ma cosa significa davvero tutto questo?"
   Dopo: "Dove sono finiti i tuoi dati ieri sera? Se non lo sai, sei in buona compagnia."
8. **Il dubbio si scrive.**
   Prima: "Funziona anche su Free Edition."
   Dopo: "Sulla Free Edition la documentazione non dice se la CLI funzioni. Noi non l'abbiamo provato. Provalo prima di prometterlo a qualcuno."
9. **Chiudi sul dettaglio, non sulla morale.**
   Prima: "Questo ci insegna che i dati vanno sempre curati."
   Dopo: "Sara spegne il portatile. Gigi, da qualche parte, gira ancora."
10. **Una battuta ogni tanto, e non sullo stesso punto della pagina.**
    Prima: tre battute in un paragrafo, ciascuna spiegata.
    Dopo: una battuta, nessuna spiegazione. Se serve spiegarla, si taglia.

### Dieci "non fare" (prima → dopo, dove il "prima" è l'errore)

1. **Niente tricolon da pilota automatico.**
   Errore: "veloce, sicuro e scalabile". Meglio: dire quale delle tre cose conta in quel punto, e basta.
2. **Niente aperture da brochure.**
   Errore: "Nell'era dei dati in continua evoluzione...". Meglio: la scena del lunedì.
3. **Niente "tuffiamoci" né "cominciamo il nostro viaggio".**
   Errore: "Allacciate le cinture, si parte!". Meglio: "Sara apre il portatile."
4. **Niente trattini lunghi.** Errore: "Il job parte (o almeno ci prova) alle tre." Meglio: "Il job parte alle tre. O ci prova." Si usano punto, virgola, due punti, parentesi.
5. **Niente morale in chiusura.**
   Errore: "Ricordiamoci che la governance è responsabilità di tutti." Meglio: chiudere sull'ultima immagine della scena.
6. **Niente battute che portano un fatto.**
   Errore: "Il serverless è così veloce che non fai in tempo a prendere il caffè." (suggerisce un tempo non dichiarato). Meglio: il numero, con la nota; la battuta altrove e sul caffè, non sul tempo.
7. **Niente aggettivi di marketing.**
   Errore: "potente piattaforma unificata". Meglio: dire cosa fa: "una piattaforma dove la stessa tabella serve il report e il modello".  (solo se la pagina lo dice, con nota)
8. **Niente "sempre" e "mai" che la documentazione non scrive.**
   Errore: "Non usare mai DBFS." Meglio: "La documentazione chiama deprecato quel modo di salvare i dati."
9. **Niente sarcasmo su strumenti, aziende o colleghi.**
   Errore: "Il vecchio team non capiva niente." Meglio: ridere di Gigi, che è un file.
10. **Niente spiegazioni di battute, memi o riferimenti che invecchiano.**
    Errore: un meme del momento. Meglio: una situazione che esiste da vent'anni (lo script che nessuno tocca).

### Ritmo (controlli rapidi per la revisione)
- Lunghezza media delle frasi sotto 20 parole; ogni tanto una di tre.
- Mai tre aggettivi, tre esempi o tre frasi parallele di fila per fare effetto. Due vanno bene; quattro vanno bene; tre solo se sono tre cose vere.
- Niente "non è solo X, è Y". Niente "in sintesi" a fine paragrafo.
- Il lettore non è mai "tu che ci leggi" in modo teatrale. Si usa il "tu" dove serve una istruzione, e il racconto sta in terza persona su Sara.
- Italiano normale: termini tecnici in inglese senza corsivo e senza virgolette (tranne la prima volta); verbi italiani ("deployare" si evita, meglio "fare il deploy"; "committare" si evita, meglio "fare il commit").

## 5. Personaggi e gag ricorrenti

| Chi | Ruolo | Note d'uso |
|---|---|---|
| **Sara** | Eroina, junior data engineer | Impara, sbaglia, ci riprova. Mai stupida: le manca l'informazione, non l'intelligenza. |
| **Gigi** | Lo script legacy, nove anni di servizio | Vecchio, burbero, vivo. Mai deriso come persona; è un file e noi ridiamo di chi non lo documenta. |
| **L'allarme delle 3** | Il cattivo | Non ha mai torto sull'orario. Si sconfigge con la pazienza (retry, repair, test), non con l'eroismo. |
| **DataDevilAngel** | L'azienda, fittizia | Ordini, clienti, regioni, tutto sintetico. Il nome fa il suo lavoro e non si spiega. |
| **Virgilio** | La documentazione ufficiale | Sempre giusto, sempre linkato. Parla in note, mai in battute. |
| **Beatrice** | Genie | Compare solo nel libro del Paradiso e dopo. Risponde dalla luce; sbaglia dove i dati sono confusi. |
| **Il manager** | Chi chiede "dove sono i numeri?" | Senza nome, senza sesso dichiarato (si usa la forma neutra: "la persona che gestisce il team"). |
| **Lo smanettone** | Una voce del lettore B | Compare nei riquadri business; fa le domande giuste e ottiene risposte brevi. |

### Gag ricorrenti (elenco chiuso; nuove gag solo con il consenso del proprietario)
1. Il portatile di Sara su cui "funzionava" (ogni capitolo ha una variante, mai la stessa frase).
2. Gigi che gira da nove anni e che nessuno spegne.
3. L'allarme delle 3, sempre puntuale; il capitolo lo nomina una volta, in un punto diverso ogni volta.
4. Il caffè (una battuta ogni due capitoli al massimo, mai sul prezzo).
5. La cartella `final_v2_DEFINITIVO`, usata come simbolo del "prima".
6. Virgilio con la nota a piè di pagina: quando Virgilio parla, c'è un numero in apice.
7. Il clic: Sara conta quanti ne servono. Il conteggio è sempre scritto come battuta, mai come dato.

**Regola d'oro delle gag: non affermano mai un fatto.** Una gag può dipendere da un fatto ma lo dice il testo accanto, con nota. Test: se si cancella la battuta, la pagina resta vera. Se si cancella la nota, la battuta non ha mai dichiarato niente.

## 6. Politica sui fatti

Ogni affermazione fattuale del libro (nome di funzione, comando, limite, comportamento, stato di una funzione, data di rilascio) segue questa catena:

1. **Mappa a una fonte.** Corrisponde a un `claim` in un `modules/*/sources.yml` oppure a una pagina ufficiale nuova, aperta e letta dall'autore del capitolo (in quel caso si registra nel `FACTS_MAP.md` del capitolo). Fonti ammesse: `docs.databricks.com`, `learn.microsoft.com/azure/databricks`, `github.com/databricks/*`, e per Dante `it.wikisource.org`.
2. **Nota a piè di pagina** con il link ufficiale e la dicitura *"controllato il AAAA-MM-GG"*. La data è quella in cui qualcuno ha riletto la pagina per il libro (non quella ereditata dal modulo, salvo che il capitolo dichiari "data ereditata dal modulo NN").
3. **Stati dichiarati nel testo.** Un fatto `unverified`, `unchecked`, Preview o Beta nei moduli si segnala nel corpo con una frase e in nota con l'etichetta **[non verificato]**, **[Preview]** o **[Beta]**. Non si ammorbidisce con un "di solito".
4. **Nulla è mai stato eseguito su un workspace** (stato al 2026-12-22): i comandi del libro sono quelli della documentazione e dei lab validati contro lo schema della CLI, non provati dal vivo. Il libro lo dice nell'introduzione e in ogni appendice con comandi. Quando sarà eseguito, si aggiorna la dicitura, non prima.
5. **Free Edition**: la documentazione non conferma CLI, bundle e catalogo `samples`. Ogni frase che li tocca porta l'etichetta **[non verificato]**.
6. **Nomi di prodotto in movimento** (Lakeflow, Genie, Declarative Automation Bundles, ex Asset Bundles): la prima occorrenza ha il nome attuale, il nome precedente tra parentesi e una nota; il glossario li elenca.
7. **Mai numeri non sorgentati**: prezzi, quote, DBU, percentuali di risparmio non si scrivono. Si rimanda alla pagina dei prezzi.
8. **Nessuna fonte è un oracolo**, nostre incluse (`docs/VERIFICATION.md`): ogni capitolo ha una revisione indipendente prima di dirsi "verificato". Una critica che non riesce a smontare un'affermazione la lascia in piedi, e lo scriviamo.
9. **Mappa dei fatti per capitolo**: ogni capitolo ha una tabella in `book/FACTS_MAP.md` (o un file `book/facts/NN.md` quando il libro cresce) nello schema del capitolo di prova: affermazione, fonte, data, stato.

### Riga "Vita utile" (shelf life) per capitolo
Ogni capitolo chiude il suo file con una riga redazionale (non stampata nel corpo, ma nella scheda del capitolo) che dice cosa invecchia per primo, con una stima del rischio: nomi di prodotto, limiti della Free Edition, versioni della CLI, UI. Le righe sono riunite in `OUTLINE.md`. Regola di aggiornamento: a ogni nuova edizione si rileggono per prime le pagine citate nelle note del capitolo con la vita utile più corta.

## 7. Regola sul diritto d'autore

- Testi nostri, parole nostre. Mai copiare o parafrasare da vicino una pagina della documentazione: si legge, si capisce, si riscrive con un esempio nostro.
- Citazioni dirette: massimo una breve per capitolo (sotto le 15 parole), tra virgolette, con attribuzione e link.
- Mai testi di canzoni, mai meme, mai screenshot della UI di Databricks (la UI cambia e le immagini sono materiale altrui). Le figure sono nostre (SVG, schemi).
- Dante è di pubblico dominio; i versi si riprendono da `docs/CANTI.md` così come sono (aperti su it.wikisource.org), le terzine sono nostre e non si riscrivono. Le glosse sono nostre e marcate come tali.
- Nessun nome di persone o aziende reali, nessun dato reale, nessun host di workspace, nessun token.

## 8. Cosa cambia in traduzione (edizione inglese)

| Elemento | Cosa fare |
|---|---|
| Struttura, riquadri, appendici, FACTS_MAP | Identici. I file hanno gli stessi nomi con suffisso `.en.md`. |
| Fatti e note | Identici, stessi link. Le pagine di documentazione sono già in inglese: nella versione inglese le note citano la pagina senza traduzione. |
| Epigrafi di Dante | Restano in italiano; si aggiunge una glossa inglese nostra, marcata. Le terzine nostre restano in italiano con una riga di sintesi ("Remake" con gloss). |
| Battute | Si **riscrivono**, non si traducono. Le battute di situazione (Gigi, il portatile, l'allarme) reggono; i giochi di parole italiani no (`final_v2_DEFINITIVO` regge, il gioco su "selva oscura" no). Ogni capitolo elenca le battute a rischio in una nota redazionale. |
| Registro | L'italiano tollera frasi brevi e secche; l'inglese tollera meno i fatti nudi senza connettivo. Si rileggono i ritmi, non si calcano. |
| Nomi | Sara, Gigi, DataDevilAngel, Virgilio (Virgil), Beatrice invariati. |
| Termini tecnici | Invariati: l'originale è già inglese. Spariscono le spiegazioni sul perché non traduciamo. |
| Tempi | L'edizione inglese parte solo dopo la revisione dell'italiano e dopo un'esecuzione reale dei lab (altrimenti due testi con la stessa lacuna). |

## 9. Processo di capitolo (Fase 2 in poi)

1. Scheda del capitolo (da `OUTLINE.md`): scena, moduli, fatti, riquadri, figura.
2. Bozza in prosa; i fatti si scrivono con la nota subito, non dopo.
3. Compilazione della tabella FACTS_MAP del capitolo; ogni riga con la sua fonte e data.
4. Rilettura indipendente: un secondo agente riapre ogni URL (come in `docs/VERIFICATION.md`).
5. Rilettura di tono con le liste "fai / non fare" di questo file.
6. `python book/build_book.py` e controllo visivo del PDF.

## 10. Regole aggiunte dopo le decisioni del proprietario
1. **Veste grafica = quella delle slide.** `build_book.py` inserisce `site/theme.css` così com'è (navy/azzurro/oro, Red Hat Display, monogramma VL, componenti `.callout`, `.card`, `.badge-slide`, `.joke`, `.terminal`, `.flow`). Si aggiungono solo regole di impaginazione e stampa. Nessun componente nuovo.
2. **Box ricorrenti, sempre gli stessi** (in questo ordine dentro ogni stazione): **Per chi smanetta** = `callout warn` (con la riga "Da chiedere al team dati"); **Sotto il cofano** = `card`; **Nel repo** = `card` con i richiami; a fine capitolo **Badge sbloccato** = `badge-slide`, con il nome preso da `module.yml`.
3. **Numerazione**: P (prologo), 1-12 (capitoli), E (epilogo); stazioni `N.k` con il numero del modulo (`<div class="station" id="s-3-1">Stazione 3.1 · modulo 02 · titolo</div>`). I richiami ai moduli si scrivono `{{modulo:09}}` e `{{lab:09}}` (link al repository), ai capitoli `{{cap:10}}`.
4. **Dichiarazione AI**: il libro è scritto da un modello AI; nulla nel libro lo nasconde; la "Nota sul metodo" lo dice in chiaro e la dichiarazione KDP "AI-generated" è un passo del proprietario (`PUBLISHING.md`). Le revisioni umane si dichiarano solo quando sono avvenute.
5. **Alchimia "nella tradizione"**: nomi e ordine delle fasi e delle dodici porte si scrivono "nella tradizione", con il link alla fonte letta e la data; la lista di sette operazioni non si scrive (nessuna fonte letta la dà); il raggruppamento in quattro terne è nostro e si dice.
6. **Introduzione "oggi e domani"**: la parte "oggi" è sorgentata (solo pagine ufficiali Databricks, con data); la parte "domani" è etichettata "scenari / nostra lettura"; mai cifre di mercato del lavoro, mai previsioni attribuite ad altri senza fonte ufficiale.
7. **Nome del prodotto**: "Databricks" serve solo a indicare la piattaforma; il libro è indipendente e non affiliato (pagina "Note legali").
