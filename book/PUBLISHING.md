# Pubblicazione: requisiti KDP, cosa produce oggi la build, licenza, QR

Tutto ciò che segue sulle regole di Amazon KDP è stato letto il **2026-12-28** da un agente di fetch (non a mano) sulle pagine linkate. Le regole cambiano: riaprire le pagine prima di caricare. Cifre di royalty e prezzi: non citate, non lette.

## 1. Cosa dicono le pagine KDP lette
**Regole sui contenuti** ([Content Guidelines](https://kdp.amazon.com/en_US/help/topic/G200672390)):
- Va dichiarato il contenuto **AI-generated** (testo, immagini, traduzioni) anche se modificato dopo; l'**AI-assisted** (l'autore ha creato il contenuto e usa l'AI per rifinirlo) non va dichiarato. L'autore resta responsabile che il contenuto rispetti le regole.
- Contenuti di pubblico dominio ammessi, ma non versioni "indifferenziate" di titoli per cui esiste già una versione gratuita nello store.
- Contenuti coperti da copyright **liberamente disponibili sul web** non sono accettati se non li fornisce il titolare del diritto.
- Contenuti descrittivi pensati per ingannare i clienti non sono ammessi; il contenuto deve rappresentare il libro. Marchi nei titoli: la pagina non li tratta in modo specifico; cita in generale copyright, marchio, brand.
- Guida alla qualità dei contenuti ([G200952510](https://kdp.amazon.com/en_US/help/topic/G200952510)): letta solo in parte (circa 40.000 caratteri su 51.800 in forma letterale, il resto via riassunto): tolleranza zero per contenuti che ingannano o fanno pubblicità; lettori devono poter raggiungere i punti del menu "Vai a" (compreso l'indice). Da rileggere per intero.

**eBook** ([formati](https://kdp.amazon.com/en_US/help/topic/G200634390), [copertina](https://kdp.amazon.com/en_US/help/topic/G200645690)): formati raccomandati Word (DOC/DOCX), KPF (da Kindle Create), EPUB, MOBI; accettati anche HTML (ZIP/HTM/HTML), RTF, TXT, PDF (PDF solo per alcune lingue, tra cui l'italiano). Il MOBI non è più accettato per eBook a layout fisso dal marzo 2025. Copertina: JPEG o TIFF, ideale 2.560 pixel di altezza per 1.600 di larghezza, minimo 1.000 x 625, massimo 10.000 per lato, RGB, sotto 50 MB, rapporto altezza/larghezza ideale almeno 1,6:1; la pagina cita sia 72 dpi sia un minimo di 300 PPI (così com'è scritto).

**Brossura** ([Format Your Paperback](https://kdp.amazon.com/en_US/help/topic/G201834190), [taglio, abbondanza, margini](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6), [immagini](https://kdp.amazon.com/en_US/help/topic/G202169030)):
- La tabella di kdp.amazon.com elenca, tra gli altri, 5 x 8, 5,5 x 8,5, 6 x 9 e 8,27 x 11,69 pollici. **Non** elenca 5,83 x 8,27 (A5): compare solo nella tabella di kdp.amazon.co.jp. Per questo la build usa di default **6 x 9 pollici**.
- Conteggio pagine (inchiostro nero su carta bianca, formati comuni): 24-828.
- Margine interno (gutter) minimo per numero di pagine: 24-150 pagine 0,375 in; 151-300 0,5 in; 301-500 0,625 in; 501-700 0,75 in; 701-828 0,875 in. Margini esterni, alto e basso: minimo 0,25 in senza abbondanza, 0,375 in con abbondanza.
- Abbondanza (bleed): 0,125 in (3,2 mm) oltre il taglio su alto, basso ed esterno; solo per file a formato fisso (PDF pronti per la stampa); **le copertine richiedono sempre abbondanza**.
- Immagini: minimo 300 DPI, al 100%, appiattite su un solo livello; sotto 200 DPI è bassa risoluzione.
- **Non letto**: formato del file interno richiesto (PDF presumibilmente, da confermare sulla pagina "Save your interior file"), obbligo di font incorporati (pagina sui font), guida alla copertina della brossura e template, tasse, pagamenti, ISBN.
- Kindle Create non è supportato per brossure con tabelle, note a piè di pagina o immagini a tutta pagina.

## 2. Cosa produce oggi `book/build_book.py` e cosa manca
| Uscita | Stato | Note |
|---|---|---|
| **HTML** (`libro.html`) | produce | Veste del sito (theme.css inline), indice navigabile, stazioni, richiami ai moduli con link al repository |
| **PDF brossura** (`--pdf`, 6 x 9 in) | produce, con Edge/Chrome già installato (provato con Edge) | Margini interni 16 mm (0,63 in: copre fino a 500 pagine), esterni 13 mm, alto 18 mm, basso 20 mm; intestazioni corrente e numeri di pagina. Non provato nel controllo di KDP. Il PDF usa il carattere Red Hat Display solo se il computer è online al momento della stampa (carica da Google Fonts, come fanno le slide): per KDP conviene scaricare il font in locale e incorporarlo, e controllare che i font siano incorporati nel PDF. Nessuna abbondanza (il contenuto non arriva al bordo) |
| **EPUB 3** (`--epub`) | produce, XML ben formato | **Non validato con epubcheck** né aperto in Kindle Previewer (non installati). Il CSS del tema usa grid e gradienti: va verificato come si vede su Kindle; una versione eBook probabilmente chiede un CSS più semplice. Manca la copertina |
| **Copertina** eBook (JPEG 2.560 x 1.600) e brossura (PDF con dorso e abbondanza) | **manca** | Serve il numero di pagine finale e un'immagine: da fare a parte (grafica) |
| **QR code** (repo o sito) | **manca** | Vedi sotto |
| Validazione KDP (Previewer, controllo file) | **manca** | Passo del proprietario |

Nessuna dipendenza nuova: libreria standard più `markdown` (già in `requirements.txt`).

## 3. QR code: specifica
La libreria standard di Python non genera QR code e non abbiamo aggiunto dipendenze. Opzioni: (a) il proprietario genera il QR con uno strumento fidato offline e lo inserisce come SVG nel colophon e in quarta di copertina; (b) se si accetta una dipendenza, la libreria `segno` o `qrcode` (da elencare nella PR prima di installare). Contenuto: `https://github.com/ViciusLio/databricks-academy` (repository) o `https://viciuslio.github.io/databricks-academy/` (sito). Livello di correzione errori M, margine bianco (quiet zone) di 4 moduli, lato stampato almeno 2 cm, solo nero su bianco.

## 4. Licenza del repository: opzioni (decide il proprietario)
Al 2026-12-22 (verifica del coordinatore) e ancora oggi nel checkout, il repository pubblico **non ha un file LICENSE**: per impostazione predefinita tutti i diritti sono riservati, quindi nessuno può legalmente riusare o copiare niente, pur essendo pubblico. Non scegliamo noi.

| Opzione | Per | Contro |
|---|---|---|
| **CC BY-NC-SA 4.0** per testi e slide | Chi riusa deve citarti; vietato l'uso commerciale; le opere derivate restano libere alle stesse condizioni | "Non commerciale" è un concetto ambiguo (per esempio nelle aziende, nei corsi a pagamento); incompatibile con altre licenze; non adatta al codice |
| **CC BY 4.0** per testi e slide | Massima diffusione; solo attribuzione | Chiunque può rivendere il testo, anche in concorrenza con il tuo libro |
| **CC BY-NC-ND 4.0** | Nessuna opera derivata e nessun uso commerciale | Impedisce traduzioni e adattamenti da parte di altri; l'Academy nasce modulare e riusabile |
| **MIT** per codice (lab, script) | Brevissima, molto compresa, permissiva | Nessuna concessione esplicita di brevetti; chi usa può chiudere le proprie modifiche |
| **Apache-2.0** per codice | Concede esplicitamente i diritti di brevetto, ha una clausola di marchio | Più lunga; richiede di conservare gli avvisi |
| **Tutti i diritti riservati** (stato attuale) | Massimo controllo, nessuna scelta da fare | Il repository pubblico resta, di fatto, non riusabile; scoraggia segnalazioni e contributi |

Combinazione tipica: testi sotto CC BY-NC-SA o CC BY, codice sotto MIT o Apache-2.0, con file e avvisi che dicono cosa copre cosa. Due note: (1) il titolare del diritto può dare licenze aperte al pubblico e vendere comunque il libro: le due cose non si escludono; tienilo però documentato, perché KDP può chiedere conferma dei diritti se il contenuto è anche liberamente disponibile online; (2) la scelta non cambia la regola su Dante (pubblico dominio) né le citazioni brevi della documentazione, che restano sotto i loro diritti. Non è consulenza legale: se la vendita conta, serve un parere.
