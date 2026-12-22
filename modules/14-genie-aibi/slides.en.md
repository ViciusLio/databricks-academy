<!-- slide title | eyebrow: 14 - Operate -->
# Genie <span class="accent">and AI/BI</span>

Gold tables people can talk to. Fix the data, and the answers fix themselves.

Note: About 50 minutes. Prerequisites: Unity Catalog basics (02), medallion gold (06), first bundle (09). All data is synthetic. Product names were checked in the live docs on 2026-12-22: names move fast, so say "check the page" when unsure.

<!-- slide dark | eyebrow: Paradise - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_VI -->
<p class="canto-verse">non ti fermar, se quella nol ti dice<br>che lume fia tra ’l vero e lo ’ntelletto.<br>Non so se ’ntendi: io dico di Beatrice;</p>

<small>Dante, Purgatorio VI, 44-46</small>

**Remake:** Se Genie sbaglia, cerca la radice:<br>chiarisci i nomi, e scrivi un buon commento;<br>pulisci il dato, e il lume è Beatrice.

<small>*Gloss (ours): If Genie gets it wrong, look for the root: make the names clear, write a good comment, clean the data, and the light is Beatrice.*</small>

Citrinitas, the golden dawn: Genie and AI/BI.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/genie-agents/best-practices -->
## Sara's mission

<p class="mission">The DataDevilAngel managers ask Genie: "Which store sold the most last week?" It answers in two seconds, with total confidence, and the number looks odd. Sara opens the gold table. Columns called c1, c2 and amt_x. No comments. Genie did its best.</p>

<div class="flow" markdown="1">
<span class="step">gold tables</span><span class="arrow">→</span><span class="step">?</span><span class="arrow">→</span><span class="step gold">a manager who trusts the answer</span>
</div>

<div class="joke" markdown="1">
Gigi, the legacy script, offers to answer all questions with "42". It is very consistent.
</div>

Note: The lesson of the module: the answer quality starts in the data model, not in the chat box. The scenario is made up.

<!-- slide light | eyebrow: 02 - Names | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/release-notes/product/2026/july -->
## What is Genie called today?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 💬 Genie One
A simplified interface for business users to discover and interact with data assets.
</div>
<div class="card" markdown="1">
#### 🧩 Genie Agents
Domain-specific environments where data teams set up trusted data, metrics and business rules. This is **your** part.
</div>
<div class="card" markdown="1">
#### 🧑‍💻 Genie Code
The AI coding and data assistant for developers inside the workspace.
</div>
</div>

- **Genie Spaces are now Genie Agents** (July 2026 release note). The docs say the capabilities are unchanged.
- Old tutorials, API names and some bundle keys still say "space".

<div class="callout tip" markdown="1">
"AI/BI" is still the name of the docs section that groups dashboards, Genie Agents, Unity Catalog semantics and Genie One.
</div>

Note: Do not teach "AI/BI Genie" as a product name: the Genie page does not use it. Genie Code is the new name of the Databricks Assistant (March 2026 release note, see docs/FACTS.md).

<!-- slide light | eyebrow: 03 - How it works | src: https://docs.databricks.com/aws/en/genie-agents/ -->
## A Genie Agent is a curated chat

<div class="flow" markdown="1">
<span class="step">UC tables, views, metric views</span><span class="arrow">→</span><span class="step gold">Genie Agent</span><span class="arrow">→</span><span class="step">natural-language answers + SQL</span>
</div>

A data team curates the agent with:

- datasets registered to Unity Catalog
- example SQL queries
- SQL expressions for business meaning
- text instructions

<div class="callout tip" markdown="1">
You do the first bullet before anyone opens the chat. It is also the one that counts most (next slide).
</div>

Note: A business user needs SELECT on the attached tables, and CAN VIEW or CAN RUN on the agent (set-up page). Creating needs a pro or serverless SQL warehouse.

<!-- slide light | eyebrow: 04 - Prepare | src: https://docs.databricks.com/aws/en/genie-agents/best-practices -->
## Comments are the cheapest model upgrade

The docs: quality table and column descriptions in Unity Catalog are critical for accuracy.

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 😶 Before
`gold_t7`
`c1`, `c2`, `amt_x`

No comments.
</div>
<div class="card" markdown="1">
#### 😇 After
`gold_orders`
`store_id`, `order_date`, `order_total_eur`

Each with a one-line comment: unit, tax, what is excluded.
</div>
</div>

- Clear column names and descriptions help produce good responses. Check any AI-generated description before you keep it.
- Edits inside the agent do not overwrite the Unity Catalog metadata.

Note: Naming conventions beyond "clear" are not defined by the docs. Our own rule for the lab: business words, units in the name, one meaning per column. Label it as ours.

<!-- slide light | eyebrow: 05 - Shape | src: https://docs.databricks.com/aws/en/genie-agents/best-practices, https://docs.databricks.com/aws/en/genie-agents/set-up, https://docs.databricks.com/aws/en/genie-agents/tune-quality -->
## Give Genie a small, clean desk

