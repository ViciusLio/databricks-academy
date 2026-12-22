# Ripasso di teoria: CI/CD con GitHub Actions

I Declarative Automation Bundles (DABs, prima Databricks Asset Bundles) sono, nelle parole della documentazione, l'approccio consigliato per il CI/CD su Databricks. Questa pagina riguarda come lanciarli da GitHub Actions.
Ogni affermazione rimanda alla pagina ufficiale da cui viene. Verificato il 2026-12-22. Bozza: non ancora rivista da una seconda persona. La pagina GitHub Actions della documentazione Databricks è etichettata **Public Preview**.

## Concetti chiave

- **Il flusso.** Codice versionato in Git, sviluppo e test, build, deploy con i bundle tramite uno strumento come GitHub Actions, test, esecuzione con `databricks bundle run`, monitoraggio. [CI/CD su Databricks](https://docs.databricks.com/aws/en/dev-tools/ci-cd)
- **Principi di base.** Versiona tutto, automatizza i test (unit test, `bundle validate`), definisci l'infrastruttura come codice, parametrizza invece di scrivere valori fissi, isola gli ambienti con workspace separati. [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **Il workflow semplice con i bundle.** Compila e testa su una pull request o su un commit su main, lancia `databricks bundle validate`, poi `databricks bundle deploy`. Databricks consiglia una strategia di branching trunk-based e artefatti versionati, per esempio con gli hash dei commit Git. [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **L'action.** `databricks/setup-cli` è una composite action che installa la CLI; i file dei workflow vanno in `.github/workflows`. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Versioni.** `@main` è l'ultima CLI, `@<tag di release>` (per esempio `@v1.32.0`) o `with: version:` ne fissa una. [README di setup-cli](https://github.com/databricks/setup-cli)
- **Comandi in CI.**
  - `bundle validate` controlla che la configurazione sia sintatticamente corretta e avvisa sulle proprietà che non sono nello schema. L'output d'esempio include host e utente del workspace, quindi assumiamo che al job serva un'identità (nostra lettura dell'esempio, non un requisito dichiarato). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
  - `bundle plan` mostra le azioni che un deploy eseguirebbe e non cambia nulla. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
  - `bundle deploy -t <target>` fa il deploy; senza `-t` si usa il target di default. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Quale target?** Gli esempi della documentazione mostrano anche la variabile d'ambiente `DATABRICKS_BUNDLE_TARGET`, che la CLI usa quando non passi `-t`. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Service principal.** Un service principal è un'identità per strumenti automatici. Ha permessi propri, si può disattivare o eliminare senza toccare gli utenti e continua a funzionare quando una persona lascia l'azienda. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
