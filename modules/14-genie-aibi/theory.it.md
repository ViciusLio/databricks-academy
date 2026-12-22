# Riepilogo teoria: Genie e AI/BI

Pagina di riepilogo del modulo 14. Ogni affermazione tecnica è seguita da un link alla documentazione ufficiale, letta il 2026-12-22. Ciò che è **opinione nostra** è segnalato. I nomi dei prodotti cambiano in fretta: questa è una fotografia, riapri le pagine prima di insegnarla.

## Concetti chiave

**La famiglia.** Genie è l'esperienza AI di Databricks per gli utenti. I membri: Genie One (interfaccia semplificata per utenti di business), Genie Agents (ambienti per dominio dove i team dati configurano dati affidabili, metriche e regole di business) e Genie Code (assistente AI per codice e dati per chi sviluppa). ([Genie](https://docs.databricks.com/aws/en/genie/))

**Il cambio di nome.** I Genie Spaces ora si chiamano Genie Agents; la documentazione dice che le funzionalità non cambiano. ([Release note di luglio 2026](https://docs.databricks.com/aws/en/release-notes/product/2026/july), [Genie Agents](https://docs.databricks.com/aws/en/genie-agents/))

**AI/BI.** La sezione AI/BI descrive una soluzione di business intelligence fatta di dashboard AI/BI, Genie Agents, Unity Catalog semantics e Genie One. La documentazione chiama dashboard e Genie Agents due esperienze complementari. ([AI/BI](https://docs.databricks.com/aws/en/ai-bi/), [Concetti AI/BI](https://docs.databricks.com/aws/en/ai-bi/concepts))

**Di cosa ha bisogno un Genie Agent.** Dataset registrati in Unity Catalog, più SQL di esempio, espressioni SQL e istruzioni testuali curate dal team dati. Richiede uno SQL warehouse pro o serverless. ([Genie Agents](https://docs.databricks.com/aws/en/genie-agents/), [Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))

**Metric view.** Una metric view separa la definizione delle misure dalle dimensioni: la metrica si definisce una volta e si interroga con qualsiasi raggruppamento disponibile. Sintassi: `CREATE VIEW ... WITH METRICS LANGUAGE YAML AS $$ ... $$`. Campi YAML di primo livello: `version`, `source`, `filter`, `joins`, `fields` (alias `dimensions`) e `measures`. ([Metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [Create](https://docs.databricks.com/aws/en/uc-semantics/metric-views/create), [Riferimento YAML](https://docs.databricks.com/aws/en/uc-semantics/metric-views/yaml-reference))

**Interrogarle.** Le misure si valutano con `MEASURE` e `SELECT *` non è supportato. Funzionano da SQL editor, notebook, dashboard, Genie Agents, alert e JDBC/ODBC. ([Query di una metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query))

**Dashboard.** Le dashboard AI/BI hanno creazione assistita dall'AI, collaborazione su bozze e pubblicazione, e si gestiscono con le Declarative Automation Bundles. ([Dashboard](https://docs.databricks.com/aws/en/dashboards/))

**Risorse del bundle.** La pagina delle risorse elenca `dashboards`, `genie_spaces` e `genie_agents` (chiavi YAML). I campi di `genie_agents` includono `display_name`, `warehouse_id`, `definition`; `genie_spaces` prende `warehouse_id` e `serialized_space` oppure `file_path`. Entrambe le chiavi Genie richiedono il deployment engine direct. La pagina indica `genie_agents` aggiunto nella CLI 1.29.0 e `genie_spaces` nella 1.3.0 (riletto sulla pagina il 2026-12-22). La pagina non dice quale chiave Genie sostituisce l'altra. ([Risorse del bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))

**Generate.** `databricks bundle generate` ha i sottocomandi `dashboard` e `genie-space`, che creano lo YAML della risorsa e il file di definizione da un oggetto esistente. Fare il deploy di un bundle con la configurazione generata crea una risorsa nuova, a meno che colleghi quella esistente (`--bind` è elencato per `generate dashboard`, non per `generate genie-space`; la pagina cita anche `bundle deployment bind`). Per le dashboard, `--force` sovrascrive una dashboard modificata nel workspace dopo l'ultimo deploy; senza, il deploy fallisce. ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands))

## Buone pratiche

1. **Documenta la gold in Unity Catalog.** Descrizioni di tabelle e colonne sono fondamentali per l'accuratezza; nomi chiari aiutano; controlla le descrizioni generate dall'AI. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
2. **Tieni la scrivania piccola.** Fino a 50 tabelle, viste o metric view per agent sono ammesse, ma il consiglio è cinque o meno; nascondi le colonne inutili. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up), [Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
3. **Fai join in anticipo con viste o metric view** per risolvere le ambiguità tra colonne. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
4. **Definisci ogni metrica di business una volta** in una metric view, così dashboard e Genie la condividono. ([Metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [Query](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query))
5. **Misura la qualità con i benchmark.** La documentazione considera pronto un agent con almeno cinque domande di benchmark e l'80% corretto nell'ultima esecuzione completa. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))
6. **Controlla i permessi.** Gli utenti finali hanno bisogno di SELECT sulle tabelle collegate e di CAN VIEW o CAN RUN sull'agent. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))
7. **Attenzione a row filter e mask.** Un row filter esclude l'intera tabella dal prompt matching; un column mask solo le colonne mascherate. ([Tune quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality))
8. **Usa uno SQL warehouse serverless** per le prestazioni, come consiglia la documentazione. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))
9. **Genera, non scrivere a mano,** i file di definizione di dashboard e Genie, e fai review in Git. (Nostra pratica; comandi in [bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands))
10. **Dashboard: conosci i limiti.** 15 pagine, 100 dataset, 100 widget per pagina, 100.000 righe di tabella mostrate. ([Limiti delle dashboard](https://docs.databricks.com/aws/en/dashboards/limits))

## Limiti e costi (come indicati il 2026-12-22)

- L'uso di Genie One e Genie Agents da parte degli utenti è gratuito fino al 31 gennaio 2027; i service principal sono esclusi e fatturati. Genie Code è a consumo, con una quota gratuita mensile per utente. I prezzi dopo quella data non sono indicati. ([Genie](https://docs.databricks.com/aws/en/genie/), [Release note di luglio 2026](https://docs.databricks.com/aws/en/release-notes/product/2026/july))
- Per agent: 100 istruzioni, 200 snippet di knowledge store ([Tune quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality)), 200.000 conversazioni, 10.000 messaggi per conversazione ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up)).
- Prompt matching: fino a 120 colonne, 1.024 valori distinti per colonna, 127 caratteri per valore. ([Tune quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality))

## Trappole comuni

- Nomi criptici e niente commenti: Genie lavora con quello che gli dai. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
- Troppe tabelle in un solo agent. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
- `SELECT *` o una colonna nuda invece di `MEASURE()` su una metric view. ([Query](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query))
- `bundle generate` e poi deploy senza bind: compare un oggetto nuovo. ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands))
- Usare una chiave Genie che la tua CLI non conosce: aggiorna prima la CLI. ([Risorse del bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))
- Citare un prezzo o una data di uso gratuito a memoria. Rileggi la pagina di Genie. ([Genie](https://docs.databricks.com/aws/en/genie/))

## Quiz (5 domande, risposte in fondo)

1. Quale nome ha sostituito "Genie Spaces"?
2. Quale funzione devono usare le query su una metric view per le misure?
3. Quante tabelle, viste o metric view può contenere un agent e qual è la dimensione consigliata?
4. Quali due comandi generano file del bundle da una dashboard esistente e da un Genie agent esistente?
5. Fino a quando è gratuito l'uso di Genie One e Genie Agents per gli utenti, e chi è escluso?

**Risposte.** 1) Genie Agents. 2) `MEASURE`. 3) Fino a 50; consigliate cinque o meno. 4) `databricks bundle generate dashboard` e `databricks bundle generate genie-space`. 5) Fino al 31 gennaio 2027; i service principal sono esclusi.

## Fonti ufficiali
- [Genie](https://docs.databricks.com/aws/en/genie/), [Genie Agents](https://docs.databricks.com/aws/en/genie-agents/), [AI/BI](https://docs.databricks.com/aws/en/ai-bi/)
- [Metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [Dashboard](https://docs.databricks.com/aws/en/dashboards/)
- [Risorse del bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
