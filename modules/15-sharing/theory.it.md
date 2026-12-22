# Riepilogo teorico: Condividere

Pagina di riepilogo del modulo 15. Ogni affermazione di fatto è seguita da un link ai docs ufficiali, letti il 2026-12-22. Quel che è **nostra** opinione è segnato come tale. I nomi cambiano in fretta: questa è una fotografia, riapri le pagine prima di insegnarla.

## Concetti chiave

**Il nome.** Le pagine dei docs sotto `/delta-sharing/` si intitolano OpenSharing, descritta come "the secure data sharing platform in Databricks". Le pagine lette non descrivono un cambio di nome; i nomi degli eventi di audit iniziano ancora con `deltaSharing`. ([Overview](https://docs.databricks.com/aws/en/opensharing/), [Audit](https://docs.databricks.com/aws/en/opensharing/audit-logs))

**Provider, share, recipient.** Il provider condivide; uno share è un insieme di asset con un nome; un recipient è l'oggetto che rappresenta chi riceve. ([Overview](https://docs.databricks.com/aws/en/delta-sharing/))

**Due tipi di recipient.** Databricks-to-Databricks: il recipient ha un workspace su un metastore Unity Catalog e non serve un token; i dati compaiono nel suo workspace. Open: bearer token (file di credenziali più link di attivazione) o federazione OIDC. La FAQ dice che non serve Unity Catalog per condividere o consumare, ma serve un workspace UC per gestire gli share via UC. ([Overview](https://docs.databricks.com/aws/en/delta-sharing/), [Databricks-to-Databricks](https://docs.databricks.com/aws/en/delta-sharing/share-data-databricks), [Open sharing](https://docs.databricks.com/aws/en/delta-sharing/share-data-open))

**Cosa si può condividere.** Tabelle e partizioni, streaming table, viste, materialized view, metric view, volumi, notebook, UDF Python, modelli AI, Genie Agents, interi schemi, e altro secondo la pagina. Uno share contiene asset di un solo metastore. Notebook, volumi e modelli AI solo Databricks-to-Databricks. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Overview](https://docs.databricks.com/aws/en/delta-sharing/))

**Il SQL.** `CREATE SHARE [IF NOT EXISTS] <share> [COMMENT "..."]`; `ALTER SHARE <share> ADD TABLE <c>.<s>.<t> [WITH HISTORY | WITHOUT HISTORY]`; `CREATE RECIPIENT [IF NOT EXISTS] <r> USING ID '<sharing-identifier>'`; `GRANT SELECT ON SHARE <share> TO RECIPIENT <r>`; `REVOKE SELECT ON SHARE <share> FROM RECIPIENT <r>`. Lato recipient: `CREATE CATALOG [IF NOT EXISTS] <c> USING SHARE <provider>.<share>`. SELECT è l'unico privilegio su uno share. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Create a recipient](https://docs.databricks.com/aws/en/delta-sharing/create-recipient), [Grant access](https://docs.databricks.com/aws/en/delta-sharing/grant-access), [Read shared data](https://docs.databricks.com/aws/en/opensharing/read-data-databricks))

**Privilegi.** `CREATE SHARE` per gli share; metastore admin o `CREATE RECIPIENT` per i recipient; owner dello share più `USE CATALOG`, `USE SCHEMA` e `SELECT` sulle tabelle aggiunte; i recipient hanno bisogno di `USE PROVIDER` per vedere gli share e di `CREATE CATALOG` (o metastore admin) per montarne uno. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Create a recipient](https://docs.databricks.com/aws/en/delta-sharing/create-recipient), [Read shared data](https://docs.databricks.com/aws/en/opensharing/read-data-databricks))

**Storico.** Le tabelle condivise da Databricks Runtime 16.2 o superiore hanno `WITH HISTORY` di default; le versioni precedenti `WITHOUT HISTORY`. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))

**Commenti e tag.** I commenti esistono su securable UC e colonne; `BROWSE` permette di leggerli. I tag sono coppie chiave/valore, assegnati con `APPLY TAG` più `USE SCHEMA` e `USE CATALOG` (o dall'owner); limiti: 50 per oggetto, 256 caratteri per chiave e valore, alcuni caratteri vietati nelle chiavi. ([Comments](https://docs.databricks.com/aws/en/comments/), [Tags](https://docs.databricks.com/aws/en/database-objects/tags))

**Certified.** Il governed tag di sistema `system.certification_status` vale `certified` o `deprecated`; serve `ASSIGN` sul tag. Domains e subdomains raggruppano gli asset per scopo di business nella pagina Discover. ([Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data), [Domains](https://docs.databricks.com/aws/en/uc-semantics/domains))

**Self-service.** Genie One permette agli utenti di business di esplorare dashboard AI/BI e dati; i Genie Agents li configurano i team dati. Dettagli: modulo 14. ([Genie](https://docs.databricks.com/aws/en/genie/))

**Bundle.** L'elenco delle risorse non ha una chiave per share o recipient (verificato 2026-12-22); tra i 44 tipi ci sono `jobs`, `schemas`, `volumes`, `dashboards`, `genie_spaces`, `genie_agents`. ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))

**Template.** Un template custom è un `databricks_template_schema.json` più una cartella `template/` con templating Go; `databricks bundle init` accetta un percorso locale o un URL; con un URL Git il file schema deve stare nella radice. ([Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates))

## Buone pratiche

1. **Condividi da gold documentato.** Metti commenti e tag prima dello share, così i recipient li vedono. ([Comments](https://docs.databricks.com/aws/en/comments/), [Tags](https://docs.databricks.com/aws/en/database-objects/tags))
2. **Mantieni i privilegi che reggono lo share.** Se perdi SELECT su una tabella condivisa, il recipient perde l'accesso. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
3. **Preferisci Databricks-to-Databricks quando il recipient ha Unity Catalog:** nessun file di credenziali da proteggere. ([Recipient access](https://docs.databricks.com/aws/en/opensharing/recipient))
4. **Per i recipient open, fai scadere i token**, come raccomandano i docs. ([Open sharing](https://docs.databricks.com/aws/en/delta-sharing/share-data-open))
5. **Fai audit.** Gli eventi di sharing sono nella system table di audit. ([Audit](https://docs.databricks.com/aws/en/opensharing/audit-logs))
6. **Tieni il SQL degli share in Git** accanto al bundle, perché gli share non sono risorse del bundle. (Nostra pratica; l'assenza è da [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources).)
7. **Metti la struttura in un template** e provalo con `bundle init`. (Nostra pratica; i meccanismi in [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates).)
8. **Runbook, percorso di onboarding, peer review** per ogni bundle da cui altri dipendono. (Nostra raccomandazione. Strumenti: [CI/CD](https://docs.databricks.com/aws/en/dev-tools/ci-cd/), [review delle pull request su GitHub](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews).)

## Limiti e costi (come dichiarati il 2026-12-22)

- I cloud token valgono fino a un'ora; revocare ferma i nuovi token, quelli emessi vivono fino alla scadenza. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- I bearer token dell'open sharing valgono al massimo un anno; il file di credenziali si scarica una volta. ([Recipient access](https://docs.databricks.com/aws/en/opensharing/recipient))
- Costi: la FAQ elenca compute, storage ed egress addebitati dal vendor cloud; dichiara che lo sharing nella stessa region non ha costi di egress. Non diamo prezzi. ([Overview](https://docs.databricks.com/aws/en/delta-sharing/))
- Free Edition: la pagina dei limiti non menziona lo sharing (UNVERIFIED); gli account Free non possono diventare provider Marketplace. ([Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations))

## Trappole comuni

- Perdere i privilegi sottostanti. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Mischiare metastore in uno share. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Aspettarsi che revoke tagli subito i token già emessi. ([Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share))
- Modificare un commento su una tabella molto usata senza pensarci: parte un ALTER. ([Comments](https://docs.databricks.com/aws/en/comments/))
- Caratteri vietati nelle chiavi dei tag. ([Tags](https://docs.databricks.com/aws/en/database-objects/tags))
- Cercare una chiave `shares:` in `databricks.yml`. ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))

## Quiz (5 domande, risposte in fondo)

1. Qual è l'unico privilegio che si può dare su uno share?
2. Cita una cosa che solo lo sharing Databricks-to-Databricks supporta.
3. Quale chiave di tag porta lo stato certified, e cosa serve per impostarla?
4. Cosa deve stare nella radice di un repo Git usato come template?
5. Perché il SQL dello share sta in un file e non in `resources/`?

**Risposte.** 1) `SELECT`. 2) Condivisione di notebook, volumi o modelli AI. 3) `system.certification_status`; `ASSIGN` sul governed tag più `APPLY TAG`, `USE SCHEMA`, `USE CATALOG`. 4) `databricks_template_schema.json`. 5) L'elenco delle risorse non ha una chiave per share o recipient (verificato 2026-12-22).

## Fonti ufficiali
- [Sharing overview](https://docs.databricks.com/aws/en/delta-sharing/), [OpenSharing](https://docs.databricks.com/aws/en/opensharing/)
- [Create a share](https://docs.databricks.com/aws/en/delta-sharing/create-share), [Create a recipient](https://docs.databricks.com/aws/en/delta-sharing/create-recipient), [Grant access](https://docs.databricks.com/aws/en/delta-sharing/grant-access)
- [Comments](https://docs.databricks.com/aws/en/comments/), [Tags](https://docs.databricks.com/aws/en/database-objects/tags), [Certify and deprecate](https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [Templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)
