# Teoria di riepilogo: Medallion in pratica

Pagina di riepilogo del modulo 06. Ogni affermazione tecnica è seguita dal link alla documentazione ufficiale, letta il 22/12/2026. Ciò che è **nostra** opinione o scelta di progetto è segnato come tale. Nome del prodotto nella documentazione: "Spark Declarative Pipelines on Lakeflow" (nel corso diciamo Lakeflow Spark Declarative Pipelines, SDP).

## Concetti chiave

**Il pattern.** L'architettura medallion è una serie di livelli di dati che indicano la qualità dei dati nel lakehouse: bronze (grezzo), silver (validato), gold (arricchito). Lo scopo è migliorare struttura e qualità passo dopo passo, per questo si chiama anche architettura multi-hop. Seguirla è "una best practice consigliata ma non un obbligo". ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Chi usa quale livello.** Bronze: data engineer, data operations, compliance e audit. Silver: data engineer, analisti, data scientist. Gold: business analyst, sviluppatori BI, data scientist e ML engineer, dirigenti, team operativi. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Bronze.** Conserva lo stato grezzo della sorgente, cresce in append, serve i carichi che costruiscono silver (non gli analisti), è l'unica fonte di verità e permette di rielaborare e fare audit. Validazione minima: salva la maggior parte dei campi come string, VARIANT o binario e aggiungi colonne di metadati come `_metadata.file_name`. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Silver.** Si costruisce leggendo tabelle bronze (o altre silver). Databricks sconsiglia di scrivere in silver direttamente dall'ingestion. Le letture da bronze dovrebbero essere in gran parte in streaming quando le sorgenti sono solo in append; le letture batch sono per dataset piccoli. Silver include sempre almeno una rappresentazione validata e non aggregata di ogni record. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Gold.** Viste molto raffinate per analytics, dashboard, ML. Modellata con un modello dimensionale (relazioni e misure). Alcuni clienti hanno più livelli gold (HR, finanza, IT). La storia ampia si legge di solito da silver e non si materializza in gold. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

**Change data capture (CDC).** Un feed CDC porta, per ogni modifica, l'operazione (INSERT, UPDATE, DELETE), i dati e un numero di sequenza o un timestamp che dà un ordine deterministico, così gli arrivi in ritardo o fuori ordine vengono applicati correttamente. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))

**SCD Type 1 e Type 2.** Type 1 sovrascrive e tiene solo l'ultima versione di ogni record. Type 2 conserva tutta la storia; `__START_AT` e `__END_AT` indicano la validità di ogni versione e le righe attive hanno `__END_AT = NULL`. Le tabelle bitemporal (non trattate qui) aggiungono una seconda linea temporale. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture), [AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc))

**AUTO CDC.** Le API AUTO CDC sostituiscono le API APPLY CHANGES e hanno la stessa sintassi. `AUTO CDC` serve per una sorgente con feed CDC, `AUTO CDC FROM SNAPSHOT` per una sorgente che offre solo snapshot. Richiedono una pipeline serverless oppure l'edizione Pro o Advanced. ([AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc))

## Best practice

