# Riepilogo teoria: Delta Lake, il ciclo di vita di una tabella

Ogni affermazione è seguita dalla pagina ufficiale. Docs letti il 2026-12-22; le pagine riportano date di aggiornamento di dicembre 2026, quindi ricontrolla prima di citare numeri.

## Concetti chiave
- **Delta Lake** è lo storage layer delle tabelle lakehouse su Databricks: file dati Parquet più un transaction log basato su file (ACID, metadati scalabili). È il formato di default. [docs](https://docs.databricks.com/aws/en/delta/)
- **Versioni e log.** Ogni scrittura crea una nuova versione. Le versioni sono file JSON nella cartella del log, aggregate in checkpoint Parquet; la frequenza dei checkpoint non è sotto il tuo controllo. [docs](https://docs.databricks.com/aws/en/delta/history)
- **Isolamento.** Le letture usano snapshot isolation. Il livello di scrittura di default è WriteSerializable; Serializable è il più forte e si imposta con `delta.isolationLevel`. [docs](https://docs.databricks.com/aws/en/optimizations/isolation/isolation-levels)
- **Managed table** (Unity Catalog): tipo di tabella di default e raccomandato; `CREATE TABLE` senza `USING` crea una tabella Delta. Dopo `DROP TABLE` sono recuperabili per 7 giorni di default, poi un purge asincrono elimina i file. `UNDROP TABLE` può recuperare tabelle managed ed external eliminate. [docs](https://docs.databricks.com/aws/en/tables/managed)
- **Liquid clustering** sostituisce partitioning e `ZORDER`, è GA per le tabelle Delta con Databricks Runtime 15.4 LTS e successivi, ammette fino a quattro chiavi ed è raccomandato per tutte le nuove tabelle. [docs](https://docs.databricks.com/aws/en/tables/clustering)
- **MERGE** fa upsert in un solo commit atomico con `WHEN MATCHED`, `WHEN NOT MATCHED` e `WHEN NOT MATCHED BY SOURCE`. [docs](https://docs.databricks.com/aws/en/delta/merge)
- **Time travel**: `VERSION AS OF`, `TIMESTAMP AS OF`, `@v<n>`; `RESTORE TABLE ... TO VERSION AS OF` (serve MODIFY). La history si tiene 30 giorni di default (`delta.logRetentionDuration`), i file dati 7 giorni (`delta.deletedFileRetentionDuration`). [docs](https://docs.databricks.com/aws/en/delta/history)
- **OPTIMIZE** riscrive i file (su una tabella clustered, per chiavi di clustering); **VACUUM** rimuove i file inutilizzati, soglia di default 7 giorni. [OPTIMIZE](https://docs.databricks.com/aws/en/tables/operations/optimize), [VACUUM](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- **Predictive optimization** esegue automaticamente OPTIMIZE, VACUUM e ANALYZE sulle managed table di Unity Catalog ed è abilitata di default. [docs](https://docs.databricks.com/aws/en/optimizations/predictive-optimization)

## Best practice
- Crea le tabelle nuove come managed con `CLUSTER BY`; scegli le chiavi tra le colonne che filtri di più. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Non partizionare sotto 1 TB; tra 1 TB e 100 TB usa il liquid clustering; se partizioni comunque, almeno 1 GB per partizione. [partitions](https://docs.databricks.com/aws/en/tables/partitions)
- Lascia la manutenzione alla predictive optimization e togli i tuoi job OPTIMIZE schedulati. Senza di essa i docs raccomandano di eseguire OPTIMIZE di frequente, e ricordano che OPTIMIZE non rimuove i vecchi file, VACUUM sì. [best practices](https://docs.databricks.com/aws/en/delta/best-practices), [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Tieni la retention del VACUUM a 7 giorni o più; fai l'anteprima con `VACUUM table DRY RUN`. [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- Per un time travel oltre i 7 giorni alza entrambe le proprietà di retention; i docs consigliano altrimenti di usare solo gli ultimi 7 giorni. [history](https://docs.databricks.com/aws/en/delta/history)
- Deduplica la source del MERGE: "solo una riga della source può corrispondere a una data riga del target". [merge](https://docs.databricks.com/aws/en/delta/merge)
- Abilita la schema evolution per singola istruzione (`MERGE WITH SCHEMA EVOLUTION`, `mergeSchema`), non con l'impostazione Spark globale, che i docs non raccomandano in produzione. [update-schema](https://docs.databricks.com/aws/en/delta/update-schema)
- Vuoi sapere cosa ha fatto la predictive optimization? Interroga `system.storage.predictive_optimization_operations_history`. [docs](https://docs.databricks.com/aws/en/optimizations/predictive-optimization)

## Trappole comuni
- Accorciare la retention del VACUUM: time travel e RESTORE verso versioni vecchie smettono di funzionare; il controllo di sicurezza si può disattivare, quindi non farlo. [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- `CLUSTER BY` insieme a partitioning o `ZORDER`: non compatibili. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Una tabella clustered usa Delta writer version 7 e reader version 3 e il protocollo non si può declassare: controlla i tuoi lettori prima di convertire. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
- Gli aggiornamenti di schema confliggono con tutte le scritture concorrenti e terminano gli stream che leggono la tabella. [update-schema](https://docs.databricks.com/aws/en/delta/update-schema)
- Deletion vectors: se le tabelle nuove li ricevono dipende da un'impostazione del workspace il cui default varia per region. I dati delle righe cancellate richiedono `REORG TABLE ... APPLY (PURGE)` prima che VACUUM li rimuova. [deletion vectors](https://docs.databricks.com/aws/en/delta/deletion-vectors), [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum)
- Il periodo di recupero del drop configurabile (0 ore, oppure da 7 a 30 giorni) è in Public Preview; non contarci come GA. [managed tables](https://docs.databricks.com/aws/en/tables/managed)
- Free Edition: la pagina dei limiti elenca solo compute serverless e non cita Delta, managed table, OPTIMIZE, VACUUM né predictive optimization. Lì non siamo riusciti a confermarli (UNVERIFIED). [limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- Non insegnati come fatto perché non verificati: la sintassi di `UNDROP TABLE` (il comando esiste secondo la pagina delle managed table; la sua pagina di riferimento non è stata letta), un letterale `CLUSTER BY AUTO`, la sintassi di `ZORDER BY`.

## Quiz (5 domande, risposte in fondo)
1. Quali due parti formano una tabella Delta, e quale dice ai lettori quali file appartengono a una versione?
2. Un collega ha lanciato `VACUUM orders` con i default un'ora fa. Puoi ancora fare `RESTORE` alla versione di 3 giorni fa?
3. Crei una tabella con `CLUSTER BY (order_date)`. Puoi aggiungere anche `PARTITIONED BY (country)`?
4. Un MERGE fallisce e la source ha due righe con la stessa chiave. Qual è la soluzione?
5. Il tuo catalog ha la predictive optimization attiva. Quali tabelle copre, e cosa fai del tuo OPTIMIZE notturno?

**Risposte.**
1. File dati Parquet e transaction log; il log. [delta](https://docs.databricks.com/aws/en/delta/)
2. Di solito sì: la soglia di default è 7 giorni, quindi i file di una versione di 3 giorni fa ci sono ancora (salvo retention modificata). [vacuum](https://docs.databricks.com/aws/en/tables/operations/vacuum), [history](https://docs.databricks.com/aws/en/delta/history)
3. No: il clustering non è compatibile con partitioning o ZORDER. [clustering](https://docs.databricks.com/aws/en/tables/clustering)
4. Deduplica la source, così una riga source corrisponde a una sola riga target. [merge](https://docs.databricks.com/aws/en/delta/merge)
5. Solo le managed table di Unity Catalog; i docs consigliano di disattivare i job OPTIMIZE schedulati quando la usi. [predictive optimization](https://docs.databricks.com/aws/en/optimizations/predictive-optimization), [clustering](https://docs.databricks.com/aws/en/tables/clustering)

## Fonti ufficiali
- https://docs.databricks.com/aws/en/delta/
- https://docs.databricks.com/aws/en/delta/history
- https://docs.databricks.com/aws/en/delta/merge
- https://docs.databricks.com/aws/en/delta/update-schema
- https://docs.databricks.com/aws/en/delta/best-practices
- https://docs.databricks.com/aws/en/delta/deletion-vectors
- https://docs.databricks.com/aws/en/tables/managed
- https://docs.databricks.com/aws/en/tables/clustering
- https://docs.databricks.com/aws/en/tables/partitions
- https://docs.databricks.com/aws/en/tables/operations/optimize
- https://docs.databricks.com/aws/en/tables/operations/vacuum
- https://docs.databricks.com/aws/en/optimizations/predictive-optimization
- https://docs.databricks.com/aws/en/optimizations/isolation/isolation-levels
- https://docs.databricks.com/aws/en/getting-started/free-edition-limitations
