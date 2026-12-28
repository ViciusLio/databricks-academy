---
kind: front

part: Prima di cominciare
title: Il progetto online
---

Il libro è la versione lunga di un progetto che vive in rete: l'Academy di Databricks per Data Engineer, in italiano e in inglese.

<div class="cards" markdown="1">
<div class="card" markdown="1">

#### Il repository
Slide, teoria, laboratori e fonti di ogni modulo, ordinati per cartella (`modules/NN-nome`).
<{{REPO}}>

</div>
<div class="card" markdown="1">

#### Il sito
Le slide e le pagine di teoria, pubblicate.
<{{SITE}}>

</div>
<div class="card" markdown="1">

#### Errori e proposte
Hai trovato un errore, un link rotto o un comando che non funziona? Apri una segnalazione nella sezione *Issues* del repository, citando capitolo e numero di nota.
<{{REPO}}/issues>

</div>
</div>

**Versioni aggiornate.** Il libro invecchia più in fretta del repository, perché i nomi dei prodotti cambiano. La versione corrente del progetto è sempre la branch `main` del repository; ogni capitolo dice a quale modulo corrisponde ("modulo 09") e in ogni capitolo trovi il rimando alla cartella del modulo e del suo laboratorio. Prima di fidarti di un dettaglio, riapri il link in nota.

**Come leggere i richiami.** "Modulo NN" è la cartella `modules/NN-nome`; "lab" è la sua sottocartella `lab/`, un piccolo bundle. Le "stazioni" numerate dentro i capitoli (per esempio 3.1) corrispondono ciascuna a un modulo.

*Per la quarta di copertina o il colophon:* un QR code verso il repository o il sito. Non è generato in questo repository (la libreria standard di Python non lo produce e non abbiamo aggiunto dipendenze): la specifica è in `book/PUBLISHING.md`.