1. **Tieni bronze grezzo e minimale.** Salva i campi come string, VARIANT o binario e aggiungi colonne di provenienza. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
2. **Non scrivere in silver direttamente dall'ingestion.** Leggi da bronze (la doc non lo consiglia). ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
3. **Usa streaming table per l'ingestion ed expectation per i controlli.** Databricks raccomanda le streaming table per la maggior parte dei casi di ingestion e Auto Loader per i file in cloud storage o in un volume. Le expectation hanno tre azioni: warn (default, tiene le righe), drop, fail. ([Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load), [Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
4. **Valida prima di AUTO CDC.** AUTO CDC valuta le expectation sulla riga risultante nel target, non sul record di modifica in ingresso. ([AUTO CDC APIs, Limitations](https://docs.databricks.com/aws/en/ldp/cdc))
5. **Dai a ogni change feed una sequenza vera.** La colonna di sequenza deve essere ordinabile, i valori NULL non sono supportati e una chiave deve avere un solo aggiornamento per valore di sequenza. ([AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc), [Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))
6. **Scegli SCD Type 1 o 2 tabella per tabella, in base alla domanda.** Type 1 per "cosa è vero adesso", utile anche perché le materialized view a valle possono aggiornarsi in modo incrementale. Type 2 per audit, point-in-time e analisi di trend. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))
7. **Conserva le righe rifiutate.** La documentazione mostra un pattern di quarantena con expectation e tabelle private. Il nostro lab usa un filtro inverso più semplice con lo stesso scopo. ([Expectation patterns](https://docs.databricks.com/aws/en/ldp/expectation-patterns))
8. **Modella gold per chi legge.** Modello dimensionale, pre-aggregati per le domande ripetute (materialized view). ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
9. **Scegli la freschezza di proposito.** Ingestion incrementale continua: costo più alto e latenza più bassa; incrementale a trigger: costo più basso e latenza più alta. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
10. **Deposita i file in un volume di Unity Catalog** invece che in un percorso non governato, così lineage e controllo accessi arrivano fino alla landing zone. ([Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load))
11. **Parametrizza, non copiare.** I parametri di pipeline (solo SQL, valori stringa, sintassi `:nome`) fanno girare lo stesso codice su dev e prod. In un bundle stanno sotto `parameters:` della pipeline. ([Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters))
12. **Struttura e nomi (nostra opinione, non una regola della documentazione).** L'esempio della documentazione mette ogni livello in uno schema (`ops.bronze`, `ops.silver`, `ops.gold`). Scegli schema per livello o prefisso per livello, scrivi la regola e dai a ogni livello un responsabile e permessi propri. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))

## Strumenti e mattoni usati nel lab

| Pezzo | Cos'è | Docs |
|---|---|---|
| Streaming table | Tabella incrementale gestita da una pipeline; si alimenta con `STREAM read_files(...)` | [CREATE STREAMING TABLE](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table), [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files) |
| Materialized view | Risultato precalcolato e tenuto aggiornato dalla pipeline (gold) | [CREATE MATERIALIZED VIEW](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view) |
| Expectation | Controllo SQL con nome e un'azione in caso di violazione | [Expectations](https://docs.databricks.com/aws/en/ldp/expectations) |
| Flow AUTO CDC | Applica un change feed come SCD Type 1 o 2 | [AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc) |
| `try_cast` | Restituisce NULL invece di un errore se il valore non è valido | [try_cast](https://docs.databricks.com/aws/en/sql/language-manual/functions/try_cast) |
| Risorse del bundle | `schemas`, `volumes`, `pipelines`, `jobs` in YAML | [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) |
| `bundle run` | Esegue un job o una pipeline; `--params k=v` imposta i parametri del job | [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) |

## Trappole comuni

- **Ingestion direttamente in silver.** Cambi di schema e record corrotti diventano errori. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
- **Analisti che interrogano bronze.** Bronze non è pensata per loro. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
- **Expectation dopo AUTO CDC.** Vedono la riga target, non l'evento; inoltre le colonne NOT NULL di un target AUTO CDC vengono create nullable se non fanno parte di una primary key, quindi usa un'expectation per tenere fuori i NULL. ([AUTO CDC APIs, Limitations](https://docs.databricks.com/aws/en/ldp/cdc))
- **Expectation `fail` in una pipeline continua.** Un errore ferma il flow, tutti i flow dipendenti e la pipeline; in una pipeline triggered un flow che fallisce non fa fallire i flow paralleli. Per più controllo, separa la validazione in una pipeline a parte. ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
- **Un controllo che restituisce NULL.** Lezione nostra dal lab: una riga il cui controllo vale NULL può uscire sia dal percorso "valido" sia da quello di quarantena, se non la gestisci (`coalesce(..., false)`). Non è scritto nella documentazione: verificalo sui tuoi dati.
- **Scartare righe senza lasciare traccia.** `drop` conta le righe nelle metriche ma non le conserva; se ti servono, tieni una tabella di quarantena. ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
- **Limiti delle expectation.** I vincoli non possono usare funzioni Python personalizzate, chiamate esterne o subquery su altre tabelle; le metriche esistono solo per streaming table, materialized view e viste temporanee. ([Expectations](https://docs.databricks.com/aws/en/ldp/expectations))
- **Cambiare catalog o schema di default** di una pipeline senza nomi completi: la run successiva crea le tabelle nel nuovo posto e segna come inattive quelle vecchie. ([Use Unity Catalog with pipelines](https://docs.databricks.com/aws/en/ldp/unity-catalog))
- **Filtri sulle date in pipeline parametrizzate** possono causare un full refresh a ogni aggiornamento (filtrare su entrambi i lati di un intervallo invalida l'elaborazione incrementale delle materialized view). ([Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters))
- **Promesse sulla Free Edition.** Le pagine della Free Edition elencano le pipeline Lakeflow (una attiva per tipo) e il calcolo serverless, ma non citano CLI né bundle: NON VERIFICATO, prova prima di insegnarlo. ([Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations))

## Quiz (5 domande, risposte in fondo)

1. Nella tabella medallion della documentazione, chi è l'utente previsto di bronze e chi quello di gold?
2. Perché la documentazione sconsiglia di scrivere in silver direttamente dall'ingestion?
3. Un change feed ha `op` e `seq`. Un UPDATE più vecchio (seq 2) arriva dopo uno più nuovo (seq 3) per la stessa chiave. Con AUTO CDC SCD Type 1, quale versione resta nel target?
4. Perché i controlli di qualità vanno fatti prima del flow AUTO CDC e non sul suo target?
5. Il tuo capo vuole "tutta la storia degli indirizzi dei clienti per gli audit". SCD Type 1 o Type 2, e quali due colonne dicono se una riga è attuale?

### Risposte

1. Bronze: data engineer, data operations, compliance e audit. Gold: business analyst e sviluppatori BI, data scientist e ML engineer, dirigenti e decisori, team operativi. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
2. Scrivere direttamente dall'ingestion introduce errori dovuti a cambi di schema o record corrotti nelle sorgenti. ([Medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion))
3. La versione con seq 3. Gli eventi si applicano in ordine di sequenza e in SCD Type 1 gli eventi in ritardo più vecchi della versione attuale vengono scartati. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture), [AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc))
4. AUTO CDC valuta le expectation sulla riga risultante nel target, non sul record di modifica in ingresso. ([AUTO CDC APIs, Limitations](https://docs.databricks.com/aws/en/ldp/cdc))
5. SCD Type 2. `__START_AT` e `__END_AT`: una riga attuale ha `__END_AT = NULL`. ([Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture))

## Fonti ufficiali
- [What is the medallion lakehouse architecture?](https://docs.databricks.com/aws/en/lakehouse/medallion)
- [The AUTO CDC APIs](https://docs.databricks.com/aws/en/ldp/cdc)
- [Change data capture and snapshots](https://docs.databricks.com/aws/en/ldp/what-is-change-data-capture)
- [Manage data quality with pipeline expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- [Expectation recommendations and advanced patterns](https://docs.databricks.com/aws/en/ldp/expectation-patterns)
- [Load data in pipelines](https://docs.databricks.com/aws/en/ldp/load)
- [Use parameters with pipelines](https://docs.databricks.com/aws/en/ldp/parameters)
- [Use Unity Catalog with pipelines](https://docs.databricks.com/aws/en/ldp/unity-catalog)
- [CREATE STREAMING TABLE (pipelines)](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-streaming-table)
- [CREATE MATERIALIZED VIEW (pipelines)](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-create-materialized-view)
- [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files)
- [Develop pipelines with Declarative Automation Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/pipelines-tutorial)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Databricks Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
