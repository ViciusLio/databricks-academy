# Riepilogo teorico: la Grande Opera (capstone)

Il capstone non insegna funzionalità nuove. Ti chiede di combinare quello che hanno insegnato i moduli da 00 a 15 in UN solo bundle, e di dimostrare che sai spiegarlo.
Ogni affermazione qui sotto rimanda alla pagina ufficiale da cui viene. Controllato il 2026-12-22. Bozza: non ancora rivista da una seconda persona.
Niente di quanto c'è nel lab è stato eseguito su un workspace dall'autore.

## Riepilogo dell'architettura

<div class="flow" markdown="1">
<span class="step">file in un volume</span><span class="arrow">→</span><span class="step">pipeline: bronze, silver, gold</span><span class="arrow">→</span><span class="step gold">job</span><span class="arrow">→</span><span class="step">metric view, dashboard, Genie</span>
</div>

| Strato del prodotto | Cosa definisce il bundle | Modulo da rivedere |
|---|---|---|
| Storage e governance | risorse `schemas` e `volumes`, privilegi | 02, 10 |
| Ingestion | i file atterrano in un volume; la pipeline li legge (pattern Auto Loader e `read_files`) | 04 |
| Trasformazione | una pipeline con bronze, silver (expectations, AUTO CDC) e gold (materialized view) | 05, 06, 08 |
| Orchestrazione | un job con task dipendenti, parametri, una schedule in pausa | 07 |
| Servizio | una metric view; dashboard e risorse Genie generate dalla UI | 14 |
| Deployment | `databricks.yml` con target `dev` e `prod`, variabili, modalità | 09, 10 |
| Consegna | template di workflow CI (validate sulle pull request, deploy da main) | 11 |
| Operatività | query di audit, run falliti e costi; policy, budget, `run_as` | 12, 13 |
| Conoscenza | un README del prodotto e un collega che sa farlo girare | 15 |

