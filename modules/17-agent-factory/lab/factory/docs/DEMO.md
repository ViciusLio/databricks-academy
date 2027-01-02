# Demo di 3 minuti: la fabbrica controlla e documenta

Prima di iniziare: l'App parte in circa 3 minuti (`databricks apps start agent-factory-test --profile <your-profile>`). Apri la pagina dell'App e resta sulla sezione "Nuova richiesta".

## 1. Richiesta doppia: "è già coperta" (1 minuto)

**Cosa dici:** "Chiedo alla fabbrica una cosa che esiste già. Vedi cosa fa prima di scrivere qualsiasi scheda."

**Cosa fai:** premi **Una dashboard** e scrivi:

> una dashboard con le vendite per mese, per città e i 10 prodotti con meno scorta

**Cosa si vede:** la fabbrica non prepara niente. Risponde "Sembra già coperto dalla dashboard «Dashboard vendite e scorte»", con il link alla scheda su GitHub e la frase: scrivi `riusa` per fermarti, oppure spiega perché è diversa.

**Cosa dici:** "Il controllo è un calcolo, non un'opinione: tabelle in comune, parole del titolo e della descrizione. Un modello può solo aggiungere una riga di commento. Decide sempre la persona."

**Cosa fai:** scrivi `riusa`. La sessione si chiude e non nasce nessuna richiesta né pull request.

Facoltativo: ripeti con un titolo già preso (per esempio "Dashboard vendite e scorte" dopo aver spiegato una differenza): la fabbrica lo rifiuta subito e chiede un altro titolo, senza aspettare la pull request.

## 2. Richiesta nuova: scheda, richiesta e documento (2 minuti)

**Cosa dici:** "Ora una cosa davvero nuova, piccola."

**Cosa fai:** premi **Una tabella** e scrivi, per esempio:

> una tabella dei negozi con codice, città e responsabile

Rispondi alle poche domande (nome, responsabile, righe, chiave, dati personali, colonne). Nessun "già coperto": i negozi non esistono ancora.

**Cosa si vede:** il riepilogo con le tue parole ("Le tue parole"), e se il modello ha risposto un paragrafo "Perché questa soluzione" marcato come testo da rivedere. La frase di approvazione è `approvo req-<data>-<nome>`.

**Cosa fai (tu, a mano):** scrivi la frase `approvo ...` esatta. Nessun altro la scrive al posto tuo.

**Cosa si vede:** si apre la pull request. Guarda la scheda **Files changed** su GitHub: sono tre file, `sources/<nome>.yml`, `requests/<id>.yml` e `docs/requests/<id>.md`. Il controllo delle regole è verde solo se il documento esiste, sta nel percorso giusto e cita l'id della richiesta e il titolo della scheda.

**Cosa fai:** nella tabella delle richieste della pagina premi **Documento**. Si apre la "Storia della richiesta": richiesta con le tue parole, soluzione, approvazione, e la parte "Realizzazione" letta in diretta da GitHub (regole, test, produzione: per ora "ancora niente").

**Cosa dici:** "Il documento non lo scrive un modello: i fatti vengono dalla scheda. La Realizzazione non viene scritta da nessuna parte, l'App la compone ogni volta leggendo GitHub. L'App non scrive mai sul ramo principale."

## Facoltativo: test e produzione (lo scrivi tu)

1. Quando il controllo delle regole è verde premi **Esegui il test**. A test finito riapri **Documento**: la riga "Test" mostra il commento del ruolo 4.
2. Unisci la pull request su GitHub (squash).
3. Premi **Promuovi in produzione** e scrivi `promuovo <id richiesta>` tu stesso. Riapri **Documento**: compare anche la riga "Produzione".

## Se qualcosa non va

- Se le regole falliscono per il documento su una pull request aperta prima di questa funzione: su GitHub premi "Update branch" (le regole leggono il controllo dal ramo principale).
- Se la pagina dice che non riesce a leggere l'elenco di quello che esiste già, il controllo "già fatto?" è saltato: controlla il token GitHub dell'App.
- Alla fine ferma l'App: `databricks apps stop agent-factory-test --profile <your-profile>`.
