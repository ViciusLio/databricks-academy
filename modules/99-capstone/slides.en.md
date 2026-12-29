<!-- slide title | eyebrow: 99 - Capstone -->
# The Great Work, <span class="accent">from files to a product you can hand over</span>

One bundle, nine steps, a colleague who can run it without you.

Note: Final project, about 3 hours. It reuses modules 00 to 15 and teaches no new feature. Cast: Sara, junior data engineer at DataDevilAngel (fictional), Gigi the legacy script. Everything is synthetic; every CLI command carries a profile placeholder. Nothing in the lab was executed by the author on a workspace.

<!-- slide dark | eyebrow: The Return - Canto 9 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_XXXIV -->
<p class="canto-verse">tanto ch’i’ vidi de le cose belle<br>che porta ’l ciel, per un pertugio tondo.<br>E quindi uscimmo a riveder le stelle.</p>

<small>Dante, Inferno XXXIV, 137-139. Gloss (ours): until I saw the beautiful things the sky carries, through a round opening. And from there we came out to see the stars again.</small>

**Remake:** Uscimmo a rivedere un giorno raro:<br>nessun allarme: il lavoro è già in prod;<br>ben scritto, controllato, e il cielo è chiaro.

<small>*Gloss (ours): We came out to see a rare day again: no alarm, the work already in prod; well written, watched, and the sky clear.*</small>

Rubedo, the reddening: the capstone, the Work completed.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Sara's mission

<p class="mission">DataDevilAngel wants the orders data product in production, watched and documented. Sara must deliver it alone, then teach a colleague to run it.</p>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🧩 The rule
No new tricks. Every piece comes from a module you already did.
</div>
<div class="card" markdown="1">
#### 🏁 Done when
A colleague deploys to dev from your README, without calling you.
</div>
</div>

<div class="joke" markdown="1">
Gigi is retired. He sends a postcard from a cron job.
</div>

Note: Ask who has a project that only one person can run. The capstone is the cure.

<!-- slide light | eyebrow: 03 - Architecture | src: https://docs.databricks.com/aws/en/lakehouse/medallion, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## The product on one page

<div class="flow" markdown="1">
<span class="step">land</span><span class="arrow">→</span><span class="step">build</span><span class="arrow">→</span><span class="step">orchestrate</span><span class="arrow">→</span><span class="step gold">serve</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step">ship</span><span class="arrow">→</span><span class="step">watch</span><span class="arrow">→</span><span class="step">share</span>
</div>

| Layer | Bundle resource | Revisit |
|---|---|---|
| Storage | `schemas`, `volumes` | 02, 10 |
| Ingestion | files in a volume, read by the pipeline | 04 |
| Build | pipeline: bronze, silver, gold | 05, 06 |
| Orchestrate | job with 3 tasks, paused schedule | 07 |
| Serve | metric view, dashboard, Genie | 14 |
| Operate | audit and cost queries, `run_as` | 12, 13 |

Medallion is a recommended pattern, not a requirement.

Note: One bundle, nine steps; each lab step has a checkpoint and a 'stuck? module N' line. Lab folder: modules/99-capstone/lab. Honest label: the bundle passes the offline schema check and nobody has run it on a workspace yet. The table is also in the theory page. The docs list job, pipeline, schema, volume, dashboard and genie resources.

<!-- slide light | eyebrow: 04 - Steps 1-2 | src: https://docs.databricks.com/aws/en/volumes/, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Land: schema, volume, synthetic files

```yaml
resources:
  schemas:
    landing: {catalog_name: ${var.catalog}, name: "${var.env_prefix}landing"}
    # ... and bronze, silver, gold_sales, gold_shared the same way
  volumes:
    capstone_feed:
      catalog_name: ${var.catalog}
      schema_name: ${resources.schemas.landing.name}
      name: capstone_feed
      volume_type: MANAGED
```

A Python task writes JSON files (batch 1, then batch 2) into the volume, like an upstream system would.

<div class="callout tip" markdown="1">
Stuck? Module 02 (schemas, volumes), 04 (ingestion), 10 (resource references).
</div>

Note: Same as the module 06 lab, copied, not shared. Fixed seed, a few deliberately bad rows in batch 1.

<!-- slide light | eyebrow: 05 - Step 3 | src: https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/ldp/cdc, https://docs.databricks.com/aws/en/lakehouse/medallion -->
## Build: bronze, silver, gold

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🥉 Bronze
Raw, append-only, everything as text. Nothing is lost here.
</div>
<div class="card" markdown="1">
#### 🥈 Silver
Typed and checked. Expectations drop bad rows; they also land in a quarantine table. AUTO CDC keeps the current state.
</div>
<div class="card" markdown="1">
#### 🥇 Gold
Materialized views: a small star and daily revenue.
</div>
</div>

Expectation actions: warn, drop, fail.

<div class="callout tip" markdown="1">
Stuck? Module 05 (expectations), 06 (quarantine, AUTO CDC), 08 (testing).
</div>

Note: SQL files live in src/transformations. Batch 2 brings an update, a delete and a late event.

