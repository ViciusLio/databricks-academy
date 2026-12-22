<!-- slide title | eyebrow: 01 - Platform -->
# Platform & Lakehouse: <span class="accent">where your code runs</span>

Control plane, compute plane, serverless, the workspace and your first SQL on sample data. Learn the map before you get lost.

Note: About 45 minutes. Everything here uses Databricks sample data, nothing real. Product names change often, so every claim has a source link on its slide. The docs we read are the AWS flavour of docs.databricks.com; Azure and GCP pages exist and can differ in details.

<!-- slide dark | eyebrow: Prologue - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Inferno/Canto_I -->
<p class="canto-verse">Ma poi ch’i’ fui al piè d’un colle giunto,<br>là dove terminava quella valle<br>che m’avea di paura il cor compunto,</p>

<small>Dante, Inferno I, 13-15</small>

**Remake:** Gestisce loro il piano di controllo;<br>l’app web ci vive; il calcolo ha due case:<br>studia la mappa, prima del tracollo.

<small>*Gloss (ours): They run the control plane, and the web app lives there; compute has two homes (serverless on their side, classic on yours). Study the map before you come apart.*</small>

Prima materia: the platform and where your code runs.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/getting-started/overview -->
## Sara's mission

<p class="mission">Sara just joined the data team at DataDevilAngel. On Monday she runs her first query and gets an answer in seconds. Then her manager asks: "Nice. Where did that run, and where does the data live?" Sara says "...the cloud?"</p>

- Whose machines ran it: hers, the company's, or Databricks'?
- Where are the notebook and the data stored?
- Why does a colleague use a different kind of compute?

<div class="joke" markdown="1">
"The cloud" is a fine answer for the weather. Let's give her a better one.
</div>

Note: Sara and DataDevilAngel are fictional. Ask who has run a query without knowing where it executed. The next slides answer the three questions in order: planes, storage, compute.

<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/lakehouse/ -->
## What is a lakehouse?

- A data lakehouse "combines the benefits of data lakes and data warehouses".
- Databricks is built on Apache Spark: compute is decoupled from storage.
- Two key technologies on top: **Delta Lake** (ACID transactions, schema enforcement) and **Unity Catalog** (governance for data and AI).
- One platform for BI, data engineering and ML workloads, on the same governed data.

<div class="callout tip" markdown="1">
Mental model: files in cloud storage, plus a table format, plus a catalog that knows who can see what.
</div>

<div class="joke" markdown="1">
A lakehouse is not a house by a lake. Sara checked. Twice.
</div>

Note: Do not oversell. The docs describe the pattern; the next modules go deep on Delta (03) and Unity Catalog (02). The "medallion" layering often used on a lakehouse is module 06.

<!-- slide light | eyebrow: 03 - Account and workspace | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/getting-started/concepts -->
## Account, workspace, metastore

- An **account** is the top-level construct. At account level you manage identities, workspaces, Unity Catalog metastores and usage (billing, policies).
- A **workspace** is where you work: ingestion, exploration, scheduled jobs, ML training.
- A **metastore** is the central governance system for tables and models. One metastore can be linked to several workspaces in the same region, so they all see the same data.
- Data is addressed as `catalog.schema.object`.

<div class="callout tip" markdown="1">
Two workspaces, one metastore: the same `catalog.schema.table` name points to the same data in both.
</div>

Note: The tip is our illustration of the docs statement that workspaces linked to one metastore see the same data. The three-level namespace is the thing people use every day. Module 02 covers it in depth.

<!-- slide light | eyebrow: 04 - Architecture | src: https://docs.databricks.com/aws/en/getting-started/overview -->
## Control plane vs compute plane

- **Control plane**: backend services that Databricks manages in the Databricks account. The web application lives here.
- **Compute plane**: where your data is processed. Two kinds:
  - **Serverless compute plane**: runs in the Databricks account.
  - **Classic compute plane**: runs in your own cloud account (AWS in these docs).

