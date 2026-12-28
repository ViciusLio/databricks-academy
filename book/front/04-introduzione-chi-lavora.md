---
kind: front
label: Introduzione
part: Prima di cominciare
ref: I
title: Chi lavora con questa piattaforma, oggi e domani
shelf_life: Questa sezione invecchia per prima del resto del libro. La parte "oggi" dipende da nomi e pagine che cambiano ogni pochi mesi (Genie, Agent Bricks); la parte "domani" è per definizione una lettura. Da rileggere a ogni edizione, pagina per pagina.
---

Lunedì mattina, DataDevilAngel. Nella stanza ci sono Sara, che sta ancora imparando dove sono le cose; una persona dell'ufficio vendite che vorrebbe soltanto sapere perché il fatturato di ieri è diverso da quello di oggi; e Gigi, che è un file e quindi non conta come presenza, anche se sta lavorando più di tutti.

Prima di cominciare conviene chiedersi chi sono, di preciso, le persone che lavorano con questa piattaforma. Questa sezione ha due parti, e le tiene separate di proposito. La prima dice cosa scrive la documentazione ufficiale, con i link. La seconda è una lettura nostra: la chiamiamo scenario perché lo è.

## Oggi: cosa dicono le pagine ufficiali

**Le figure tecniche.** La pagina dei concetti di base parla di strumenti che aiutano la collaborazione tra data scientist, data engineer, data analyst e machine learning engineer.[^concepts] Sono quattro mestieri nominati, e il libro segue soprattutto il secondo, perché è il mestiere di Sara. Una precisazione: nelle pagine che abbiamo letto non compare un ruolo chiamato "AI engineer". Compaiono i machine learning engineer e, per gli agenti, gli sviluppatori. Se in azienda qualcuno ha quel titolo, la documentazione non lo usa come figura a sé.

**Le persone di business.** Genie è, nelle parole della documentazione, l'esperienza di intelligenza artificiale di Databricks per gli utenti, ed è una famiglia di tre prodotti.[^genie] Il primo, Genie One, è descritto come pensato per gli utenti di business: un unico punto d'ingresso per dashboard, domande sui dati e app.[^concepts] Per chi sta dall'altra parte dello schermo (il nostro smanettone) significa questo: esiste un posto fatto per lui, non solo un posto che qualcuno ha adattato per lui.

**Chi prepara il terreno.** Il secondo prodotto, Genie Agents (il nome che la documentazione ha oggi per quelli che prima erano gli "spazi" di Genie), è rivolto ai team dati. Ogni agente viene curato da data analyst, che gli registrano i dataset, gli esempi di SQL e le istruzioni.[^genie-agents] Il modulo 14 dell'Academy racconta questo lavoro con il vecchio nome: nel libro seguiamo la documentazione attuale e lo diciamo quando capita.

**Chi scrive il codice.** Il terzo, Genie Code, è descritto come l'assistente per sviluppatori e per chi fa lavoro tecnico.[^genie-code] Separata, c'è la piattaforma per costruire agenti con il codice: la documentazione dice che Agent Bricks è pensato per sviluppatori che scrivono codice, mentre Genie Agents serve a creare agenti senza codice.[^agents] Lo stato di rilascio (anteprima, beta, disponibilità generale) di questi prodotti non è dichiarato nelle pagine principali che abbiamo letto: **[non verificato]**, controllalo sulla pagina del prodotto prima di prometterlo. Una sola funzione è marcata espressamente Beta, i subagenti di Genie Agents.[^genie-agents]

**Chi approva.** Nelle pagine lette, l'unico meccanismo di approvazione esplicito riguarda Genie Code. Per impostazione predefinita un classificatore di intelligenza artificiale approva le azioni degli strumenti con cui l'agente esegue la richiesta; l'utente può scegliere di approvare ogni azione di persona.[^genie-code] Per gli altri prodotti le pagine non descrivono un passaggio di approvazione umana. Non dice che non esista: dice che noi non l'abbiamo trovato.

Un'avvertenza di metodo, perché le pagine ufficiali sono state lette tramite riassunti automatici, non a mano: prima della stampa vanno riaperte una per una. Lo scriviamo anche nella mappa dei fatti.

