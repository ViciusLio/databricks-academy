# Riepilogo teoria: governance e qualità dei dati in Unity Catalog

Riepilogo del modulo 16, quello che completa il [modulo 02](../02-unity-catalog/theory.it.md). Ogni affermazione tecnica è seguita da un link ai docs ufficiali, letti il 2026-12-28 (con uno strumento che riassume: le parole sono parafrasate, riapri la pagina prima di citare un numero). Ciò che è **pratica nostra** è segnato "(pratica nostra)". Il lab **non è stato eseguito** su un workspace.

## Concetti chiave

**Due tipi di tag.** I governed tag sono "tag a livello account con regole imposte"; si possono ancora creare tag non governati. "Tag semplice" è parola nostra. ([Tag](https://docs.databricks.com/aws/en/database-objects/tags), [Governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/))

**Limiti dei tag.** 50 tag per oggetto, 1.000 tag di colonna per tabella, 256 caratteri per chiave e valore, chiavi sensibili alle maiuscole. Governed tag: 1.000 per account, 500 valori ammessi ciascuno. Le due pagine elencano caratteri vietati diversi. ([Tag](https://docs.databricks.com/aws/en/database-objects/tags), [Governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/))

**Assegnare i tag.** Essere owner dell'oggetto, o avere `APPLY TAG` più `USE SCHEMA` e `USE CATALOG`. Un governed tag richiede anche `ASSIGN` su di esso. ([Tag](https://docs.databricks.com/aws/en/database-objects/tags))

**Creare governed tag.** Serve `CREATE` a livello account; SQL `CREATE GOVERNED TAG` con elenco `VALUES` opzionale; modificare ed eliminare richiede `MANAGE`. ([Gestire i governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags), [Permessi](https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions))

**ABAC.** Le policy attaccate a catalog, schema o tabella (a livello metastore è Beta) valgono per tutto ciò che sta sotto. Le policy di row filter e column mask scelgono le colonne tramite governed tag. Le policy DENY e gli identity attributes sono Beta. ([ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/), [Concetti base](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts))

**ABAC contro mask di tabella.** "Per un filtro righe e un mascheramento colonne coerenti su molte tabelle, le policy ABAC sono l'approccio consigliato" (nostra traduzione dei docs). A livello di tabella: una mask per colonna, niente view, niente time travel, niente clone. ([Row filters e column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/))

**Data quality monitoring.** Due capacità: anomaly detection (freschezza e completezza per le tabelle di uno schema) e data profiling (statistiche e drift di una tabella), quest'ultimo "formerly known as Lakehouse Monitoring". ([Overview](https://docs.databricks.com/aws/en/data-quality-monitoring/), [Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/), [Data profiling](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/))

**Certificazione.** Il tag di sistema `system.certification_status` ha i valori `certified` e `deprecated`; serve `ASSIGN` su di esso. ([Certify e deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data))

**Lineage e impatto.** Il lineage è automatico e a livello colonna; l'impact analysis (Beta, attivata da un account admin) elenca gli asset a valle. ([Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage), [Impact analysis](https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis))

## Chi può fare cosa (come lo dicono i docs)

| Azione | Chi | Fonte |
|---|---|---|
| Dare privilegi su un oggetto | owner, owner del catalog o schema che lo contiene, `MANAGE`, metastore admin | [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/) |
| Creare un governed tag | `CREATE` a livello account (admin account e workspace di default) | [Permessi](https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions) |
| Attaccare un governed tag | `ASSIGN` sul tag e `APPLY TAG` sull'oggetto | [Concetti base](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts) |
| Creare una policy ABAC | `MANAGE` o ownership dove si attacca, più `EXECUTE` sulla funzione | [Policy](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies) |
| Certificare o deprecare | `ASSIGN` su `system.certification_status`, più `APPLY TAG` | [Certify e deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data) |
| Attivare l'anomaly detection | `MANAGE` sullo schema o sul suo catalog | [Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/) |
| Creare un data profile | `USE CATALOG`, `USE SCHEMA`, `SELECT` e `MANAGE` | [Data profiling](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/) |
| Commentare tabella o colonna | owner, o `MODIFY` e `SELECT` più `USE CATALOG`, `USE SCHEMA`; view: solo owner | [Commenti](https://docs.databricks.com/aws/en/comments/) |

`MANAGE` permette di gestire privilegi, trasferire l'ownership ed eliminare un oggetto senza esserne owner; `ALL PRIVILEGES` non lo include. ([Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference))

## La mappa della qualità (pratica nostra)

| Domanda | Controllo | Modulo |
|---|---|---|
| Può entrare una riga sbagliata? | `NOT NULL` e `CHECK` di Delta sono applicati; primary key, foreign key, unique sono solo informativi ([Constraint](https://docs.databricks.com/aws/en/tables/constraints)) | 03 |
| Una riga sbagliata è stata scartata o segnalata? | Expectation: warn, drop, fail ([Expectation](https://docs.databricks.com/aws/en/ldp/expectations)) | 05 |
| La tabella è fresca e completa? | Anomaly detection, data profiling | 16 |
| Chi la vede, è affidabile? | Tag, ABAC, certificazione | 02, 16 |
| Chi l'ha cambiata, chi è colpito? | Tabelle di audit e lineage, impact analysis ([Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage)) | 12, 16 |
| Gli altri possono averla in sicurezza? | Condividere la tabella certified | 15 |

## Buone pratiche

- Attacca le policy ABAC in alto, di solito al catalog: lo consigliano i docs. ([Concetti base](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts))
- Tratta chi può assegnare un governed tag come una decisione di sicurezza: i docs chiamano il tagging un confine di sicurezza. ([Concetti base](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts))
- Elimina la policy prima del governed tag che usa. ([Gestire i governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags))
- Dai `BROWSE` sui catalog a tutti gli account users, così si può trovare e richiedere un dato: lo raccomandano i docs. ([Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference))
- Leggi l'etichetta Beta della funzione esatta: l'anomaly detection ha parti Beta (percent null, completeness slicing, incidenti risolti di recente). ([Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/))
- (pratica nostra) Scrivete cosa significa "certified" per il vostro team e chi può impostarlo.
- (pratica nostra) Dai i diritti su tag e policy a gruppi, non a persone.
- (pratica nostra) Tieni in Git l'SQL di tag e policy, anche se il bundle non lo può deployare.

## Strumenti e connettori

- Bundle: `schemas` e `grants` sì; `data_quality_monitors` (solo direct engine, CLI 1.24.0+); nessuna chiave per governed tag, ABAC, mask o certificazione trovata (2026-12-28). ([Risorse dei bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))
- Data profiling da codice: Python SDK `databricks-sdk` 0.68.0 o più recente. ([Pagina API](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/create-monitor-api))
- Le due capacità girano su compute serverless e sono fatturate come DBU serverless; non diamo prezzi. ([Overview](https://docs.databricks.com/aws/en/data-quality-monitoring/))
- Free Edition: NON VERIFICATO, nessuna pagina letta nomina queste funzioni. Prova prima.

## Trappole comuni

- Eliminare un governed tag usato da una policy: le query nel suo ambito falliscono. ([Gestire i governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags))
- Usare un tag semplice in una policy: ABAC usa governed tag. ([Requisiti](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements))
- Aspettarsi che i tag della tabella arrivino alle colonne. ([Tag](https://docs.databricks.com/aws/en/database-objects/tags))
- Due policy in conflitto per lo stesso utente bloccano l'accesso con un errore; i clone di tabelle con ABAC non sono supportati. ([Requisiti](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements))
- Modificare un commento su una tabella trafficata: esegue un `ALTER`. ([Commenti](https://docs.databricks.com/aws/en/comments/))
- Il vecchio link `discover/certified-deprecated` dà 404; usa la pagina sotto data-governance. ([Certify e deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data))
- Punto aperto: la pagina filters-and-masks sembra ora consigliare la modalità ANSI; la review del modulo 02 non trovò quella frase. Riapri la pagina. ([Row filters e column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/))

## Quiz (5 domande, risposte in fondo)

1. Quale permesso, oltre a `APPLY TAG`, serve per attaccare un governed tag?
2. Cosa controlla l'anomaly detection, e su quali oggetti?
3. Dove vanno i risultati dell'anomaly detection?
4. Nomina due funzioni ABAC che sono Beta.
5. Quale risorsa del bundle copre un monitor di schema, e cosa richiede?

**Risposte.** 1) `ASSIGN` sul tag. 2) Freschezza e completezza, sulle tabelle di uno schema. 3) `system.data_quality_monitoring.table_results`. 4) Per esempio policy DENY, policy a livello metastore, identity attributes. 5) `data_quality_monitors` con `object_type: schema`; direct engine, CLI 1.24.0+.

## Fonti ufficiali
- [Tag](https://docs.databricks.com/aws/en/database-objects/tags), [Governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/), [Gestire i governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/manage-governed-tags), [Permessi dei governed tag](https://docs.databricks.com/aws/en/admin/governed-tags/manage-permissions)
- [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/), [Concetti base](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/core-concepts), [Policy](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/policies), [Requisiti](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/requirements), [Row filters e column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/)
- [Data quality monitoring](https://docs.databricks.com/aws/en/data-quality-monitoring/), [Anomaly detection](https://docs.databricks.com/aws/en/data-quality-monitoring/anomaly-detection/), [Data profiling](https://docs.databricks.com/aws/en/data-quality-monitoring/data-profiling/)
- [Certify e deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data), [Commenti](https://docs.databricks.com/aws/en/comments/), [Ricerca](https://docs.databricks.com/aws/en/search/), [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference)
- [Lineage](https://docs.databricks.com/aws/en/data-governance/unity-catalog/data-lineage), [Impact analysis](https://docs.databricks.com/aws/en/data-governance/unity-catalog/impact-analysis), [Constraint](https://docs.databricks.com/aws/en/tables/constraints), [Expectation](https://docs.databricks.com/aws/en/ldp/expectations), [Risorse dei bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
