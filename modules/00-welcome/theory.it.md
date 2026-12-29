# Ripasso teorico: Benvenuto e setup

Verificato sulla doc ufficiale il 2026-12-22. La doc cambia: riapri il link prima di fidarti di un dettaglio.

## Concetti chiave
- **Free Edition** è una versione di Databricks senza costi per studenti, docenti e hobbisti; ha sostituito Community Edition, chiusa nel 2025 ([doc](https://docs.databricks.com/aws/en/getting-started/free-edition)).
- Offre solo compute serverless e le configurazioni di compute personalizzate non sono supportate ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
- La **Databricks CLI** parla con il workspace dal terminale. I comandi di installazione per sistema sono nella [pagina install](https://docs.databricks.com/aws/en/dev-tools/cli/install).
- **OAuth U2M** fa il login dal browser; il comando è `databricks auth login --host <workspace-url>` ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
- Un **profilo** è un insieme con nome di impostazioni di connessione in `.databrickscfg`; senza nome di profilo gli strumenti usano `DEFAULT` ([profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
- Un **bundle** ha esattamente un `databricks.yml` alla radice e il ciclo di vita è validate, deploy, run, destroy ([settings](https://docs.databricks.com/aws/en/dev-tools/bundles/settings), [ciclo di vita](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks)).

## Setup, passo per passo
1. Registrati dalla pagina della doc di Free Edition. L'accesso è limitato a codice monouso via email, Google o Microsoft ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Installa la CLI: `winget install Databricks.DatabricksCLI` su Windows; `brew tap databricks/tap` e `brew install databricks` su macOS (da Homebrew 6.0.0 serve anche `brew trust databricks/tap`); lo script curl su Linux o WSL ([install](https://docs.databricks.com/aws/en/dev-tools/cli/install)).
3. Controlla con `databricks -v` ([install](https://docs.databricks.com/aws/en/dev-tools/cli/install)).
4. Fai il login: `databricks auth login --host <workspace-url> --profile <your-profile>` (`--profile` su `auth login` è descritto nella pagina [auth-commands](https://docs.databricks.com/aws/en/dev-tools/cli/reference/auth-commands)). Puoi accettare il nome di profilo proposto o scriverne uno tuo ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
5. Elenca i profili con `databricks auth profiles` ([profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
6. Crea un bundle con `databricks bundle init`. Template di default: `default-minimal`, `default-python`, `default-scala`, `default-sql`, `dbt-sql`, `mlops-stacks`, `pydabs` ([template](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)).
7. Esegui i quattro verbi: `validate`, `deploy`, `run`, `destroy` ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Best practice
- Preferisci OAuth. La doc chiama legacy i personal access token e consiglia OAuth per l'autenticazione degli utenti ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
- Scrivi sempre `--profile <your-profile>`. Senza profilo gli strumenti usano `DEFAULT` ([profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
- I segreti restano fuori dal repo. La doc dice che il file dei profili contiene solo configurazione non segreta e il token OAuth va di default nell'archivio sicuro del sistema, dalla CLI 1.0.0 ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
- Non scrivere una versione fissa della CLI negli appunti. La doc dice che i bundle richiedono v0.218.0 o superiore ([bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/)); le release sono frequenti e sulla linea 1.x ([release](https://github.com/databricks/cli/releases)).
- Nomi e catalog restano variabili del bundle, per target o con `--var` ([variabili](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)).
- Dati sintetici in Free Edition: la doc dice che Databricks si riserva il diritto di addestrare sui tuoi dati ([confronto signup](https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition)).

## Trappole comuni
- **Login scaduto.** I token OAuth scadono dopo un'ora ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)). Rifai il login.
- **Workspace sbagliato.** Senza `--profile` si usa `DEFAULT` ([profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
- **Quota.** Oltre la quota il compute viene spento per il resto del giorno, in casi estremi del mese; dati e impostazioni restano ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). La doc non dà un numero di quota.
- **Concorrenza dei job.** Max 5 task di job in parallelo per account e un solo SQL warehouse 2X-Small ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
- **Uso commerciale e inattività.** Free Edition è per uso non commerciale e gli account inattivi possono essere eliminati ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
- **Tutorial vecchi.** La funzione bundle ora si chiama Declarative Automation Bundles ([release note](https://docs.databricks.com/aws/en/release-notes/product/2026/march#databricks-asset-bundles-is-now-declarative-automation-bundles)); alcune pagine della doc mostrano ancora vecchi numeri di versione della CLI.
- **Destroy è permanente.** `bundle destroy` elimina in modo permanente job, pipeline e artifact deployati ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Cosa la doc non dice (UNVERIFIED, da provare)
- Se CLI e bundle funzionano su Free Edition: le pagine di Free Edition non li citano ([free edition](https://docs.databricks.com/aws/en/getting-started/free-edition), [limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). Unity Catalog non è nominato in quelle pagine; la pagina dei limiti dice solo un metastore per account.
- Le domande interattive e i file generati dai template di default non sono documentati nella pagina dei template ([template](https://docs.databricks.com/aws/en/dev-tools/bundles/templates)).
- Chi vince tra `--profile` e `DATABRICKS_CONFIG_PROFILE` non è scritto nelle pagine lette ([profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).

## Quiz (5 domande, risposte in fondo)
1. Che tipo di compute offre Free Edition?
2. Cita due cose che la doc dice su uso e dati in Free Edition.
3. Cosa usa la CLI se non passi un profilo?
4. Quale comando fa il login OAuth nel browser?
5. Cosa rimuove `databricks bundle destroy`?

**Risposte.**
1. Solo serverless ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)).
2. Solo uso non commerciale; Databricks si riserva il diritto di addestrare sui tuoi dati ([limiti](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations), [confronto](https://docs.databricks.com/aws/en/getting-started/free-trial-vs-free-edition)).
3. Il profilo `DEFAULT` ([profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)).
4. `databricks auth login --host <workspace-url>` ([authentication](https://docs.databricks.com/aws/en/dev-tools/cli/authentication)).
5. Job, pipeline e artifact deployati in precedenza, in modo permanente ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).

## Fonti ufficiali
- [Registrazione a Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition) e [limitazioni](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- [Installare la CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install), [autenticazione CLI](https://docs.databricks.com/aws/en/dev-tools/cli/authentication), [profili](https://docs.databricks.com/aws/en/dev-tools/auth/config-profiles)
- [Bundle](https://docs.databricks.com/aws/en/dev-tools/bundles/), [template](https://docs.databricks.com/aws/en/dev-tools/bundles/templates), [ciclo di vita](https://docs.databricks.com/aws/en/dev-tools/bundles/work-tasks), [bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