## Domani: scenari (nostra lettura)

Quello che segue non è un fatto e nessuna pagina ufficiale lo dice. Sono quattro scenari, scritti per aiutarti a farti domande. Nessuno ha cifre, perché non ne abbiamo e non le inventiamo.

**Scenario 1, la persona di business.** Domande semplici, risposte subito, senza aprire un ticket. La documentazione dice che le risposte di Genie si basano sui dati dell'organizzazione e sono governate da Unity Catalog.[^genie] Quindi, nello scenario, ciò che una persona può chiedere dipende da ciò che le è permesso vedere. Quello che resta a un umano: decidere cosa significa "fatturato" prima che una macchina lo risponda a tutti con sicurezza (lo racconta il capitolo sul Paradiso).

**Scenario 2, il data engineer.** Meno tempo a scrivere ogni query richiesta da qualcuno, più tempo a rendere i dati degni di fiducia: nomi chiari, controlli di qualità, permessi, costi. L'allarme delle 3 non sparisce: cambia soggetto. Nostra lettura, non una previsione sul lavoro di nessuno.

**Scenario 3, chi costruisce agenti.** Se Agent Bricks è per chi scrive codice, il mestiere si sposta su ciò che il codice deve garantire: come si misura che l'agente risponde bene, cosa gli è vietato, cosa succede quando sbaglia. La pagina concettuale parla di valutazione con giudici automatici, valutatori personalizzati e giudizio di esperti.[^agents]

**Scenario 4, la fabbrica con l'approvazione umana.** Il modulo 17 dell'Academy, in scrittura mentre scriviamo, tratta una "fabbrica agentica" in cui un umano approva. Quando sarà nel repository, i fatti arriveranno da lì e questa sezione andrà aggiornata. Nel frattempo possiamo dire solo una cosa, e vale per qualunque fabbrica: "chi approva" non è un pulsante, è un ruolo, con un nome e un turno di reperibilità. Anche questa è una lettura nostra.

## Cosa non diciamo

Non diciamo quanti posti di lavoro cambieranno, né quando, né quali. Non attribuiamo previsioni a Databricks o ad altri: non ne abbiamo lette sulle pagine ufficiali. Non promettiamo cosa farà il lavoro di nessuno.

Gigi, per ora, nessun agente lo ha sostituito. Questa è una battuta, non una previsione.

[^concepts]: Databricks, *Databricks concepts*: <https://docs.databricks.com/aws/en/getting-started/concepts> (pagina con "ultimo aggiornamento" del 23 dicembre 2026). Letta il 2026-12-28 tramite riassunto automatico; da riaprire a mano. Stato: riassunto, non letto parola per parola.
[^genie]: Databricks, *Genie*: <https://docs.databricks.com/aws/en/genie/>. Famiglia di tre prodotti (Genie One, Genie Agents, Genie Code); risposte basate sui dati dell'organizzazione e governate tramite Unity Catalog. Letta il 2026-12-28 tramite riassunto automatico. Stato di rilascio non dichiarato: **[non verificato]**.
[^genie-agents]: Databricks, *Genie Agents*: <https://docs.databricks.com/aws/en/genie-agents/>. Ex "Genie Spaces"; curati da data analyst; i subagenti sono marcati Beta. Letta il 2026-12-28 tramite riassunto automatico.
[^genie-code]: Databricks, *Genie Code*: <https://docs.databricks.com/aws/en/genie-code/>. Assistente per sviluppatori e per chi fa lavoro tecnico; approvazione delle azioni (predefinita: classificatore; opzionale: l'utente approva ogni azione). Letta il 2026-12-28 tramite riassunto automatico; la pagina sull'approvazione degli strumenti non è stata aperta.
[^agents]: Databricks, *What is Agent Bricks?*: <https://docs.databricks.com/aws/en/agents/concepts/>. Piattaforma per sviluppatori che scrivono codice; valutazione con giudici, valutatori personalizzati e feedback di esperti; Genie Agents per creare agenti senza codice. Letta il 2026-12-28 tramite riassunto automatico. Stato di rilascio non dichiarato: **[non verificato]**.