| What the docs say | Number |
|---|---|
| Tables, views or metric views per agent | up to 50 |
| Best practice | five or fewer tables, fewer columns |
| Instructions per agent | 100 |

- Pre-join or de-normalize with views or metric views to remove ambiguity.
- Hide columns the agent does not need.
- Warehouse: pro or serverless; serverless recommended for performance.

<div class="joke" markdown="1">
A messy desk, a confused assistant. Even an angel loses the halo.
</div>

Note: Limits read on 2026-12-22. They can change: tell people to check the set-up page.

<!-- slide light | eyebrow: 06 - Metric views | src: https://docs.databricks.com/aws/en/uc-semantics/metric-views/, https://docs.databricks.com/aws/en/uc-semantics/metric-views/create -->
## Define "revenue" once

A **metric view** separates measures from dimensions: define the metric once, group it any way at query time.

```sql
CREATE OR REPLACE VIEW revenue_metrics
WITH METRICS LANGUAGE YAML AS $$
version: 1.1
source: main.genie_lab_dev.gold_orders
dimensions:
  - name: Order Month
    expr: DATE_TRUNC('MONTH', order_date)
measures:
  - name: Total Revenue
    expr: SUM(order_total_eur)
$$
```

- The YAML sits between `$$` delimiters. `fields` is a synonym of `dimensions` in the docs.
- Create needs a recent Databricks Runtime or a SQL warehouse: check the create page.

Note: Metric views are now under "Unity Catalog semantics". Two features are marked Beta (joins at query time, relationships between metric views): we do not use them. The lab view uses a plain `joins` entry inside the YAML.

<!-- slide dark | eyebrow: 07 - Query | src: https://docs.databricks.com/aws/en/uc-semantics/metric-views/query -->
## MEASURE() or nothing

<div class="terminal" markdown="1">
SELECT `Order Month`, MEASURE(`Total Revenue`)

FROM revenue_metrics GROUP BY ALL;
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ✅ Rule
Measures in a query must use `MEASURE`.
</div>
<div class="card" markdown="1">
#### 🚫 Rule
`SELECT *` is not supported on a metric view.
</div>
<div class="card" markdown="1">
#### 🔌 Where
SQL editor, notebooks, dashboards, Genie Agents, alerts, JDBC/ODBC.
</div>
</div>

Note: In dashboards the docs say MEASURE() is applied automatically and the metadata (synonyms, display names, formats) shows in the UI.

<!-- slide light | eyebrow: 08 - Dashboards | src: https://docs.databricks.com/aws/en/dashboards/, https://docs.databricks.com/aws/en/dashboards/limits -->
## AI/BI dashboards in one minute

- AI-assisted authoring, a visualization library, drafts you collaborate on, then **publish**.
- Datasets come from tables, views or custom queries.
- Published dashboards can be shared with people in the account, also without workspace access.
- Managed as code with Declarative Automation Bundles (docs, "Automate and integrate").

| Documented limit | Value |
|---|---|
| Pages per dashboard | 15 |
| Datasets per dashboard | 100 |
| Widgets per page | 100 |
| Table rows rendered | 100,000 |

Note: Limits page last updated Nov 25, 2026 in the docs. Charts render up to 15,000 rows for most chart types. The data-permission choice at publish time (shared or individual) is in the sharing docs: read it before you publish.

<!-- slide light | eyebrow: 09 - Which one | src: https://docs.databricks.com/aws/en/ai-bi/concepts -->
## Dashboard or Genie?

The docs call them two complementary product experiences.

| | Dashboard | Genie Agent |
|---|---|---|
| You know the questions | ✅ | |
| People ask new questions | | ✅ |
| Same picture for everyone | ✅ | |
| Needs curated tables and metrics | yes | yes |

<div class="callout tip" markdown="1">
Our rule of thumb (not a docs rule): a question asked every Monday is a dashboard tile. A question asked once is a chat.
</div>

<div class="joke" markdown="1">
Dashboards are the sacred scrolls. Genie is asking the choir.
</div>

Note: The table rows are our summary of the two experiences, not a docs table.

<!-- slide light | eyebrow: 10 - Bundles | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## What a bundle can deploy today

| YAML key | What it is | CLI stated on the page |
|---|---|---|
| `dashboards` | AI/BI dashboard (`.lvdash.json`) | 0.232.0 (fields) |
| `genie_spaces` | Genie space (old name) | 1.3.0 |
| `genie_agents` | Genie Agent (new name) | 1.29.0 |

- Both Genie keys are in the resources table of the docs. The page does not say which one replaces the other: **check it** before you choose.
- Genie resources need the `direct` deployment engine (module 09 and FACTS).
- Metric views and tables are created by SQL (a job), not by a dedicated resource key in this lab.