- Un bundle è "una definizione end to end di un progetto" che la CLI deploya. [Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/)
- Il pattern medallion (bronze grezzo, silver validato, gold arricchito) è una pratica consigliata, non un obbligo. [Medallion](https://docs.databricks.com/aws/en/lakehouse/medallion)
- La pagina delle risorse elenca job, pipeline, schema, volume, dashboard, `genie_spaces` e `genie_agents` tra i tipi di risorsa, e mostra `dashboards:` e `alerts:` come chiavi YAML. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- Un job può aggiornare una pipeline con un `pipeline_task` che punta all'id della pipeline (il pattern del lab, preso dal modulo 06). [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- Una dashboard o un Genie Agent creati nella UI diventano file del bundle con `databricks bundle generate dashboard` e `databricks bundle generate genie-space`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Riepilogo delle buone pratiche

- Passa sempre il target (`-t dev`); esegui `validate` e poi `plan` prima di `deploy`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- Tieni un solo insieme di risorse e sposta le differenze nelle `variables` dei target; `--var` batte variabili d'ambiente, file di override, variabili del target e default. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- Il development mode aggiunge un prefisso ai nomi, mette in pausa schedule e trigger e imposta le pipeline in development; il production mode controlla il branch Git, vuole pipeline con `development: false` e consiglia un service principal come `run_as`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- Metti le regole di qualità nella pipeline come expectations (warn, drop o fail) e conserva le righe scartate dove puoi leggerle (pattern quarantena del modulo 06). [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- Definisci una misura una volta in una metric view e interrogala con `MEASURE()`; `SELECT *` non è supportato sulle metric view. [Query a metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query)
- CI/CD: versiona tutto, testa, valida, deploya; la documentazione consiglia la workload identity federation al posto di segreti salvati. [CI/CD flows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- Tieni d'occhio il prodotto con le system table: eventi di audit, usage di billing ed esecuzioni dei job. Le correzioni di billing arrivano come righe in più, quindi aggrega con `SUM`. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs), [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing), [Jobs](https://docs.databricks.com/aws/en/admin/system-tables/jobs)
- Nessun host, token o profilo dentro lo YAML in un repo pubblico: passa `--profile <your-profile>`. (Regola dell'Academy, vedi `docs/VERIFICATION.md`.)

## Errori comuni

- **Cambiare nome o target = nuovo deployment**, perché `root_path` è l'identità del bundle. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Una schedule in pausa in dev non è un bug**: il development mode mette in pausa schedule e trigger. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- **`destroy` e i dati.** La documentazione dice che destroy elimina in modo permanente job, pipeline e artifact deployati; non dice cosa succede alle tabelle, quindi pulisci gli schema da solo. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **I file di workflow in `lab/ci/` non fanno nulla** finché non li copi nella cartella dei workflow del tuo repository. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Le system table non sono per tutti**: l'accesso va concesso (modulo 12). [System tables](https://docs.databricks.com/aws/en/admin/system-tables/)
- **Free Edition.** La pagina descrive un ambiente solo serverless e con quote, e nomina dashboard, Genie e Lakeflow, ma non la CLI né i bundle. Se tutto il lab giri lì è UNVERIFIED: provalo. [Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition)
- **Elenchi di corsi, costi e contenuti degli esami cambiano**: questo modulo rimanda alle pagine ufficiali e non copia numeri. [Certification](https://www.databricks.com/learn/certification)

## Matrice delle competenze (autovalutazione)

Spunta quello che sai fare SENZA guardare. Ogni riga è un outcome del `module.yml` di quel modulo. Ogni riga non spuntata ti dice quale modulo riaprire.

| Modulo | Outcome (da module.yml) | Lo so fare? |
|---|---|---|
| 00-welcome | Registrarti a Free Edition e citarne i limiti documentati | [ ] |
| 00-welcome | Installare la Databricks CLI e controllarne la versione | [ ] |
| 00-welcome | Fare login con OAuth e un profilo con nome | [ ] |
| 00-welcome | Fare validate, deploy, run e destroy di un hello job da un bundle | [ ] |
| 01-platform | Spiegare con parole tue control plane e compute plane | [ ] |
| 01-platform | Scegliere tra serverless, compute classic e SQL warehouse, e nominare i limiti principali del serverless | [ ] |
| 01-platform | Descrivere dove vivono notebook, system data e tabelle di Unity Catalog | [ ] |
| 01-platform | Esplorare un dataset di esempio con SQL | [ ] |
| 01-platform | Eseguire un notebook di esplorazione come job serverless definito in un bundle | [ ] |
| 02-unity-catalog | Spiegare il modello metastore, catalog, schema, tabella e volume | [ ] |
| 02-unity-catalog | Dare accessi con il minimo privilegio con GRANT e leggere l'ownership | [ ] |
| 02-unity-catalog | Definire schema, volume e grant come risorse di un bundle | [ ] |
| 02-unity-catalog | Proteggere una colonna con una mask e trovarne il lineage | [ ] |
| 03-delta | Creare una tabella Delta managed con liquid clustering | [ ] |
| 03-delta | Fare upsert con MERGE e far evolvere lo schema | [ ] |
| 03-delta | Tornare indietro nel tempo e fare RESTORE di una tabella | [ ] |
| 03-delta | Mantenere una tabella con OPTIMIZE, VACUUM e predictive optimization | [ ] |
| 04-ingestion | Scegliere tra Auto Loader, COPY INTO, streaming table, Lakeflow Connect e federation | [ ] |
| 04-ingestion | Caricare file da un volume in una tabella bronze con Auto Loader | [ ] |
| 04-ingestion | Scegliere una modalità di schema evolution e spiegare cosa fa ciascuna | [ ] |
| 04-ingestion | Trovare e leggere in _rescued_data i dati che non entrano nello schema | [ ] |
| 05-pipelines | Costruire una pipeline con streaming table e materialized view | [ ] |
| 05-pipelines | Proteggere la qualità dei dati con expectations warn, drop e fail | [ ] |
| 05-pipelines | Applicare un change feed con AUTO CDC (SCD type 1) | [ ] |
| 05-pipelines | Fare il deploy di una pipeline come risorsa di un bundle su dev e prod | [ ] |
| 06-medallion | Progettare i livelli bronze, silver e gold e dire chi legge ciascuno | [ ] |
| 06-medallion | Applicare un change feed con AUTO CDC come SCD Type 1 e Type 2 | [ ] |
| 06-medallion | Mettere in quarantena le righe sbagliate con le expectation invece di perderle | [ ] |
| 06-medallion | Modellare una piccola gold a stella con le materialized view | [ ] |
| 06-medallion | Riconoscere gli anti-pattern più comuni del medallion | [ ] |
| 07-orchestration | Costruire un job multi-task con dipendenze, if/else e for each | [ ] |
| 07-orchestration | Scegliere tra retry e repair per una run fallita | [ ] |
| 07-orchestration | Passare parametri e configurare schedule e notifiche di fallimento | [ ] |
| 07-orchestration | Definire l'intero job come risorsa di un bundle per dev e prod | [ ] |
| 08-transformations | Organizzare il codice di trasformazione come un piccolo pacchetto Python testato | [ ] |
| 08-transformations | Scrivere ed eseguire unit test con pytest, in locale o con Databricks Connect | [ ] |
| 08-transformations | Aggiungere un task di controllo di integrazione e deployare il pacchetto come wheel con un bundle | [ ] |
| 08-transformations | Spiegare quando dbt su Databricks è adatto e come si deploya un dbt task | [ ] |
| 08-transformations | Diagnosticare una query lenta con la Spark UI prima di cambiare configurazione | [ ] |
| 09-dabs-101 | Leggere un databricks.yml e nominarne le parti principali (bundle, include, variables, resources, targets) | [ ] |
| 09-dabs-101 | Deployare, eseguire e distruggere un job su un target dev e uno prod con la Databricks CLI | [ ] |
| 09-dabs-101 | Spiegare cosa cambiano il development e il production mode | [ ] |
| 09-dabs-101 | Parametrizzare un bundle con le variabili e spiegare quale valore vince | [ ] |
| 10-dabs-advanced | Dichiarare uno schema, un volume e un job in file inclusi separati e collegarli con i riferimenti tra risorse | [ ] |
| 10-dabs-advanced | Usare variabili complex, lookup, substitutions, presets e override per target, e dire quale valore vince | [ ] |
| 10-dabs-advanced | Adottare un job esistente con bundle generate e bundle deployment bind | [ ] |
| 10-dabs-advanced | Spiegare template personalizzati, bundle in Python e direct deployment engine, con i requisiti documentati | [ ] |
| 11-cicd | Costruire un workflow GitHub Actions che testa, valida e pianifica un bundle a ogni pull request | [ ] |
| 11-cicd | Deployare un bundle su dev e prod da main, con la versione della CLI fissata | [ ] |
| 11-cicd | Configurare un service principal con federazione OIDC e scrivere il subject giusto per il tuo repository | [ ] |
| 11-cicd | Usare gli environment di GitHub per tenere separati secret e approvazioni per ogni target | [ ] |
| 12-audit-observability | Interrogare le system tables per eventi di audit, consumi di billing, lineage ed esecuzioni dei job | [ ] |
| 12-audit-observability | Spiegare come si abilita uno system schema, chi può leggerlo e cosa non copre | [ ] |
| 12-audit-observability | Aggiungere expectations warn, drop e fail a una pipeline e leggerne le metriche dall'event log | [ ] |
| 12-audit-observability | Nominare le funzioni correnti di data quality monitoring (anomaly detection, data profiling) | [ ] |
| 12-audit-observability | Configurare le notifiche di un job e sapere quando conviene un alert SQL | [ ] |
| 13-security-cost | Spiegare cosa controlla una compute policy e definirne una come risorsa di bundle | [ ] |
| 13-security-cost | Scegliere tra serverless e classic per un job, con i criteri della documentazione | [ ] |
| 13-security-cost | Rispondere a 'quanto è costato e chi lo ha lanciato' con system.billing.usage, gestendo le righe di correzione | [ ] |
| 13-security-cost | Salvare un secret in uno secret scope e spiegare perché la redaction non è un confine di sicurezza | [ ] |
| 13-security-cost | Impostare run_as e permissions in un bundle per il minimo privilegio | [ ] |
| 14-genie-aibi | Nominare la famiglia Genie di oggi (Genie One, Genie Agents, Genie Code) e cosa è cambiato rispetto ai Genie spaces | [ ] |
| 14-genie-aibi | Preparare le tabelle gold per Genie con commenti a tabelle e colonne, nomi chiari e una metric view | [ ] |
| 14-genie-aibi | Definire una misura una sola volta in una metric view e interrogarla con MEASURE() | [ ] |
| 14-genie-aibi | Dire quali tra dashboard, Genie spaces e Genie agents un bundle può deployare e generarne i file da risorse esistenti | [ ] |
| 14-genie-aibi | Citare i limiti documentati e la data di fine dell'uso gratuito senza indovinare | [ ] |
| 15-sharing | Spiegare cosa sono share, recipient e provider, e la differenza tra sharing Databricks-to-Databricks e aperto | [ ] |
| 15-sharing | Creare uno share, aggiungere una tabella, creare un recipient e dare SELECT, in SQL | [ ] |
| 15-sharing | Documentare un data product con commenti, tag e stato certified, come descrivono i docs | [ ] |
| 15-sharing | Dire cosa un bundle può e non può deployare per lo sharing, e indirizzare i non ingegneri a Genie e dashboard | [ ] |
| 15-sharing | Pubblicare un template di bundle custom da cui gli altri team partono con bundle init | [ ] |

## E adesso? (indicazioni ufficiali)

- Pagina ufficiale "Databricks Training and Certification": training gratuiti on demand e percorsi per ruolo, incluso un percorso Data Engineer. Elenchi e durate dei corsi cambiano, leggi la pagina. [Training](https://www.databricks.com/learn/training/home)
- Pagina delle certificazioni: nomina gli esami "Databricks Certified Data Engineer Associate" e "Databricks Certified Data Engineer Professional", e dice che i badge sono valutazioni gratuite e senza supervisione. Non insegniamo per un esame e non copiamo costi né contenuti: leggi la pagina. [Certification](https://www.databricks.com/learn/certification)
- La pagina getting-started della documentazione rimanda al training gratuito e a tutorial come costruire una pipeline ETL con le Lakeflow pipelines. [Get started](https://docs.databricks.com/aws/en/getting-started/)
- Le release notes di bundle e CLI mostrano cosa è cambiato da quando è stato scritto questo corso. [Bundle release notes](https://docs.databricks.com/aws/en/release-notes/dev-tools/bundles)

## Quiz finale (10 domande)

1. Qual è l'unico file di ingresso di un bundle?
2. Quale deployment mode mette in pausa schedule e trigger?
3. Un flag `--var` e un valore in `variables` del target sono in disaccordo. Chi vince?
4. Nomina le tre azioni delle expectations.
5. Cosa elimina `bundle destroy` secondo la documentazione, e cosa NON dice?
6. Perché una metric view si interroga con `MEASURE()`?
7. Perché i template CI stanno in `lab/ci/` e non in `.github/workflows/`?
8. Hai creato una dashboard nella UI. Come la porti nel bundle?
9. Perché usare `SUM(usage_quantity)` su `system.billing.usage`?
10. La documentazione conferma che la Databricks CLI e i bundle funzionano su Free Edition?

**Risposte.**
1. `databricks.yml`, uno per bundle, nella radice del progetto. [Settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
2. `development`. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
3. Il flag `--var`. [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
4. Warn, drop e fail (in SQL: `ON VIOLATION DROP ROW` o `FAIL UPDATE`; warn è il default). [Expectations](https://docs.databricks.com/aws/en/ldp/expectations)
5. Job, pipeline e artifact. Non dice cosa succede alle tabelle. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
6. La documentazione lo richiede per le misure e non supporta `SELECT *` su una metric view. [Query a metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query)
7. La documentazione mette i file di workflow in `.github/workflows`, e noi li teniamo come template pronti da copiare invece di attivarli nel repository dell'Academy. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
8. `databricks bundle generate dashboard --existing-id <dashboard-id> ...`. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
9. Le righe di correzione (retraction, restatement) hanno quantità negative o ricalcolate; una somma le compensa. [Billing](https://docs.databricks.com/aws/en/admin/system-tables/billing)
10. No. Le pagine di Free Edition non le nominano (UNVERIFIED), quindi prova prima di promettere. [Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition)