<!-- slide light | eyebrow: 06 - Step 4 | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/jobs/ -->
## Orchestrate: one job, four tasks

<div class="flow" markdown="1">
<span class="step">land_files</span><span class="arrow">→</span><span class="step gold">refresh_pipeline</span><span class="arrow">→</span><span class="step">apply_governance</span><span class="arrow">→</span><span class="step">publish_metrics</span>
</div>

```yaml
- task_key: refresh_pipeline
  depends_on: [{task_key: land_files}]
  pipeline_task:
    pipeline_id: ${resources.pipelines.great_work_pipeline.id}
```

`apply_governance` adds column comments and tags. The last task fails the job if a gold table is empty, then defines the metric view. The schedule exists and is **paused**.

<div class="callout tip" markdown="1">
Stuck? Module 07 (tasks, parameters, schedules).
</div>

Note: A job parameter `batch` picks which files land. Unpause the schedule only on purpose.

<!-- slide light | eyebrow: 07 - Step 5 | src: https://docs.databricks.com/aws/en/uc-semantics/metric-views/query, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Serve: one definition of revenue

<div class="terminal" markdown="1">
SELECT `Order Date`, MEASURE(`Total Revenue`)

FROM &lt;catalog&gt;.&lt;gold_sales_schema&gt;.dda_revenue_metric

GROUP BY ALL
</div>

- Measures are defined once and read with `MEASURE()`. `SELECT *` is not supported on a metric view.
- Dashboard or Genie Agent: build it in the UI, then pull it into the bundle with `databricks bundle generate dashboard` or `generate genie-space`.

<div class="callout tip" markdown="1">
Stuck? Module 14. The lab ships no dashboard file on purpose: you generate yours.
</div>

Note: Beatrice (Genie) answers from the light, but only if gold tables have clear names and comments. Genie resource keys depend on the CLI version: see module 14.

<!-- slide light | eyebrow: 08 - Step 6 | src: https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes, https://docs.databricks.com/aws/en/dev-tools/bundles/variables -->
## Deploy: dev first, then prod

| | `dev` | `prod` |
|---|---|---|
| Mode | `development` | `production` |
| Schemas | `dev_bronze`, `dev_silver`, `dev_gold_sales` ... | `bronze`, `silver`, `gold_sales` ... |
| Names | `[dev <you>]` prefix | no prefix |
| Schedule | paused | defined, paused here |
| Identity | you | `run_as` (a service principal is recommended) |

<div class="callout tip" markdown="1">
Stuck? Module 09, 10, 13.
</div>

Note: Production mode wants pipelines with development false and checks the Git branch. The lab uses your own user as run_as to stay simple; real prod uses a service principal.

<!-- slide light | eyebrow: 09 - Step 7 | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/flows, https://docs.databricks.com/aws/en/dev-tools/ci-cd/github -->
## Ship: CI as a template

<div class="flow" markdown="1">
<span class="step">pull request</span><span class="arrow">→</span><span class="step">validate + plan</span><span class="arrow">→</span><span class="step">merge</span><span class="arrow">→</span><span class="step gold">deploy dev</span><span class="arrow">→</span><span class="step">approve</span><span class="arrow">→</span><span class="step">deploy prod</span>
</div>

- Two files in `lab/ci/`. They do nothing here: copy them to your own repository's `.github/workflows/`.
- Authentication through workload identity federation, no stored token.

<div class="callout tip" markdown="1">
Stuck? Module 11 (OIDC subject, environments, pinned CLI).
</div>

Note: Host and client id come from GitHub environment settings, never from the file. Pin the setup-cli version to a tag you tested.

<!-- slide light | eyebrow: 10 - Step 8 | src: https://docs.databricks.com/aws/en/admin/system-tables/audit-logs, https://docs.databricks.com/aws/en/admin/system-tables/billing, https://docs.databricks.com/aws/en/admin/system-tables/jobs -->
## Watch: three questions

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🕵️ Who touched it?
`system.access.audit`
</div>
<div class="card" markdown="1">
#### 💥 What failed?
`system.lakeflow.job_run_timeline`
</div>
<div class="card" markdown="1">
#### 💸 What did it cost?
`system.billing.usage`, summed so corrections net out
</div>
</div>

Stuck? Modules 12 and 13. System tables need access to be granted.

<div class="joke" markdown="1">
The 3 a.m. alert now has to book a meeting.
</div>

Note: SQL templates in lab/sql, not executed by the author. Read the rows before trusting any filter. Records typically show up within hours, not instantly.

<!-- slide dark | eyebrow: 11 - Watch it happen | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: the whole loop

<div class="terminal" markdown="1">
$ cd modules/99-capstone/lab

$ databricks bundle validate -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

$ databricks bundle run great_work_run -t dev --profile <your-profile>
</div>
{: .fragment }

<div class="terminal" markdown="1">
run URL: https://&lt;workspace&gt;/...   (illustrative, not captured from a real run)
</div>
{: .fragment }

Note: Not-main catalog? Add --var="catalog=<your-catalog>" to every command. Batch 2: see the README for --params and its caveat.