- **Opzioni di autenticazione.** Databricks consiglia OAuth M2M rispetto ai personal access token per il CI/CD, e consiglia la workload identity federation perché elimina i secret Databricks. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals), [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **Secret OAuth M2M.** Fino a cinque secret OAuth per service principal, quelli inutilizzati vengono eliminati dopo 90 giorni. La durata massima (365 giorni) e una durata di default di 14 giorni seguono regole con date, e fino al 15 marzo 2027 il massimo per gli account esistenti è più lungo: leggi la pagina. [OAuth M2M](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m)
- **Federazione OIDC, la policy.** Issuer `https://token.actions.githubusercontent.com`; audience: Databricks consiglia il tuo account ID; entity type: Databricks consiglia Environment; subject: confrontato in modo esatto con il `sub` del token. Si crea a livello account con `databricks account service-principal-federation-policy create`. [GitHub OIDC per Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
- **Federazione OIDC, il workflow.** `permissions: id-token: write`, più `DATABRICKS_AUTH_TYPE: github-oidc`, `DATABRICKS_HOST` e `DATABRICKS_CLIENT_ID` (l'application ID del service principal). [GitHub OIDC per Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
- **Il formato del subject è cambiato.** I repository creati, rinominati o trasferiti dal 15 luglio 2026 in poi includono gli ID numerici di organizzazione e repository, per esempio `repo:octo-org@123456/octo-repo@456789:environment:prod`. I repository precedenti usano `repo:<org>/<repo>:environment:prod`, a meno che non aderiscano al nuovo formato. Il formato immutabile non è disponibile su GitHub Enterprise Server. [Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github), [Riferimento OIDC di GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **Pull request e subject.** Il `sub` contiene `pull_request` solo quando il job non referenzia un environment. [Riferimento OIDC di GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **Environment di GitHub.** Un job che referenzia un environment deve superare le sue protection rule prima di partire o leggere i suoi secret. Le regole includono required reviewers (fino a 6, ne basta un'approvazione), prevent self-review e regole sui branch di deploy. Secret e variabili di un environment sono disponibili solo ai job che lo usano. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Test delle pipeline (Beta).** `databricks pipelines test` può bloccare una pull request in base agli unit test della pipeline; richiede CLI v1.27.0 o superiore e la Beta abilitata dal tuo account team. Non usato in questo modulo. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)

## Buone pratiche

- **Un workflow per ogni mestiere.** Pull request: test, `validate`, `plan`. Push su main: deploy. (Design nostro; la documentazione mostra la stessa divisione.) [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Prima la federazione, poi il secret.** Usa OIDC se puoi; altrimenti OAuth M2M con il secret nei GitHub encrypted secrets, mai nel corpo del file. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
- **Nomina l'environment in ogni job che parla con Databricks.** Il subject diventa `...:environment:<nome>`, un valore stabile per target, e si applicano le protection rule. [Riferimento OIDC di GitHub](https://docs.github.com/en/actions/reference/security/oidc), [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Un service principal per target**, così il robot dev non può toccare prod. (Nostro consiglio.) [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
- **Fissa la CLI** con un tag di release o `version:` e aggiornala di proposito. (L'esempio JAR della documentazione fissa un tag con il commento "Pin to a specific version".) [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github), [README di setup-cli](https://github.com/databricks/setup-cli)
- **Prima il controllo più economico:** unit test, poi `validate`, poi `plan`, poi deploy su dev e smoke run. [CI/CD workflows](https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows)
- **Host e identità fuori dallo YAML.** Host come variabile di environment, client id come secret di environment, come nell'esempio della documentazione. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **Richiedi un reviewer su `prod`** e limita i branch che possono deployarvi. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Deploy in serie** con un gruppo `concurrency`; gli esempi della documentazione ne usano uno. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)
- **In locale tieni `--profile <your-profile>`**; in CI l'identità viene dalle variabili `DATABRICKS_*`, non da un file di profili. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Trappole comuni

- **Subject sbagliato.** Databricks confronta il subject in modo esatto. Un repo creato o rinominato dopo il 15 luglio 2026 vuole la forma con gli ID; i vecchi post mostrano la forma con solo i nomi. Se hai dubbi, leggi il vero `sub` del token. [Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github), [GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **Giorno di confine.** Databricks scrive "on or after July 15, 2026", GitHub scrive "after July 15, 2026" per i repository nuovi. NON VERIFICATO quale sia esatto per un repo creato proprio quel giorno: controlla il suo token. [Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github), [GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **Job di PR senza environment.** Il suo `sub` nomina `pull_request`, quindi una policy scritta per `environment:dev` non corrisponde. [Riferimento OIDC di GitHub](https://docs.github.com/en/actions/reference/security/oidc)
- **Manca `id-token: write`.** Il job non può chiedere il token OIDC. [GitHub OIDC per Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
- **Un refuso nel nome crea un environment nuovo e vuoto**, senza protection rule; può crearlo chiunque modifichi i workflow, solo gli admin lo configurano. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Limiti del piano.** Protection rule e secret degli environment nei repository privati richiedono un piano GitHub a pagamento; controlla la pagina per il tuo. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- **Deriva di `@main`.** Lo stesso workflow può usare un'altra CLI la settimana dopo. [README di setup-cli](https://github.com/databricks/setup-cli)
- **Niente tastiera in CI.** `--auto-approve` salta le approvazioni interattive; `--force` scavalca validazioni come il controllo del branch Git; `--force-lock` serve solo per un lock rimasto dopo un crash. Usali consapevolmente, dopo aver letto il plan. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Rinominare il bundle o cambiare target** in CI crea un nuovo deployment, non un aggiornamento (`root_path` è l'identità). [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Free Edition.** La documentazione dice che non ha accesso all'account console né alle API a livello account, e non cita CLI, bundle o service principal. La federation policy è un comando a livello account, quindi ci aspettiamo che lì non si possa creare (NON VERIFICATO, non testato). [Limiti di Free Edition](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- **Etichetta Preview.** La pagina GitHub Actions è Public Preview. [GitHub Actions](https://docs.databricks.com/aws/en/dev-tools/ci-cd/github)

## Quiz (5 domande, risposte in fondo)

1. Nomina le tre variabili d'ambiente che la documentazione Databricks imposta per il login GitHub OIDC.
2. Un job referenzia `environment: prod`. Che aspetto ha il `sub` del token per un repository creato prima del 15 luglio 2026?
3. Perché un job di pull request senza `environment:` rompe una policy scritta per `environment:dev`?
4. Nomina due motivi per usare un service principal invece del tuo utente in CI.
5. Cosa fa `databricks bundle plan` e cosa cambia?

**Risposte.**
1. `DATABRICKS_AUTH_TYPE` (`github-oidc`), `DATABRICKS_HOST` e `DATABRICKS_CLIENT_ID`. [GitHub OIDC per Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
2. `repo:<org>/<repo>:environment:prod`. [GitHub OIDC per Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
3. Senza environment il `sub` contiene `pull_request`, non `environment:dev`, e il confronto è esatto. [Riferimento OIDC di GitHub](https://docs.github.com/en/actions/reference/security/oidc)
4. Due a scelta tra: permessi propri indipendenti dagli utenti, si può disattivare o eliminare senza toccare gli utenti, continua a funzionare quando una persona se ne va, gli utenti tengono i propri token lontani dalla piattaforma di CI. [Service principals for CI/CD](https://docs.databricks.com/aws/en/dev-tools/auth/service-principals)
5. Costruisce il bundle e mostra le azioni che un deploy eseguirebbe; non cambia nulla. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## Fonti ufficiali

- https://docs.databricks.com/aws/en/dev-tools/ci-cd
- https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows
- https://docs.databricks.com/aws/en/dev-tools/ci-cd/github
- https://docs.databricks.com/aws/en/dev-tools/auth/provider-github
- https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m
- https://docs.databricks.com/aws/en/dev-tools/auth/service-principals
- https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands
- https://github.com/databricks/setup-cli
- https://docs.github.com/en/actions/reference/security/oidc
- https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
