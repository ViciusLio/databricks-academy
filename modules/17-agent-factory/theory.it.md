# Riepilogo teorico: La Fabbrica Agentica su Databricks

Una **fabbrica agentica** è il modello in cui gli agenti fanno lavoro vero, ma tutto ciò che producono passa dal bundle, è scritto in Git e arriva su Databricks solo dopo il sì di una persona.
Qui compaiono due tipi di affermazioni, e ogni punto dice quale: **fatto documentato** (letto sulla pagina ufficiale linkata il 2026-12-28, con l'etichetta di rilascio che la pagina mostra) e **nostra pratica** (design dell'Academy: non una funzione di Databricks o GitHub).
Bozza: non ancora rivista da una seconda persona. **Le sezioni da 1 a 8 e il primo lab (`lab/`) non sono stati eseguiti su GitHub; le sezioni da 9 a 12 raccontano una prova reale di una fabbrica funzionante (`lab/factory/`) su un workspace Free Edition, come è stata costruita, la sua architettura, la memoria e la documentazione, e dicono cosa non ha dimostrato.** Le pagine sugli agenti cambiano in fretta: riapri il link prima di fidarti di un'etichetta.

## 1. Cosa documenta oggi Databricks per gli agenti

- **Agent Bricks** è "la piattaforma Databricks per sviluppare agenti", pensata per chi scrive codice: porti un agente fatto con qualsiasi framework e scegli qualsiasi modello. Nessuna etichetta sulla pagina. Fatto documentato. [What is Agent Bricks?](https://docs.databricks.com/aws/en/agents/concepts/)
- **Senza codice e legacy.** Genie Agents serve a creare agenti senza codice. Knowledge Assistant e Supervisor Agent hanno il riquadro "Legacy" e non sono più consigliati per nuovi agenti; la pagina legacy dice di non usarli per nuovi agenti. Fatto documentato. [Legacy agent offerings](https://docs.databricks.com/aws/en/agents/legacy/), [Knowledge Assistant](https://docs.databricks.com/aws/en/agents/agent-bricks/knowledge-assistant)
- **Agent Bricks CLI: Beta.** Genera il codice dell'agente da template LangGraph o OpenAI Agents SDK, lo esegue in locale (`agentbricks dev`), lo deploya (`agentbricks deploy`); `agent.toml` è "la fonte di verità dichiarativa" delle risorse che gestisce. Servono Python 3.11+ e uv, e un admin deve attivare la preview Agent Memory Sessions. Fatto documentato. [Agent Bricks CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli), [Quickstart (Beta)](https://docs.databricks.com/aws/en/agents/quickstart)
- **Agent Runtime.** Esegue l'agente su compute serverless ospitato da Databricks, come service principal dell'app. Nessuna etichetta. Fatto documentato. [Agent Runtime](https://docs.databricks.com/aws/en/agents/deploy/agent-runtime)
- **Databricks Apps.** La pagina delle Apps non presenta l'hosting di agenti; cita il deploy di app con GitHub Actions e bundle. Fatto documentato. [Databricks Apps](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/)
- **Evaluation (MLflow).** `mlflow.genai.evaluate(data=..., predict_fn=..., scorers=...)` valuta con giudici LLM e scorer in codice; gli scorer integrati nominati nel tutorial includono RetrievalGroundedness, RelevanceToQuery, Safety e Guidelines. La pagina "Run evaluations in CI" avvolge la chiamata in `mlflow.start_run()`, collega la pull request alla sua run e confronta con main, con workload identity federation. **Nessuna pagina letta definisce una soglia di superamento o un exit code**: il nostro gate è nostra pratica. Fatto documentato + nostra pratica. [Evaluate an agent](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-app), [Run evaluations in CI](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-in-ci), [Scorers and judges](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/concepts/scorers)
- **Tracing e monitoraggio.** Le trace si possono salvare come tabelle Delta di Unity Catalog. Il monitoraggio in produzione con gli scorer è **Beta** (al massimo 20 scorer per esperimento; ogni controllo usa compute di uno SQL warehouse). Fatto documentato. [Tracing](https://docs.databricks.com/aws/en/mlflow3/genai/tracing/overview), [Production monitoring](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/production-monitoring)
- **Unity Gateway** (la pagina che prima era "AI Gateway"): governance di servizi modello e MCP. I guardrail (service policy; esiti ALLOW, DENY, ASK; fail closed) sono **Beta**; i rate limit (modelli: QPM e TPM; MCP: solo QPM; al massimo 20 per servizio) non mostrano etichetta; la unified trace table è **Beta**. Fatto documentato. [Unity Gateway](https://docs.databricks.com/aws/en/ai-gateway/), [Guardrails](https://docs.databricks.com/aws/en/data-governance/unity-catalog/service-policies/), [Rate limits](https://docs.databricks.com/aws/en/ai-gateway/rate-limits), [Unified trace table](https://docs.databricks.com/aws/en/ai-gateway/unified-trace-table)
- **Model Serving per gli agenti** non è stato letto per questo modulo. Non insegnarlo da qui: controlla la documentazione.

## 2. Strumenti per gli agenti

- **MCP.** Tre tipi: forniti da Databricks, esterni, custom. Gli MCP forniti da Databricks e quelli registrati usano i permessi di Unity Catalog. Fatto documentato. [MCPs](https://docs.databricks.com/aws/en/generative-ai/mcp/)
- **Etichette.** Genie One MCP: generally available. `system.ai.dbsql`, `.sandbox`, `.web_search`: Beta. Gli endpoint del workspace per Genie Agent, AI Search, DBSQL (legacy) e funzioni Unity Catalog: **Public Preview**, e aggirano Unity Gateway, quindi lì niente grant, policy, guardrail o tracing a livello MCP. Fatto documentato. [Databricks-provided MCPs](https://docs.databricks.com/aws/en/agents/mcp-tools/built-in-mcp-services)
- **Genie come strumento (modulo 14).** Il Genie Agent MCP server è Public Preview, sola lettura, richiede la preview Managed MCP Servers attivata da un admin, e l'accesso dipende dai permessi sul Genie Agent e sui suoi dati. Fatto documentato. [Genie Agent MCP](https://docs.databricks.com/aws/en/agents/mcp-tools/genie-agent)
- **Funzioni Unity Catalog come strumenti.** Public Preview; espone funzioni Python e SQL registrate con accesso governato dai permessi di Unity Catalog. La pagina non elenca privilegi (la pagina legacy del Supervisor Agent elenca EXECUTE per i subagent di tipo funzione UC). Fatto documentato. [UC functions MCP](https://docs.databricks.com/aws/en/agents/mcp-tools/uc-functions)
- **MCP server custom** ospitati su Databricks Apps; i chiamanti hanno bisogno di CAN USE sull'app e di un token OAuth, niente personal access token. Fatto documentato. [Custom MCP](https://docs.databricks.com/aws/en/agents/mcp-tools/custom-mcp)
- **Regola per gli strumenti (nostra pratica):** ogni strumento è una porta; aggiungili uno alla volta, prima in sola lettura, e metti l'elenco degli strumenti nella pull request. La pagina Govern an MCP mostra che gli strumenti non selezionati non compaiono in `tools/list`. [Govern an MCP](https://docs.databricks.com/aws/en/ai-gateway/govern-mcp-service)

## 3. Identità e permessi

- **Identità dell'app.** Ogni app Databricks riceve automaticamente un service principal dedicato. La documentazione consiglia il minimo privilegio e un service principal dedicato per app. Fatto documentato. [Authentication for agents](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication), [Apps authorization](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/auth)
- **A nome dell'utente ("user authorization").** **Public Preview**, abilitata da un admin del workspace, basata su scope. Se manca il token inoltrato, la chiamata può ripiegare sul service principal senza errore. Togli gli strumenti diagnostici come `whoami` prima della produzione. Fatto documentato. [Authentication for agents](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication)
- **I default differiscono tra le pagine.** La pagina della CLI dice che uno strumento gira di default con i permessi dell'utente che chiama (`--auth app` per il service principal dell'app); la pagina Agent Server dice che gli strumenti girano di default come service principal dell'app. Non lo risolviamo: prova su dev. Fatto documentato (la discrepanza la segnaliamo noi). [CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli), [Agent Server](https://docs.databricks.com/aws/en/agents/deploy/agent-server)
- **Grant, tag, budget** sono i moduli 02 e 13: il service principal dell'agente riceve solo i grant sulle tabelle e funzioni dell'agente. Nostra pratica.

## 4. Cosa può essere una risorsa del bundle

La pagina delle risorse del bundle (letta il 2026-12-28) elenca, tra le altre: `app`, `experiment`, `job`, `pipeline`, `schema`, `volume`, `registered_model`, `model_serving_endpoint`, `genie_spaces`, `genie_agents`, `mcp_service`, `model_service`, `model_provider_service`, `vector_search_endpoint`, `vector_search_index`, `secret_scope`, `sql_warehouse`. **Non** elenca Agent Bricks né un tipo "agents". Diverse (genie agents e spaces, MCP, model service) dicono di funzionare solo con il direct deployment engine. Circa il 40 per cento della pagina non è stato letto (le chiavi di `registered_model` e vector search sono UNVERIFIED qui). Fatto documentato. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

- `app`: `source_code_path` (oppure `git_source`), `config`, `resources` con permessi per risorsa; `user_api_scopes` e `budget_policy_id` sono Public Preview, `space` è Beta. Il deploy del bundle "doesn't automatically deploy the app to compute": avvialo (`bundle run`) o usa `apps deploy`. [Apps with bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/apps-tutorial)
- `experiment`: il nome deve essere un percorso assoluto del workspace, non sotto /Repos. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)
- `model_serving_endpoint`: `ai_gateway` è supportato solo per endpoint con modelli esterni e provisioned throughput; `run_as` non è supportato. [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [run_as](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as)
- `bundle generate` ha `app`, `dashboard`, `genie-space`, `job`, `pipeline`: niente per gli agenti. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
- **Il buco.** `agentbricks deploy` non è una risorsa del bundle e la sua pagina non nomina integrazioni con bundle, Git o CI. Opzione A: ospitare l'agente come risorsa `apps`. Opzione B: eseguire il deploy dell'Agent Bricks CLI dentro il job di deploy protetto, che è **nostro design e UNVERIFIED** (il riferimento dei flag della CLI sta su GitHub e non è stato letto). Mai inventare chiavi del bundle per gli agenti.
- **Target dev e prod.** In production mode devono essere specificati `run_as` e permissions (salvo il percorso con service principal), gli override del cluster non sono ammessi e il branch Git deve corrispondere a `git.branch` del target se impostato; la development mode aggiunge prefissi ai nomi e mette in pausa le schedulazioni. Fatto documentato. [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)

## 5. La fabbrica (design dell'Academy)

1. **L'agente costruttore** (qualsiasi agente di codice) lavora su un branch `agent/<tema>`, cambia codice, test e dati di valutazione, e apre una pull request. Non ha credenziali di deploy, diritto di merge né ruolo di approvatore. Nostra pratica.
2. **Controlli sulla pull request** (`lab/ci/pr-validate.yml`): test, un gate di valutazione offline, un controllo sui percorsi modificati e sulle righe aggiunte (`--diff`). Il workflow della PR non ha un'identità Databricks, di proposito: una pull request può modificare il workflow, e CODEOWNERS blocca l'unione, non l'esecuzione. `bundle validate` e `bundle plan` girano dopo l'unione, nel job prod protetto (modulo 11). Nostra pratica; i comandi validate e plan sono fatti documentati ([Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).
3. **Branch protection** su `main`: richiedi una pull request, "Require review from Code Owners", status check obbligatori, nessun bypass. Fatto documentato. [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
4. **CODEOWNERS** mette un owner umano su `.github/`, sul file CODEOWNERS stesso, sul file di policy e sui grant. La documentazione: il file deve stare sul base branch, gli owner devono avere accesso in scrittura, basta l'approvazione di uno qualsiasi degli owner, definisci un owner anche per il file CODEOWNERS. Fatto documentato. [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
5. **Ambiente protetto** `agent-prod`: revisori obbligatori (fino a 6, ne basta uno), "Prevent self-review", branch di deploy limitati a `main`, bypass degli amministratori spento (il default lo consente). Un job che usa l'ambiente non può leggerne i secret finché un revisore non approva, e aspetta al massimo 30 giorni. Fatto documentato. [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments), [Reviewing deployments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)
6. **Credenziali solo lì.** Il service principal prod e la sua federation policy (modulo 11) sono legati al subject dell'ambiente. L'agente costruttore non li riceve mai. Nostra pratica su fatti documentati. [GitHub OIDC for Databricks](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github)
7. **Promozione**: prima dev, poi prod, da `main`, rieseguendo il gate sul commit esatto che si deploya (`lab/ci/deploy-prod.yml`; moduli 09 e 10 per i target). Nostra pratica.
8. **Audit.** `system.access.audit` (Public Preview), `system.ai_gateway.usage` (con `run_by` e `run_as`), trace in Unity Catalog; GitHub conserva PR, review e approvazione del deployment. Fatto documentato. [Audit logs](https://docs.databricks.com/aws/en/admin/system-tables/audit-logs), [Usage tracking](https://docs.databricks.com/aws/en/ai-gateway/usage-tracking)
9. **Interruttore e rollback.** `bundle destroy` elimina "in modo permanente" job, pipeline e artefatti già deployati (fatto documentato; provalo su dev). Rollback = redeploy del commit Git precedente attraverso lo stesso job protetto (nostra pratica). Rate limit e rimozione dei grant fermano spesa e accessi. [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)

## 6. Tabella dei rischi

| Cosa può andare storto | Controllo | Tipo |
|---|---|---|
| Prompt injection tramite un dato o un ticket (testo che dice all'agente cosa fare) | Trattare i dati come dati nel codice dell'agente e nel file di policy; nessuno strumento di scrittura senza approvazione umana; i revisori leggono l'elenco degli strumenti nella PR. La documentazione cita l'approvazione solo su una pagina legacy ("helps protect against prompt-injection driven writes"); la pagina dei guardrail, Beta, elenca i jailbreak, non la prompt injection | nostra pratica |
| Permessi troppo larghi | Service principal dedicato per app, minimo privilegio; i grant stanno in file con owner CODEOWNERS; `policy_check.py` segnala le righe `permissions:` e `run_as:` | fatto documentato (minimo privilegio, [fonte](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication)) + nostra pratica |
| Costi fuori controllo | Rate limit su servizi modello e MCP; tag e budget (modulo 13); i controlli di monitoraggio che usano SQL warehouse si pagano | fatto documentato ([rate limit](https://docs.databricks.com/aws/en/ai-gateway/rate-limits)) |
| L'agente modifica i propri guardrail (workflow, CODEOWNERS, policy) | CODEOWNERS su quei percorsi più "Require review from Code Owners"; un owner per CODEOWNERS stesso | fatto documentato (meccanismo) + nostra pratica (quali percorsi) |
| L'agente deploya da solo o si approva da solo | Nessuna credenziale all'agente; ambiente con revisori obbligatori e "Prevent self-review"; niente auto-merge sulle PR degli agenti | fatto documentato (ambienti) + nostra pratica (niente auto-merge; la documentazione dice che l'auto-merge aspetta le review richieste) |
| Un fork o un trigger fa trapelare secret | `pull_request` (non `pull_request_target`) per codice non fidato; i secret non passano ai workflow dei fork; `GITHUB_TOKEN` di sola lettura come permesso di default | fatto documentato ([eventi](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)) |
| Un controllo verde che nessuno ha provato | Rompere l'agente di proposito (lab, passo 4); un insieme di valutazione vuoto fallisce (fail closed) | nostra pratica |
| Manca il token utente, la chiamata gira come service principal | Provare il percorso di user authorization; registrare le azioni fatte a nome degli utenti | fatto documentato (avviso nella pagina di autenticazione) |

## 7. Buone pratiche

- Di' "fatto documentato" o "nostra pratica" in ogni design review. Un controllo che è solo un file di testo è un consiglio, non un controllo.
- Tieni l'insieme di valutazione in Git, sintetico o approvato, e fai fallire quello vuoto o minuscolo. Una soglia è una decisione di persone: scrivila nella PR che la cambia, con un owner umano.
- Fissa le versioni della CLI Databricks e delle GitHub Actions (lo SHA completo del commit è il consiglio della documentazione) e dai al workflow `permissions: contents: read`. [Hardening](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- Tratta Preview e Beta come "può cambiare": metti l'etichetta nella PR che adotta la funzione.
- Prova `bundle destroy` e un rollback su dev, a calendario.

## 8. Trappole comuni

- Insegnare Knowledge Assistant o Supervisor Agent come il modo di costruire agenti: ora sono legacy.
- Cercare una chiave `agents:` in `databricks.yml`: non esiste nella pagina delle risorse.
- Dare per scontato che gli amministratori non possano aggirare le regole dell'ambiente (di default possono).
- Mettere due team su una riga di CODEOWNERS aspettandosi che approvino entrambi (ne basta uno).
- Usare `pull_request_target` e fare checkout del codice della PR.
- Endpoint MCP del workspace che "bypass Unity Gateway": lì niente policy né tracing a livello MCP.
- Fidarsi di un gate verde: il gate che non hai rotto di proposito è un gate che non hai provato.

## 9. La fabbrica costruita per davvero (nostra prova, 2026-12-30, Free Edition personale)

Questa parte è una **nostra osservazione**, non un fatto della documentazione. Il codice funzionante è in `lab/factory/` (160 test, non serve un workspace per eseguirli).

**Cosa è stato costruito.** Cinque ruoli con diritti separati: (1) Accoglienza, una App Databricks con un modello (Qwen3-Next 80B su un endpoint Foundation Model) che *propone* soltanto i valori, mentre il codice li valida e chiede ciò che manca; (2) Modifica, che trasforma una scheda approvata in un ramo e in una pull request e non unisce mai; (3) Regole, un programma semplice lanciato da un workflow GitHub; (4) Test, che esegue UNA scheda nel target `test` e scrive l'esito come commento sulla pull request; (5) Promozione, che gira nel target `prod` come service principal dedicato. Test e prod sono due target del bundle in un solo workspace (la Free Edition ne ha uno). Due tipi di richiesta passano dalla stessa strada: una tabella nuova, e uno spazio Genie su tabelle che la fabbrica ha già caricato (tre domande di esempio, una SELECT di sola lettura ciascuna).

**I due passaggi umani, nell'ordine.** La persona scrive `approvo <id richiesta>` prima che qualcosa arrivi in Git. Dopo il test, una persona unisce la pull request e scrive una frase *diversa*, `promuovo <id richiesta>`. Il ruolo 5 rifiuta se la pull request non è unita, se non passa più le regole, se il ruolo 4 non ha lasciato un commento PASSED per lo **stesso commit**, o se la frase non è esatta (test: dieci casi di blocco).

**Cosa abbiamo visto funzionare.** Una richiesta a parole è diventata una pull request con due file; il controllo delle regole è passato su GitHub e una pull request negativa (un ramo dell'agente che modifica `databricks.yml`) è stata respinta con tre motivi; l'App ha avviato il job di test e, dopo l'unione e la frase, il job di prod è girato come service principal; la tabella di prod appartiene a quel principal e l'utente umano non poteva leggerla finché non ha avuto un permesso; due conteggi in prod (300 e 120) coincidevano con le schede; lo spazio Genie è stato creato in test e in prod dallo stesso codice del job, con le tre query che restituivano righe (23, 6, 10), e riletto con le tabelle giuste.

**Cosa ci ha sorpreso (verificate ognuna sul vostro workspace).**
- Endpoint Foundation Model: Llama 3.3 70B e Llama 4 Maverick risultavano READY ma rispondevano HTTP 400 "deprecated". gpt-oss rispondeva con contenuto vuoto a un `max_tokens` piccolo. Qwen3-Next 80B Instruct rispondeva bene. Provate un endpoint prima di costruirci sopra.
- App: circa tre minuti dalla creazione a un'app utilizzabile, poi circa venti secondi per distribuire il codice. Cancellare un'App con la CLI lascia lo stato del bundle non aggiornato: `databricks bundle deployment unbind <chiave>` lo risolve.
- Un bundle con `run_as` un service principal dà 403 finché il vostro utente non ha il ruolo **Service principal: User** su di esso, e il permesso ha richiesto qualche minuto per essere rispettato (ha fallito una volta dopo averlo dato, poi ha funzionato).
- GitHub blocca `pull_request_target` di default sui repository pubblici (il workflow finisce in `startup_failure`). Abbiamo usato `pull_request` con il controllo letto dal ramo base; limite noto: il file del workflow viene dalla pull request, quindi un umano deve possedere quel percorso (CODEOWNERS, protezione dei rami: non impostati nella nostra prova).
- I task Python serverless eseguono lo script con `exec`, quindi `__file__` non esiste: passate la cartella delle librerie come parametro.
- Spazi Genie: crearne uno, rileggerlo e cestinarlo con la REST API ha funzionato sulla Free Edition. La risorsa di bundle `genie_spaces` è documentata (CLI 1.3.0 o successiva, motore di deploy direct, le tabelle devono esistere al deploy) ma **non l'abbiamo usata**. Uno spazio creato da un service principal è suo: date `CAN_RUN` agli utenti, `CAN_USE` su un SQL warehouse al principal, e `SELECT` sullo schema di prod ad `account users` (in Unity Catalog il gruppo di tutti gli utenti è `account users`, non `users`).
- Due bug che solo la prova dal vivo ha mostrato: un nome Python usato per un modulo e per un modello di richiesta, e un parametro mancante in un job serverless. I test offline non sostituiscono una prova reale.

**Cosa questa prova NON dimostra.**
- Le approvazioni delle due richieste di esempio sono state scritte via API dall'assistente, su richiesta del proprietario. La meccanica è provata (frase sbagliata rifiutata, frase giusta accettata); una persona che legge e decide no. Le unioni e le due frasi di promozione erano del proprietario.
- Protezione dei rami, CODEOWNERS, una GitHub App per una vera identità bot (il token è personale, quindi le pull request dell'agente sembrano scritte da una persona), persistenza dei dialoghi (le sessioni sono in memoria) e Agent Bricks **non** sono stati fatti né provati.
- Nessuno ha fatto una domanda allo spazio Genie di prod come utente di business; l'SQL l'ha scritto un modello ed è stato controllato solo dalle regole e dall'esecuzione.
- Test e prod condividono un workspace: la separazione è per target, schema e identità, più debole di due workspace.

## 10. Come l'abbiamo costruita, passo per passo (la nostra prova, 2026-12-30)

È la storia di una giornata di lavoro, nell'ordine in cui è successa. Ogni passo è stato una pull request in un repository usa e getta, e ognuno doveva funzionare dal vivo prima di cominciare il successivo. È **una nostra osservazione**, non un fatto della documentazione.

| Passo | Cosa abbiamo aggiunto | Cosa abbiamo imparato |
|---|---|---|
| 0 | Una nota di progetto: flusso, cinque ruoli, ambienti. | Scrivere prima i diritti di ogni ruolo ha reso più facili tutte le scelte successive. |
| 1 | Un bundle di base che carica una tabella da una piccola scheda (`sources/<nome>.yml`). | Provalo sul target `test` prima che esista qualsiasi agente. |
| 2 | Ruolo 1, raccolta: un modello legge la richiesta, il codice la controlla e chiede ciò che manca, una frase digitata approva. | Il modello propone soltanto. Il codice decide cosa è valido. |
| 3 | La stessa raccolta dentro una Databricks App, con il modello concesso come risorsa dell'App. | Circa tre minuti per una App nuova, circa venti secondi per ogni deploy del codice. |
| 4 | Ruolo 2, modifica: una richiesta approvata diventa un ramo e una pull request con due file. Non unisce mai. | Il token è limitato a un solo repository: contenuti e pull request. |
| 5 | Ruolo 3, regole: un workflow di GitHub, con il controllo letto dal ramo di base. | `pull_request_target` è bloccato sui repository pubblici, quindi abbiamo usato `pull_request` e scritto il limite. |
| 6 | Ruolo 4, test: l'App avvia un job su quella sola scheda nel target `test` e scrive il risultato come commento sulla pull request. | Una pull request negativa (un agente che modifica `databricks.yml`) deve fallire. Ha fallito, con tre motivi. |
| 7 | Ruolo 5, promozione: solo dopo l'unione di una persona, un test PASSED per lo stesso commit e una seconda frase digitata. Il job gira come service principal dedicato. | Darsi il ruolo su quel service principal ha richiesto minuti per essere riconosciuto. |
| 8 | Un secondo tipo di richiesta: uno spazio Genie con tre domande di esempio. | La stessa strada ha funzionato con file e controlli nuovi. La modifica è stata piccola perché la strada c'era già. |
| 9 | Un terzo tipo: una dashboard con esattamente tre grafici, e una bacheca in italiano. | Vedi sotto. |

**Gli ultimi due passi, nel dettaglio, perché ci hanno insegnato di più.**

- **Un agente Genie non è una dashboard.** Il proprietario aveva chiesto "una dashboard con tre grafici". Noi abbiamo costruito uno spazio Genie, che è una chat: disegna un grafico quando qualcuno fa una domanda, niente è disegnato in anticipo. Una dashboard mostra sempre gli stessi grafici ogni volta che la apri. Sono utili tutte e due, sono risorse diverse, e la pagina ora dice quale è quale.
- **Una dashboard si può creare con l'API.** Ne abbiamo creata, pubblicata e riletta una sulla Free Edition ([tutorial sull'API delle dashboard](https://docs.databricks.com/aws/en/dashboards/tutorials/dashboard-crud-api)). I bundle hanno anche una risorsa `dashboard` ([risorse dei bundle](https://docs.databricks.com/gcp/en/dev-tools/bundles/resources)) che non abbiamo usato: un job costruisce la dashboard dalla scheda, come fa per lo spazio.
- **Un tipo di richiesta nuovo va unito prima di poter essere usato.** Il controllo delle regole legge il verificatore dal ramo di base, di proposito. Così la prima pull request di una dashboard è fallita ("path is not on the allow-list") finché il codice che conosce le dashboard non è stato unito e il ramo aggiornato. È la regola che funziona, non un difetto.
- **Un deploy riscrive chi può avviare un job.** Dopo un secondo `bundle deploy`, l'App ha dato errore 500 su "esegui il test": ogni job aveva perso il diritto che l'App aveva ricevuto come risorsa. La correzione è elencare il service principal dell'App nei permessi di ogni job nel bundle. Un avviso ce l'aveva detto, e all'inizio l'abbiamo giudicato innocuo.
- **Un registro di chat è un pessimo pannello di controllo.** La prima pagina era una lunga conversazione. La seconda è una bacheca con una riga per richiesta, un pulsante per passo e uno stato letto solo da GitHub, quindi sopravvive a un riavvio dell'App.

## 11. L'architettura, in una pagina

```text
 utente di business               Databricks App (target test)                 GitHub (il repository)
 ──────────────────               ────────────────────────────                 ───────────────────────
 descrive il bisogno ───────────► 1 Raccolta   il modello propone, il codice valida
 scrive  approvo <id> ──────────►              scheda + file di richiesta (bozza→approvata)
                                  2 Modifica   ramo agent/<id> + pull request ───► PR con 2 file
                                                                                   3 Regole (GitHub Actions)
                                                                                     verificatore dal ramo di base
 preme "Esegui il test" ────────► 4 Test       avvia UN job ──► schema di test   ◄── commento PASSED / FAILED
 una persona unisce la PR  ───────────────────────────────────────────────────►   main ora contiene la scheda
 scrive  promuovo <id> ─────────► 5 Promozione controlla unione + PASSED + frase
                                               avvia il job di prod ──► schema prod (come service principal)
```

**Dove sta ogni cosa**

| Cosa | Dove | Perché lì |
|---|---|---|
| La verità su ciò che esiste | Git: una scheda per tabella, spazio o dashboard, più la richiesta approvata | Rivedibile, versionata, e la bacheca si ricostruisce da lì |
| Il dialogo in corso | Memoria dell'App | Costa poco. Il prezzo: un riavvio dell'App perde le conversazioni aperte |
| Le regole | Uno script sul ramo di base, eseguito da GitHub Actions | Una pull request non può riscrivere le regole che la giudicano |
| Test e prod | Due target del bundle in un solo workspace: altro schema, altri job, altra identità | Economico sulla Free Edition. Più debole di due workspace |
| Il modello | Un endpoint di serving concesso all'App come risorsa | Il bundle decide quale modello l'App può chiamare |

**Di cosa ha bisogno ogni ruolo**

| Ruolo | Identità | Diritti necessari |
|---|---|---|
| 1 Raccolta | Service principal dell'App | Interrogare l'endpoint del modello (risorsa dell'App) |
| 2 Modifica | La stessa App, con un token del repository tenuto come segreto | Contenuti e pull request su un solo repository. Non unisce mai |
| 3 Regole | GitHub Actions, nessun segreto | Leggere la pull request, farla passare o fallire |
| 4 Test | La stessa App | Avviare i tre job di test (`CAN_MANAGE_RUN`) |
| 5 Promozione | La stessa App avvia i tre job di prod, che girano come **service principal dedicato** | Quel principal scrive solo lo schema prod. L'App avvia un job di prod solo dopo un'unione, un test PASSED e la frase digitata |

Una nota onesta: i ruoli 1, 2, 4 e 5 condividono una sola identità dell'App, quindi la loro separazione la fa il codice, non la piattaforma. Solo la scrittura in produzione ha un'identità propria. Un progetto più rigoroso darebbe a ogni ruolo una App sua.

**I tre tipi di richiesta condividono la stessa strada.** Un tipo è un formato di scheda, un insieme di regole e un job. Aggiungere il terzo ha richiesto poche ore della stessa giornata, perché la strada (approvazione, pull request, regole, test, promozione, bacheca) c'era già.

**Limiti noti, scritti.** Il titolo diventa il nome del file, quindi un titolo già esistente viene rifiutato solo all'apertura della pull request, non prima. Una dashboard pubblicata incorpora le credenziali dell'identità che la pubblica, e la nostra sta nella cartella condivisa dove il gruppo `users` risultava anche con diritti di gestione: controlla prima di copiarla. Non abbiamo impostato branch protection né CODEOWNERS, e il token del repository è personale.

## 12. Memoria e documentazione: "era già stato fatto?" (aggiunta il 2027-01-02)

Dopo il primo giorno, il proprietario ha fatto due domande a cui la fabbrica non sapeva rispondere. Qualcuno ha già chiesto questa cosa? E dov'è la storia di ogni richiesta: il bisogno di business, la soluzione, come è stata costruita? La fabbrica di allora si accorgeva di un doppione solo se due nomi di file erano uguali, e solo all'apertura della pull request. Lasciava una scheda di registro, non un documento. Questa sezione è **un nostro progetto e una nostra misura**, non un fatto della documentazione.

**Cosa abbiamo aggiunto (`lab/factory/`, 160 test, non serve un workspace)**
- **Un indice di ciò che esiste.** Costruito dalle schede sul ramo principale (`sources/`, `spaces/`, `dashboards/`) e dai documenti delle richieste. Nessun database nuovo: la memoria resta Git.
- **Un punteggio deterministico "già fatto?"** (`src/catalog_lib.py`): tabelle in comune, parole in comune in nome, titolo e descrizione (con un piccolo elenco di parole italiano-inglese), stesso tipo di richiesta. Stesso ingresso, stesso numero. Soglia 0,45; da 0,8 in su il parere di un modello non può mai nascondere il candidato.
- **Il modello aggiunge solo una riga.** Senza modello vale il punteggio, e il testo della richiesta e dei documenti è un dato, mai un'istruzione.
- **Decide la persona.** Se qualcosa sembra simile, la pagina lo dice con un link. Scrivere `riusa` chiude la sessione e non nasce nessuna richiesta. Altrimenti una frase sul perché la richiesta è diversa viene salvata come `differs_because` nella richiesta e finisce nel documento.
- **Un controllo anticipato del titolo.** Un titolo o un nome già esistente viene rifiutato nel dialogo, non alla pull request.
- **Un documento nella stessa pull request** (`docs/requests/<id>.md`, `src/doc_lib.py`): il requisito di business con le parole dell'utente, la soluzione proposta e l'approvazione. I **fatti** vengono dalla scheda e dalla richiesta. Il modello scrive un solo paragrafo, "perché questa soluzione", segnato come testo di un modello da rivedere; se il modello fallisce, il paragrafo manca.
- **Le regole ora controllano tre file** (scheda, richiesta, documento): il documento deve stare nella cartella ammessa e citare l'id della richiesta e il titolo della scheda.
- **"Storia" nell'App** (`GET /doc/<pr>`): il documento più la realizzazione, composta al momento dai commenti della pull request dei ruoli di test e di produzione. L'App dopo la promozione non scrive sul ramo principale: la realizzazione si legge da GitHub, non si spinge.

**Cosa abbiamo misurato, e quanto fidarsi**

| Insieme | Richieste | Risultato |
|---|---|---|
| Messa a punto (ha scelto la soglia) | 8 | i casi senza corrispondenza arrivavano a 0,24, quelli con corrispondenza partivano da 0,70 |
| Verifica (scritta dopo, usata una volta) | 12: 6 che devono corrispondere, 6 che no | 6 su 6 trovate con la scheda giusta, 1 falso allarme |

Precisione 6 su 7, richiamo 6 su 6. Il falso allarme è una dashboard sui resi dei clienti, proposta come "già coperta dalla tabella `customers`". Gli insiemi sono piccoli e li ha scritti la stessa persona che ha costruito il controllo: leggilo come una prima indicazione. Un controllo fatto di parole in comune mancherà anche una richiesta scritta con un altro vocabolario.

**Cosa abbiamo visto dal vivo, in sola lettura.** L'App è stata distribuita e interrogata senza approvare nulla. Una dashboard con vendite mensili, vendite per città e i 10 prodotti con meno scorta è stata riconosciuta come coperta dalla dashboard esistente (punteggio 1,0); una tabella delle vendite del negozio come coperta da `sales` (0,705); una tabella nuova dei "negozi" è arrivata alla bozza con le parole dell'utente conservate e il paragrafo "perché"; un nome già usato è stato rifiutato subito. Questo resoconto viene dalla sessione che l'ha costruito, non da una verifica indipendente.

**Scelte da copiare**
- **I fatti dalla scheda, la prosa dal modello, e le due cose sono etichettate.** Chi legge il documento sa sempre quale è quale.
- **Un controllo che propone, non blocca.** Un falso allarme costa una frase all'utente. Un blocco duro costerebbe una richiesta.
- **Se GitHub non si legge, il controllo viene saltato e la pagina lo dice.** Fallire chiudendo fermerebbe la fabbrica per un motivo che non c'entra con la richiesta.
- **Le pull request vecchie continuano a funzionare.** La promozione non esige un documento per le pull request unite prima della regola (un documento, se c'è, viene controllato comunque).

**Cosa questa prova NON dimostra**
- Una pull request vera con i tre file e la vista "Storia" su una richiesta reale non era stata eseguita quando è stato scritto questo modulo: serve l'`approvo` del proprietario. Il documento è provato con i test e disegnando una bozza.
- I ruoli di test e di produzione non sono stati eseguiti ancora con un documento.
- L'indice vede solo ciò che è passato dalla fabbrica. Uno spazio Genie o una dashboard creati a mano nel workspace per lui sono invisibili.
- Un paragrafo scritto da un modello può essere sbagliato. Per questo è segnato.
- Niente di tutto questo impedisce a qualcuno di descrivere apposta lo stesso bisogno con altre parole. È un aiuto contro il doppione in buona fede, non un controllo.

**Prossimi miglioramenti, non costruiti:** indicizzare gli oggetti creati a mano, conservare i dialoghi dopo un riavvio, un controllo periodico dei documenti che non corrispondono più alla scheda, un'identità per ogni ruolo.

## Quiz (5 domande, risposte in fondo)

1. Quale impostazione dell'ambiente GitHub impedisce a chi ha avviato un deployment di approvarlo?
2. `agentbricks deploy` è una risorsa del bundle, e che etichetta di rilascio ha la pagina dell'Agent Bricks CLI?
3. Da dove viene la soglia di superamento del nostro gate di valutazione?
4. Perché serve una riga CODEOWNERS per `/.github/CODEOWNERS` stesso?
5. Nomina due cose che il bundle del lab contiene e che la documentazione elenca come risorse del bundle, e una che di proposito non contiene.

**Risposte.**
1. "Prevent self-review". [Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
2. No, non è nella tabella delle risorse; la pagina della CLI è etichettata Beta. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli)
3. Nostra pratica: le pagine lette mostrano come eseguire e confrontare le valutazioni ma non definiscono nessuna soglia. [Run evaluations in CI](https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/evaluate-in-ci)
4. Altrimenti una PR potrebbe cambiare chi è owner di tutto il resto; la documentazione dice di definire un owner per il file CODEOWNERS stesso. [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
5. Uno schema, un esperimento MLflow e un job; non contiene nessuna risorsa agente né un deploy di Agent Bricks, perché non sono risorse del bundle. [Resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources)

## Fonti ufficiali

[Agent Bricks](https://docs.databricks.com/aws/en/agents/concepts/) · [Agent Bricks CLI](https://docs.databricks.com/aws/en/agents/custom-agents/agent-bricks-cli) · [MCPs](https://docs.databricks.com/aws/en/generative-ai/mcp/) · [Authentication for agents](https://docs.databricks.com/aws/en/generative-ai/agent-framework/agent-authentication) · [Unity Gateway](https://docs.databricks.com/aws/en/ai-gateway/) · [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources) · [Ambienti GitHub](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) · [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners). Moduli collegati: 02, 09, 10, 11, 12, 13, 14. Elenco completo con le date di lettura: `sources.yml`.