<!-- slide light | eyebrow: 12 - Pitfalls | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🎯 Wrong target
Forgot `-t`. Now `summary` comes before `destroy`.
</div>
<div class="card" markdown="1">
#### 🧹 Leftover schemas
`destroy` removes jobs, pipelines and artifacts. The docs are silent on tables.
</div>
<div class="card" markdown="1">
#### 😴 "It never runs"
Dev mode pauses schedules.
</div>
<div class="card" markdown="1">
#### 📂 Dead CI
Workflow files outside `.github/workflows/` do nothing.
</div>
</div>

<div class="joke" markdown="1">
Moral: a Great Work that only runs on your laptop is a hobby.
</div>

Note: Each card is documented behaviour from modules 09, 11. Free Edition: the CLI and bundles worked there in our run of 2026-12-29 (docs/LAB_TEST_LOG.md).

<!-- slide light | eyebrow: 13 - Self-check | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Self-assessment: the skills matrix

- The theory page has one row per outcome of modules 00 to 15. Tick only what you can do **without looking**.
- Every empty box names the module to reopen.
- Aim: no empty box in 09, 10, 11 before you call it done.

<div class="callout tip" markdown="1">
Our advice, not a rule: sort the empty boxes by module and redo that lab, not the whole course.
</div>

Note: The matrix is generated from the module.yml outcomes, so it stays honest when modules change.

<!-- slide dark | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/uc-semantics/metric-views/query -->
## Mini quiz

1. `--var` and a target `variables` value disagree. Who wins?
2. Name the three expectation actions.
3. How do you read a measure from a metric view?

Note: Answers on the next slide. Seven more questions on the theory page.

<!-- slide light | eyebrow: 15 - Answers | src: https://docs.databricks.com/aws/en/dev-tools/bundles/variables, https://docs.databricks.com/aws/en/ldp/expectations, https://docs.databricks.com/aws/en/uc-semantics/metric-views/query -->
## Answers

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1
The `--var` flag.
</div>
<div class="card" markdown="1">
#### 2
Warn, drop, fail.
</div>
<div class="card" markdown="1">
#### 3
With `MEASURE()`.
</div>
</div>

Note: Ten questions with answers and links are on the theory page.

<!-- slide dark | eyebrow: 16 - The Return | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_XXXIII -->
## Rubedo: the Work comes back to earth

<p class="canto-verse">sì come rota ch’igualmente è mossa,<br>l’amor che move il sole e l’altre stelle.</p>

<small>Dante, Paradiso XXXIII, 144-145. Gloss (ours): like a wheel that is moved evenly, the love that moves the sun and the other stars.</small>

**Remake:** Come una ruota che gira pian piano,<br>dal README chiunque la rimette in moto,<br>e il buon lavoro, poi, passa di mano.

<small>*Gloss (ours): Like a wheel turning slowly, anyone can set it moving again from the README, and good work, then, passes from hand to hand.*</small>

In the tradition, rubedo is the last stage. Ours is practical: the knowledge is written down (bundle), protected (audit, cost) and shared.

Note: Epigraph only. Dante ends in Paradise; our fourth book descends again, see docs/NARRATIVE.md.

<!-- slide light | eyebrow: 17 - Teach it back | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
## Sara teaches a colleague

Five minutes, no slides, one whiteboard.

1. Draw the product: files, pipeline, job, serving (4 boxes).
2. Say where `dev` and `prod` differ (3 things).
3. Show one checkpoint failing on purpose and how you read it.
4. The colleague runs `validate` and `deploy -t dev` from your README.
5. They write down the one sentence that was unclear. You fix the README.

<div class="callout tip" markdown="1">
If you cannot explain a box, reopen the module on the right of the table. That is the point of the exercise.
</div>

Note: Teaching is the last test. The README of the product is the deliverable that remains.

<!-- slide light | eyebrow: 18 - What next | src: https://www.databricks.com/learn/training/home, https://www.databricks.com/learn/certification, https://docs.databricks.com/aws/en/getting-started/ -->
## What next

- Official **training** page: free on-demand courses and role pathways, including a Data Engineer pathway. Lists change, read the page.
- Official **certification** page: it names the exams "Databricks Certified Data Engineer Associate" and "Databricks Certified Data Engineer Professional". Fees and content: read the page, we do not copy them.
- **Docs getting started**: points to free training and Lakeflow tutorials.

<div class="callout warn" markdown="1">
We do not teach to an exam. This course is not an exam guide.
</div>

Note: Everything here was read live on 2026-12-22. Pointers only, no numbers.

<!-- slide dark | eyebrow: 19 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Magnum Opus
- You can assemble an end-to-end data product as one bundle with dev and prod targets.
- You can ship it with CI, watch it with audit and cost queries, and document it.
- You can teach it to a colleague. That is the real proof.
- Next: sharing it out (module 15), the theory page (skills matrix and 10-question quiz), then your own project. Gigi sends a postcard.
</div>

Note: Same outcomes as module.yml. Close with the colleague's one unclear sentence.
