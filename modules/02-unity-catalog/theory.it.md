# Riepilogo teorico: Unity Catalog e governance

Unity Catalog è "il livello di governance unificato per dati e AI integrato in Databricks". Ogni affermazione rimanda alla pagina ufficiale. Verificato il 2026-12-22. Rivisto in modo indipendente il 2026-12-22 (vedi REVIEW.md); il lab non è stato eseguito.

## Concetti chiave

- **Securable object e namespace.** Gli asset governati sono securable object su cui si danno permessi. Tabelle, view, metric view, volume, funzioni, modelli e servizi usano il namespace a tre livelli `catalog.schema.oggetto`. [Overview Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
- **Oggetti a livello di metastore.** Storage credential, external location, connection e share stanno direttamente sotto il metastore, non sotto i catalog. [Overview Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
- **Gerarchia in testo.** Metastore, poi catalog, poi schema, poi tabelle, view, volume, funzioni e modelli. [Reference dei privilegi](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- **Tabelle managed ed external.** Le managed sono "il tipo di tabella predefinito e raccomandato"; i file stanno nello schema o catalog che le contiene. [Managed tables](https://docs.databricks.com/aws/en/tables/managed) Il drop di una external toglie i metadati ma non i file; per crearla serve una `LOCATION` in una external location registrata. [External tables](https://docs.databricks.com/aws/en/tables/external)
- **Recupero dopo il drop.** Le managed sono recuperabili per 7 giorni per default (`UNDROP TABLE`); il periodo è configurabile (indicato come Public Preview). [Managed tables](https://docs.databricks.com/aws/en/tables/managed)
- **Volume.** Path `/Volumes/<catalog>/<schema>/<volume>/<path>/<file-name>`. Managed: layout e cancellazione gestiti da Unity Catalog (recupero di 7 giorni); external: i dati restano nello storage cloud quando elimini il volume. I file di un volume non si registrano come tabelle. Serve uno SQL warehouse o Databricks Runtime 13.3 LTS o superiore. [Volumes](https://docs.databricks.com/aws/en/volumes/)
- **Punto di partenza.** All'inizio gli utenti non hanno accesso ai dati del metastore. Ogni oggetto ha un owner con tutti i privilegi. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- **Privilegi.** `USE CATALOG` è un privilegio di utilizzo necessario per lavorare con gli oggetti di un catalog (da solo non dà accesso ai dati); `USE SCHEMA` è l'equivalente per lo schema; `SELECT` interroga tabelle e view; `MODIFY` inserisce, aggiorna, cancella; `CREATE TABLE`, `CREATE VOLUME`, `READ VOLUME`, `WRITE VOLUME`, `MANAGE` (gestire privilegi, trasferire ownership, rinominare, eliminare). [Reference dei privilegi](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges) `SELECT` e `MODIFY` richiedono anche `USE CATALOG` e `USE SCHEMA` (e `MODIFY` richiede anche `SELECT`). Un grant su catalog o schema può coprire gli oggetti figli presenti e futuri.
- **Dare, togliere, ispezionare.** `GRANT <privilegio> ON <tipo> <nome> TO <principal>`, `REVOKE ... FROM`, `SHOW GRANTS ON SCHEMA main.default`; `DESCRIBE <tipo> EXTENDED` mostra l'owner; `ALTER <tipo> <nome> OWNER TO <principal>` lo trasferisce. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- **Chi può dare permessi.** L'owner, l'owner del catalog o schema contenitore, chi ha `MANAGE`, un metastore admin. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- **Row filter e column mask.** Un row filter è una UDF SQL che restituisce boolean (uno per tabella); una column mask è una UDF SQL che restituisce il valore originale o mascherato (una per colonna). [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/) Si applicano con `ALTER TABLE t SET ROW FILTER f ON (col)` e `ALTER TABLE t ALTER COLUMN c SET MASK m`; si tolgono con `DROP ROW FILTER` e `DROP MASK`. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- **Privilegi per le mask.** `EXECUTE` sulla funzione più `USE SCHEMA` e `USE CATALOG`; su una tabella esistente: owner, oppure `MANAGE` e `SELECT`. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- **Compute per le mask.** SQL warehouse, oppure standard access mode su DBR 12.2 LTS o superiore; dedicated access mode su DBR 15.4 LTS o superiore. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- **ABAC.** L'accesso dipende da attributi come i governed tag; le policy si attaccano a catalog, schema o tabella (a livello di metastore è Beta). La doc raccomanda ABAC per filtri e mask coerenti su molte tabelle. [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/), [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- **Tag.** `ALTER TABLE t ALTER COLUMN c SET TAGS ('pii' = 'ssn')`. I governed tag sono a livello account, con valori da una tag policy. Limiti: 50 tag per oggetto, 256 caratteri per chiave o valore. Serve essere owner, oppure `APPLY TAG` più `USE SCHEMA` e `USE CATALOG`. [Tags](https://docs.databricks.com/aws/en/database-objects/tags)
- **Lineage.** Catturato in automatico per le query su Databricks, fino alla colonna; si vede in Catalog Explorer, scheda Lineage della tabella; serve almeno `BROWSE` sul catalog padre; anche in `system.access.table_lineage` e `column_lineage`. Niente prima del 1 settembre 2024. [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- **Bundle.** `schemas` e `volumes` sono tipi di risorsa con `grants` (lista di `principal` e `privileges`) dentro ogni risorsa; un `grants` al livello più alto non è supportato. L'owner dello schema è sempre l'utente del deploy. Volume: `volume_type` è `EXTERNAL` o `MANAGED`; i managed devono omettere `storage_location`; in development mode i volume non hanno prefisso. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

## Buone pratiche

- Dai i permessi ai gruppi, non alle singole persone. Gli esempi della doc usano tutti gruppi; la regola è una nostra abitudine, non un requisito documentato. [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- Dai i permessi a livello di schema (`CREATE TABLE`, `CREATE VOLUME`) e `EXECUTE` funzione per funzione. [Reference dei privilegi](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- Preferisci tabelle e volume managed, a meno che servano accessi esterni ai file. [Managed tables](https://docs.databricks.com/aws/en/tables/managed), [Volumes](https://docs.databricks.com/aws/en/volumes/)
- Per l'accesso ai file usa i volume invece di privilegi larghi sui file. [Reference dei privilegi](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- Mask per poche tabelle; passa ad ABAC quando la stessa regola si ripete su molte. [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- Fai combaciare il tipo del parametro della funzione mask con il tipo della colonna: con ANSI mode spento i valori non convertibili diventano NULL in silenzio. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- Tieni schemi, volume e grant in un bundle; usa `lifecycle.prevent_destroy` sulle risorse da non perdere (la chiave esiste; la doc non la descrive per gli schemi, quindi provala). [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

## Trappole comuni

- `SELECT` senza `USE SCHEMA` e `USE CATALOG`: l'utente non legge. [Reference dei privilegi](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- Eliminare la funzione di una mask o di un row filter prima di toglierla dalla tabella: la tabella può diventare inaccessibile. Prima `DROP MASK` o `DROP ROW FILTER`. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- Mask e filter non si applicano alle view; time travel, clone, API Delta Lake e accesso ai file per path non sono supportati su queste tabelle. Vedi l'elenco completo dei limiti. [Filters and masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- Le UDF Python come mask vanno incapsulate in una UDF SQL. [Apply manually](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- Dimenticare i dati di una external dopo il drop: i file restano nello storage cloud e vanno cancellati a mano. [External tables](https://docs.databricks.com/aws/en/tables/external)
- Aspettarsi che `run_as` del bundle cambi l'ownership dello schema: per gli schemi viene ignorato. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- Aspettarsi lineage per dati precedenti al 1 settembre 2024 o per oggetti rinominati. [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- Dare per scontato che Free Edition supporti ogni passo del lab: le pagine Free Edition non nominano Unity Catalog, grant, mask o bundle (NON VERIFICATO). [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 domande, risposte in fondo)

1. Quali privilegi servono a un utente per eseguire `SELECT` su `main.sales.orders`?
2. Che fine fanno i file se elimini una tabella external? E una managed?
3. Quale istruzione collega una funzione mask a una colonna?
4. Perché devi eseguire `DROP MASK` prima di `DROP FUNCTION`?
5. In un bundle, dove metti i `grants` di uno schema?

**Risposte.** 1) `USE CATALOG` su `main`, `USE SCHEMA` su `main.sales`, `SELECT` sulla tabella (anche ereditato da un livello superiore). 2) External: i file restano; managed: cancellati dopo il periodo di recupero (default 7 giorni). 3) `ALTER TABLE t ALTER COLUMN c SET MASK fn`. 4) Altrimenti la tabella può diventare inaccessibile. 5) Dentro la risorsa schema, in `resources.schemas.<nome>.grants`, come `principal` più `privileges`.

## Fonti ufficiali

- [Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
- [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/)
- [Reference dei privilegi](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges)
- [Row filter e column mask](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- [Applicare filter e mask a mano](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)
- [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/)
- [Tags](https://docs.databricks.com/aws/en/database-objects/tags)
- [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)
- [Volumes](https://docs.databricks.com/aws/en/volumes/), [Managed tables](https://docs.databricks.com/aws/en/tables/managed), [External tables](https://docs.databricks.com/aws/en/tables/external)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- [Limiti Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