<svg viewBox="0 0 900 250" width="100%" style="max-height:290px" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Control plane above, two compute planes below"><rect x="10" y="10" width="880" height="60" rx="12" fill="#0B1F3A" stroke="#F5B200" stroke-width="3"/><text x="450" y="48" text-anchor="middle" font-size="22" font-weight="800" fill="#F5B200">Control plane: Databricks account (web app, backend services)</text><rect x="10" y="120" width="420" height="120" rx="12" fill="#1A7EE0"/><text x="220" y="165" text-anchor="middle" font-size="21" font-weight="800" fill="#fff">Serverless compute plane</text><text x="220" y="200" text-anchor="middle" font-size="16" fill="#fff">runs in the Databricks account</text><rect x="470" y="120" width="420" height="120" rx="12" fill="#fff" stroke="#1A7EE0" stroke-width="3"/><text x="680" y="165" text-anchor="middle" font-size="21" font-weight="800" fill="#0B1F3A">Classic compute plane</text><text x="680" y="200" text-anchor="middle" font-size="16" fill="#0B1F3A">runs in your cloud account</text><path d="M220 70 V120 M680 70 V120" stroke="#F5B200" stroke-width="4"/></svg>

Note: Draw the two boxes on a whiteboard. The docs diagram is worth opening live. The overview links separate networking pages for the serverless and the classic compute plane; mention they exist, do not teach them here.

<!-- slide light | eyebrow: 05 - Storage | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/getting-started/concepts -->
## Where does everything live?

| What | Where |
|---|---|
| Notebooks, queries, dashboards, repos, small files | **Workspace file system** (assets you create in the UI) |
| Job run results, notebook revisions, cluster logs | **Workspace system data** (internal) |
| Your tables and volumes | **Unity Catalog**, separate from both of the above |

- Volumes organize and govern access to non-tabular data.
- DBFS root and mounts are a deprecated pattern.

<div class="callout warn" markdown="1">
Keep your tables in Unity Catalog, not in workspace files.
</div>

Note: The warning is advice that follows from the separation in the docs; the docs say workspace storage is separate from your UC tables and volumes and recommend UC for managing data access. In classic workspaces the workspace storage bucket is in your cloud account; do not delete or modify it.

<!-- slide light | eyebrow: 06 - Compute menu | src: https://docs.databricks.com/aws/en/compute/, https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types, https://docs.databricks.com/aws/en/getting-started/concepts -->
## Three kinds of compute

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Serverless
On-demand, managed by Databricks. For notebooks, jobs and Lakeflow pipelines.
</div>
<div class="card" markdown="1">
#### Classic
Clusters you create and configure. Standard or dedicated access mode.
</div>
<div class="card" markdown="1">
#### SQL warehouse
Optimized for SQL and BI. Serverless, pro or classic.
</div>
</div>

- Billing is in DBUs, "units of processing capability per hour" (see the pricing page for amounts).

<div class="joke" markdown="1">
Picking compute is like picking wings: bigger is not always the answer. (Gigi disagrees.)
</div>

Note: Do not quote prices; the docs point to the pricing page. A cluster is "all-purpose" (interactive, shareable, you can restart it) or "job" (created by the job scheduler, ends with the job).

<!-- slide light | eyebrow: 07 - Serverless | src: https://docs.databricks.com/aws/en/compute/serverless/, https://docs.databricks.com/aws/en/compute/serverless/limitations -->
## Serverless: what you get, what you give up

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ✅ You get
No provisioning in your cloud account. Available by default in most workspaces (Unity Catalog enabled ones have access). "Versionless": always the latest runtime.
</div>
<div class="card" markdown="1">
#### ⚠️ You give up
R, and Scala or R in notebooks. RDD APIs (only Spark Connect). The Spark UI and Spark logs (use the query profile).
</div>
<div class="card" markdown="1">
#### 🔧 Defaults to know
ANSI mode on. Time zone UTC. Streaming: `Trigger.AvailableNow()` yes, `ProcessingTime` no.
</div>
</div>

Note: Read the limits page before moving old notebooks to serverless. ANSI mode means bad casts raise errors instead of returning NULL: good for data quality, surprising for old code.

<!-- slide light | eyebrow: 08 - Classic and SQL warehouses | src: https://docs.databricks.com/aws/en/compute/use-compute, https://docs.databricks.com/aws/en/compute/configure, https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types -->
## When you need classic or a warehouse

