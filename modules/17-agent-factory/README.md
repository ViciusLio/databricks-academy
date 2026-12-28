# 17 · The Agentic Factory: agents build, humans approve

> After this module you can say what Databricks offers for agents today (and what is Beta or Public Preview), and design a factory where coding agents propose changes as bundle code that reaches production only through a pull request, an evaluation gate and a human approval.

### English

**Mission.** DataDevilAngel lets coding agents write bundle code for the support-ticket agent. On Monday an agent 'helpfully' widens a grant and edits the workflow that checks it. Sara designs the factory so agents can build everything and approve nothing.

**After this module you can:**

- State what Databricks documents today for agents (Agent Bricks, MCP, evaluation, Unity Gateway) and the exact label of each: Beta, Public Preview or none shown
- Say which agent-related things are bundle resources and which are not, and show the documented way for the rest
- Design the factory: agent branch, pull request, CI gate, protected environment with required reviewers, deploy credentials the agent never sees
- Write a policy file and a CODEOWNERS file that keep permissions, workflows and prod targets out of an agent's reach
- Answer a risk table (prompt injection, over-broad grants, runaway cost, self-editing guardrails) and mark each control as docs fact or our practice

| Skills | Badge | Duration | Level | Prerequisites | Free Edition | Status |
|---|---|---|---|---|---|---|
| `agents`, `agent-bricks`, `mlflow-evaluation`, `mcp`, `bundles`, `ci-cd`, `governance` | 🏅 Factory Foreman | 60 min | advanced | `09-dabs-101`, `11-cicd`, `13-security-cost`, `14-genie-aibi` | partial | draft |

**What is inside**

- [Slides](https://viciuslio.github.io/databricks-academy/en/17-agent-factory/slides.html) · `slides.en.md`
- [Theory recap](https://viciuslio.github.io/databricks-academy/en/17-agent-factory/theory.html) · `theory.en.md`
- Lab (bundle): [`lab/`](lab/)
- Sources: [`sources.yml`](sources.yml)

### Italiano

**Missione.** DataDevilAngel lascia che agenti di codice scrivano il codice del bundle per l'agente dei ticket di supporto. Lunedì un agente 'per aiutare' allarga un permesso e modifica il workflow che lo controlla. Sara progetta la fabbrica in cui gli agenti costruiscono tutto e non approvano niente.

**Dopo questo modulo sai:**

- Dire cosa documenta oggi Databricks per gli agenti (Agent Bricks, MCP, evaluation, Unity Gateway) e l'etichetta esatta di ciascuno: Beta, Public Preview o nessuna
- Dire quali cose legate agli agenti sono risorse del bundle e quali no, e mostrare il modo documentato per le altre
- Progettare la fabbrica: branch dell'agente, pull request, gate in CI, ambiente protetto con revisori obbligatori, credenziali di deploy che l'agente non vede mai
- Scrivere un file di policy e un CODEOWNERS che tengono permessi, workflow e target prod fuori dalla portata di un agente
- Rispondere a una tabella dei rischi (prompt injection, permessi troppo larghi, costi fuori controllo, guardrail modificati dall'agente) e marcare ogni controllo come fatto documentato o nostra pratica

| Competenze | Badge | Durata | Livello | Prerequisiti | Free Edition | Stato |
|---|---|---|---|---|---|---|
| `agents`, `agent-bricks`, `mlflow-evaluation`, `mcp`, `bundles`, `ci-cd`, `governance` | 🏅 Capofabbrica | 60 min | advanced | `09-dabs-101`, `11-cicd`, `13-security-cost`, `14-genie-aibi` | partial | draft |

**Cosa contiene**

- [Slide](https://viciuslio.github.io/databricks-academy/it/17-agent-factory/slides.html) · `slides.it.md`
- [Ripasso teorico](https://viciuslio.github.io/databricks-academy/it/17-agent-factory/theory.html) · `theory.it.md`
- Lab (bundle): [`lab/`](lab/)
- Fonti: [`sources.yml`](sources.yml)

<sub>Generated from module.yml by scripts/gen_readmes.py. Edit module.yml, not this file.</sub>