<div class="callout warn" markdown="1">
Our local CLI schema (v1.14.0) knows `genie_spaces` but not `genie_agents`. Old CLI, old keys.
</div>

Note: Versions re-read verbatim on the resources page on 2026-12-22 (dashboard fields 0.232.0, genie_spaces 1.3.0, genie_agents 1.29.0). The page is long and changes: re-open it before you promise a minimum CLI.

<!-- slide light | eyebrow: 11 - Generate | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Do not hand-write the JSON

<div class="flow" markdown="1">
<span class="step">build in the UI</span><span class="arrow">→</span><span class="step">bundle generate</span><span class="arrow">→</span><span class="step">review in Git</span><span class="arrow">→</span><span class="step gold">deploy</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle generate dashboard --existing-id <id> --profile <your-profile>

$ databricks bundle generate genie-space --existing-id <id> --profile <your-profile>
</div>

- Writes the resource YAML in `resources` and the definition file (`*.lvdash.json`, `*.geniespace.json`) in `src`.
- Without binding, deploying creates a **new** object, not an update. `--bind` is listed for `generate dashboard`; for `genie-space` the page lists no `--bind`: use `bundle deployment bind` (see the page).

Note: Subcommand names from the bundle-commands page. The page states no CLI version for them. The "genie-space" command talks about a Genie agent in its description: same thing, new name.

<!-- slide dark | eyebrow: 12 - Watch it happen | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## The lab loop

<div class="flow" markdown="1">
<span class="step">deploy job</span><span class="arrow">→</span><span class="step">run</span><span class="arrow">→</span><span class="step">create agent + dashboard</span><span class="arrow">→</span><span class="step gold">generate + deploy</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle run build_gold -t dev --profile <your-profile>

*Built gold_orders (2000 rows), gold_stores (4 rows) and view revenue_metrics*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle summary -t dev --profile <your-profile>

*(lists the job and the resources you generated)*
</div>
{: .fragment }

Note: Expected outputs are written from the code and docs, not from a run. If the Genie key is rejected, the CLI is too old: say so and carry on with the dashboard.

<!-- slide light | eyebrow: 13 - Cost | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/release-notes/product/2026/july -->
## Limits and cost: only what the docs say

- Genie One and Genie Agents usage by users is **free through January 31, 2027**. Service principals are excluded and billed.
- Genie Code is pay-as-you-go with a per-user free monthly allowance (Genie page).
- Genie Agents need a pro or serverless SQL warehouse: that compute is a separate matter.
- What happens to pricing after January 31, 2027: **not stated**.

<div class="callout warn" markdown="1">
Do not promise a price. Re-read the Genie page the day you plan a rollout.
</div>

Note: Read on 2026-12-22. The July release notes also contain a billing correction and entries on budgets and the free usage that read differently from each other (July 15 vs July 21): read them before you rely on budgets for Genie. Quote the page, never a number from memory.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/genie-agents/best-practices, https://docs.databricks.com/aws/en/genie-agents/set-up, https://docs.databricks.com/aws/en/genie-agents/tune-quality, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Where Sara got burned

- **No comments, cryptic names.** Genie guesses, and guesses sound sure.
- **Fifty tables in one agent.** The docs say five or fewer.
- **Row filters on a table.** The whole table drops out of prompt matching (column masks drop only the masked columns).
- **Trusting AI-written descriptions** without reading them.
- **Missing SELECT** for the end user: they see nothing, or an error.
- **`bundle generate` without binding**, then deploy: a second object appears (`--bind` for dashboards, `bundle deployment bind` otherwise).
- **Old CLI, new key:** `genie_agents` rejected by the schema.

Note: Row filter and mask behaviour, user permissions and the bind note come from the set-up, tune-quality and bundle-commands pages. The first bullet's "guesses sound sure" is our remark, not a docs statement.

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/genie-agents/best-practices -->
## Mini quiz

1. What are Genie Spaces called now?
2. Name two things you do in Unity Catalog to help Genie answer well.
3. What must a query on a metric view use for measures?
4. Which command turns an existing dashboard into bundle files?

<div class="callout tip" markdown="1">
Answers on the next slide. Try first.
</div>

Note: Two minutes in pairs.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/uc-semantics/metric-views/query, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Quiz answers

1. Genie Agents (July 2026 release note).
2. For example: table and column comments, clear column names, a small set of tables, a metric view to pre-join and define measures.
3. The `MEASURE` function. `SELECT *` is not supported.
4. `databricks bundle generate dashboard --existing-id <id>` (`--bind` binds the dashboard so a deploy updates it instead of creating a copy).

Note: For question 2 accept any two from the best-practices page.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Genie Whisperer
- You can name the Genie family today and what changed from Genie spaces.
- You can prepare gold tables and a metric view so Genie answers well.
- You can say which resources a bundle deploys and generate their files.
- Next: the lab and the theory page.
</div>