- **Classic access modes**: *Standard* (shared by users, isolated by Lakeguard) and *Dedicated* (one user or group). Databricks recommends standard unless you need something it does not support.
- **SQL warehouse types**: serverless starts in "typically between 2 and 6 seconds"; pro and classic take "typically about 4 minutes".
- Use **pro** when serverless warehouses are not available in your region, or you need custom networking to reach private databases.

<div class="callout tip" markdown="1">
Default choice for a new project: serverless. Move to classic only for a reason you can name.
</div>

Note: The default-choice tip is our teaching guidance, backed by the docs statement that Databricks recommends serverless for all job tasks (see the jobs page on the next slide's source). Reasons to leave serverless: an unsupported feature from the limits page, custom networking, or R and Scala.

<!-- slide light | eyebrow: 09 - Daily work | src: https://docs.databricks.com/aws/en/notebooks/, https://docs.databricks.com/aws/en/repos/, https://docs.databricks.com/aws/en/notebooks/notebook-export-import -->
## Notebooks, files, Git folders

- **Notebooks**: real-time coauthoring, several languages, automatic versioning, built-in visualizations.
- **Git folders** (formerly Repos): a visual Git client inside the workspace for notebooks and files.
- A `.py` or `.sql` file whose first line is a `Databricks notebook source` comment is a notebook; `COMMAND ----------` lines split cells.

```python
# Databricks notebook source
print("cell one")

# COMMAND ----------
print("cell two")
```

<div class="joke" markdown="1">
Notebooks: where "final_v2_REALLYFINAL" goes to retire and let Git take over.
</div>

Note: This source format is why notebooks diff nicely in Git, and why our lab notebook is a plain .py file you can read in the repo.

<!-- slide light | eyebrow: 10 - Daily work | src: https://docs.databricks.com/aws/en/jobs/run-serverless-jobs, https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples, https://docs.databricks.com/aws/en/dev-tools/ci-cd/ -->
## A data engineer's loop

<div class="flow" markdown="1">
<span class="step">Explore</span><span class="arrow">→</span><span class="step">Version</span><span class="arrow">→</span><span class="step">Package</span><span class="arrow">→</span><span class="step gold">Run on serverless</span>
</div>

- **Explore** in a notebook or the SQL editor. **Version** in a Git folder or your own repo. **Package** as a job in a bundle.
- Serverless compute for jobs supports notebook, Python script, dbt, Python wheel and JAR tasks.
- Bundles (DABs) can define jobs on serverless compute; for a notebook task you can omit the cluster.
- The docs call bundles "the recommended approach to CI/CD on Databricks".

Note: This is the loop the whole Academy follows. Modules 07 and 09 cover jobs and bundles; here we only plant the idea. DABs were called Databricks Asset Bundles until the March 2026 rename.

<!-- slide dark | eyebrow: 11 - Live | src: https://docs.databricks.com/aws/en/discover/databricks-datasets, https://docs.databricks.com/aws/en/getting-started/quick-start -->
## Live: explore a sample table

The `samples` catalog is available in Catalog Explorer and by name:

```sql
SELECT * FROM samples.nyctaxi.trips LIMIT 10;

DESCRIBE TABLE samples.nyctaxi.trips;

SELECT pickup_zip,
       count(*)                   AS trips,
       round(avg(fare_amount), 2) AS avg_fare
FROM samples.nyctaxi.trips
GROUP BY pickup_zip
ORDER BY trips DESC
LIMIT 10;
```

Note: Run each statement in a notebook or the SQL editor, attached to serverless compute or a serverless warehouse. The docs show the first query; the column names fare_amount and pickup_zip appear in the chart steps of the official quick start tutorial. If DESCRIBE shows different columns on your workspace, trust DESCRIBE. We did not execute these statements while writing the module (see sources.yml).

<!-- slide light | eyebrow: 12 - Lab | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Lab: the same exploration as a bundle

You will deploy a tiny job that explores the sample table and saves a summary table in your own schema.

```
lab/
  databricks.yml            # variables: catalog, schema; targets: dev, prod
  resources/explore_job.yml # a job with one notebook task, no cluster
  src/explore_trips.py      # notebook source file
```

- Same commands as module 09: `validate`, `deploy`, `run`, `destroy`, always with `--profile <your-profile>`.
- Notebook parameters arrive as widgets (`base_parameters` in the job).

<div class="joke" markdown="1">
Angel rule: try the sample data before you open the gates.
</div>

Note: Open lab/README.md for the numbered steps. Learners without CLI access can do steps 1 to 6 by hand in the workspace and skip the bundle.

<!-- slide light | eyebrow: 13 - Pitfalls | src: https://docs.databricks.com/aws/en/compute/serverless/limitations, https://docs.databricks.com/aws/en/getting-started/concepts, https://docs.databricks.com/aws/en/compute/serverless/ -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🍕 Old code, new compute
RDDs, Scala, R, `Trigger.ProcessingTime`, relative paths and DBFS access can fail on serverless.
</div>
<div class="card" markdown="1">
#### 📦 Data on DBFS
DBFS root and mounts are deprecated. Use Unity Catalog tables and volumes.
</div>
<div class="card" markdown="1">
#### 💸 Surprise bill
Serverless usage shows in `system.billing.usage`, with up to 24 hours delay. Benchmark a real workload first.
</div>
</div>

<div class="callout warn" markdown="1">
No Spark UI on serverless: learn the query profile early.
</div>

<div class="joke" markdown="1">
Sara's rule now: test on a small sample before releasing it to the whole kingdom.
</div>

Note: The cost advice is from the serverless FAQ: run and benchmark a representative workload, then analyze the billing system table. System tables are module 12, cost control module 13.

<!-- slide light | eyebrow: 14 - Free Edition | src: https://docs.databricks.com/aws/en/getting-started/free-edition, https://docs.databricks.com/aws/en/getting-started/free-edition-limitations -->
## Can I do this on Free Edition?

- Free Edition is "a serverless-only, quota-limited environment". Custom compute configurations are not supported.
- One SQL warehouse, 2X-Small. Max 5 concurrent job tasks per account.
- R and Scala are not supported.
- Over quota: compute is unavailable for the rest of the day; your data is not deleted.
- The docs say you can use the SQL editor or notebooks to query datasets.
- **Not stated in the docs:** whether the CLI and bundles work, and whether the `samples` catalog is present. Test it.

Note: We mark this module as partial for that reason. If the sample table is missing in your Free Edition workspace, create a tiny table yourself with INSERT or CREATE TABLE AS SELECT and run the same exploration on it.

<!-- slide light | eyebrow: 15 - Recap | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/compute/ -->
## Recap

- Account holds workspaces and metastores; you work in a workspace; data is `catalog.schema.object`.
- **Control plane** = Databricks-managed services. **Compute plane** = serverless (in Databricks' account) or classic (in yours).
- Three compute families: serverless, classic, SQL warehouse. Default to serverless; know the limits.
- Notebooks for exploring, Git for versioning, jobs plus bundles for running.

Note: Ask each learner to say the control plane / compute plane sentence out loud in their own words.

<!-- slide dark | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/compute/serverless/limitations -->
## Mini quiz

1. Where does serverless compute run: the Databricks account or your cloud account?
2. Name two limits of serverless compute.
3. Which access mode does Databricks recommend for classic compute?
4. Where should a table live: workspace files or Unity Catalog?

Note: Answers: 1 the Databricks account (serverless compute plane). 2 for example the Spark UI, RDD APIs, R, Scala in notebooks. 3 standard, unless a needed feature is not supported. 4 Unity Catalog. Full quiz with five questions is in the theory page.
<!-- slide dark | eyebrow: 18 - Badge | src: https://docs.databricks.com/aws/en/getting-started/overview, https://docs.databricks.com/aws/en/compute/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Platform Navigator
- You can explain control plane vs compute plane in your own words.
- You can choose between serverless, classic compute and a SQL warehouse, and name the limits.
- You can explore a sample dataset with SQL and run the same thing as a bundle job.
- Next: the lab, the theory recap, then module 02 (Unity Catalog).
</div>

Note: Sara's manager now gets a real answer. Point learners to the lab README and the theory page.
