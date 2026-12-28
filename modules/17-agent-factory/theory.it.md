# Riepilogo teorico: La Fabbrica Agentica su Databricks

Una **fabbrica agentica** è il modello in cui gli agenti fanno lavoro vero, ma tutto ciò che producono passa dal bundle, è scritto in Git e arriva su Databricks solo dopo il sì di una persona.
Qui compaiono due tipi di affermazioni, e ogni punto dice quale: **fatto documentato** (letto sulla pagina ufficiale linkata il 2026-12-28, con l'etichetta di rilascio che la pagina mostra) e **nostra pratica** (design dell'Academy: non una funzione di Databricks o GitHub).
Bozza: non ancora rivista da una seconda persona. **Niente nel lab è stato eseguito su un workspace Databricks né su GitHub.** Le pagine sugli agenti cambiano in fretta: riapri il link prima di fidarti di un'etichetta.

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
2. **Controlli sulla pull request** (`lab/ci/pr-validate.yml`): test, un gate di valutazione offline, un controllo dei percorsi, poi `bundle validate` e `bundle plan` su dev con un'identità solo dev (modulo 11). Nostra pratica; i comandi validate e plan sono fatti documentati ([Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)).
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
