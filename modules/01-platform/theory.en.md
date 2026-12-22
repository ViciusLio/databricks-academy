# Theory recap: Platform & Lakehouse

How Databricks is laid out, where your code runs, which compute to pick, and how a data engineer works day to day.
Every claim links to the official page it comes from. Docs read: the AWS flavour of docs.databricks.com, checked 2026-12-22. Independent review 2026-12-22: see REVIEW.md. Azure and GCP pages were not checked and may differ.

## Key concepts

- **Lakehouse.** A data management system that "combines the benefits of data lakes and data warehouses". Databricks is built on Apache Spark, with compute decoupled from storage, plus two key technologies: Delta Lake (ACID transactions, schema enforcement) and Unity Catalog (governance for data and AI). [What is a data lakehouse?](https://docs.databricks.com/aws/en/lakehouse/)
- **Account.** The top-level construct. At account level you manage identity and access, workspaces, Unity Catalog metastores and usage (billing, compliance, policies). An account can contain multiple workspaces and metastores. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Workspace.** The collaboration environment where users run ingestion, interactive exploration, scheduled jobs and ML training. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Metastore and namespace.** A metastore can be linked to several workspaces in the same region, so each sees the same data; data is organized as `<catalog>.<schema>.<object>`. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Control plane.** Backend services that Databricks manages in the Databricks account, including the web application. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Compute plane.** Where data is processed. Serverless compute runs in a serverless compute plane in the Databricks account; classic compute runs in the classic compute plane, in your cloud account. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Workspace storage.** Two categories: workspace file system data (notebooks, queries and dashboards, alerts, repos, libraries, small files) and workspace system data (query results, job run results, notebook revisions, cluster logs). Both are separate from your Unity Catalog tables and volumes. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Volumes and DBFS.** Volumes organize and govern access to non-tabular data. Storing data in the DBFS root or DBFS mounts is a deprecated pattern. [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- **Compute families.** Serverless compute, classic compute (standard and dedicated access modes, instance pools) and SQL warehouses (serverless or classic). [Compute](https://docs.databricks.com/aws/en/compute/)
- **Clusters.** An all-purpose cluster is created by you and can be restarted; a job cluster is created by the job scheduler and ends with the job. [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- **Serverless compute.** Databricks allocates and manages the resources, nothing is provisioned in your cloud account; it is available by default in most workspaces, and Unity Catalog enabled workspaces have access. It is versionless: workloads always run on the latest runtime. [Connect to serverless compute](https://docs.databricks.com/aws/en/compute/serverless/)
- **Serverless limits (selection).** R not supported; Spark Connect APIs only (no RDD APIs); no Scala or R in notebooks; Spark UI and Spark logs not available; ANSI mode on by default; default session time zone UTC; only `Trigger.AvailableNow()` (and the deprecated `Trigger.Once()`) among streaming triggers; limited DBFS access. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Classic access modes.** Standard (multi-user, isolated by Lakeguard) and Dedicated (single user or group). Databricks recommends standard unless a required feature is not supported. [Classic compute](https://docs.databricks.com/aws/en/compute/use-compute), [Compute configuration](https://docs.databricks.com/aws/en/compute/configure)
- **SQL warehouse types.** Serverless, pro and classic. Serverless starts "typically between 2 and 6 seconds"; pro and classic "typically about 4 minutes". Pro and classic compute layers live in your cloud account. [SQL warehouse types](https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types)
- **Serverless jobs.** Supported for notebook, Python script, dbt, Python wheel and JAR tasks; Databricks recommends serverless for all job tasks. Performance-optimized mode is the default; standard mode tolerates a typical startup of 4 to 6 minutes and uses fewer DBUs. [Serverless jobs](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)
- **Notebooks.** Real-time coauthoring in multiple languages, automatic versioning, built-in visualizations. [Notebooks](https://docs.databricks.com/aws/en/notebooks/)
- **Notebook source files.** A `.py`, `.r`, `.scala` or `.sql` file is a notebook if its first line is a comment containing `Databricks notebook source`; `COMMAND ----------` comment lines define cells. [Import and export notebooks](https://docs.databricks.com/aws/en/notebooks/notebook-export-import)
- **Git folders.** A visual Git client and API inside the workspace for notebooks and files; formerly called Repos. [Git folders](https://docs.databricks.com/aws/en/repos/), [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- **Sample data.** Unity Catalog provides the `samples` catalog with schemas `databricks`, `nyctaxi`, `tpcds_sf1`, `tpch` and `wanderbricks`; `SELECT * FROM samples.nyctaxi.trips LIMIT 10` is the docs example. [Sample datasets](https://docs.databricks.com/aws/en/discover/databricks-datasets)
- **Bundles on serverless.** Bundles can define jobs on serverless compute: for a notebook task omit the cluster; for Python script, wheel and dbt tasks `environment_key` is required. [Resource examples](https://docs.databricks.com/aws/en/dev-tools/bundles/resource-examples)

## Best practices

- Start new work on serverless; move to classic or a pro warehouse only for a reason you can name (an unsupported feature, custom networking). Databricks recommends serverless for all job tasks. [Serverless jobs](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs), [SQL warehouse types](https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types)
- Read the limitations page before moving existing notebooks to serverless. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- Keep data in Unity Catalog tables and volumes, not in DBFS root or mounts. [Databricks components](https://docs.databricks.com/aws/en/getting-started/concepts)
- Estimate serverless cost by running a representative workload and analyzing `system.billing.usage`; usage can show up to 24 hours late. [Serverless FAQ](https://docs.databricks.com/aws/en/compute/serverless/)
- Install job libraries with environments rather than ad hoc. [Serverless FAQ](https://docs.databricks.com/aws/en/compute/serverless/)
- Use Git (Git folders or your own repo) and bundles for anything beyond exploration: the docs call bundles the recommended approach to CI/CD. [CI/CD on Databricks](https://docs.databricks.com/aws/en/dev-tools/ci-cd/)
- Use absolute paths on serverless: the working directory of notebooks and job tasks is not guaranteed. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- Sample data only in public repos and demos; never client data. (Academy rule, see `docs/VERIFICATION.md`.)

## Pitfalls

- **Classic habits on serverless.** RDDs, `Trigger.ProcessingTime`, Scala/R notebooks, relative file paths and global temporary views do not work or are limited. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Looking for the Spark UI.** It is not available on serverless; use the query profile. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **ANSI surprises.** Invalid casts and overflow raise errors instead of returning NULL. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- **Deleting classic workspace storage.** Do not delete or modify it: the workspace cannot be recovered. [High-level architecture](https://docs.databricks.com/aws/en/getting-started/overview)
- **Billing records you did not expect.** Data quality monitoring and predictive optimization run on serverless infrastructure and bill under the serverless jobs SKU. [Serverless FAQ](https://docs.databricks.com/aws/en/compute/serverless/)
- **Free Edition assumptions.** Serverless only, one 2X-Small SQL warehouse, 5 concurrent job tasks, no R or Scala. The docs do not say whether the CLI, bundles or the `samples` catalog are available: test before you promise. [Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz

1. Which plane holds the Databricks web application, and in whose account is it?
2. Where does classic compute run, and where does serverless compute run?
3. Name three limits of serverless compute.
4. Which classic access mode does Databricks recommend, and when would you pick the other?
5. Where should your tables live: workspace files, DBFS root or Unity Catalog?

### Answers

1. The control plane, in the Databricks account. [Architecture](https://docs.databricks.com/aws/en/getting-started/overview)
2. Classic compute runs in the classic compute plane in your cloud account; serverless runs in the serverless compute plane in the Databricks account. [Architecture](https://docs.databricks.com/aws/en/getting-started/overview)
3. For example: no R, no Scala/R in notebooks, no RDD APIs, no Spark UI, only `Trigger.AvailableNow()` for streaming triggers (choose three). [Limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
4. Standard, unless a feature you need is not supported. Dedicated is for a single user or group; with Auto, a machine learning runtime or GPU instance also resolves to Dedicated. [Compute configuration](https://docs.databricks.com/aws/en/compute/configure)
5. Unity Catalog. Workspace files hold assets such as notebooks, and DBFS root and mounts are a deprecated pattern. [Architecture](https://docs.databricks.com/aws/en/getting-started/overview), [Components](https://docs.databricks.com/aws/en/getting-started/concepts)

## Not verified / left out

- Whether the CLI, bundles and the `samples` catalog work on Free Edition: the docs are silent.
- Prices and DBU rates: never quoted, see the [pricing page](https://www.databricks.com/product/pricing).
- Azure and GCP differences were not checked.
