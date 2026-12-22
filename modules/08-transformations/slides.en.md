<!-- slide title | eyebrow: 08 - Build -->
# Transformations & <span class="accent">testing</span>

How to change one line of code without a 3 a.m. alert.

Note: About 55 minutes. Everything uses synthetic data and an explicit profile placeholder. We use the module 09 lab layout (databricks.yml, resources, src, targets dev and prod). Facts come from the live docs, checked 2026-12-22; anything the docs do not say is flagged as UNVERIFIED in sources.yml.

<!-- slide dark | eyebrow: Purgatory - Canto 3 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_XXVII -->
<p class="canto-verse">Poscia "Più non si va, se pria non morde,<br>anime sante, il foco: intrate in esso,</p>

<small>Dante, Purgatorio XXVII, 10-11</small>

**Remake:** In prod non va chi il test non ha provato;<br>se il fuoco morde, il merge non procede,<br>e vi arriva soltanto il collaudato.

<small>*Gloss (ours): Nobody goes to prod whose test has not proved it; if the fire bites, the merge does not proceed, and only the tested code gets there.*</small>

Albedo, the whitening: transformations and testing.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/developers/best-practices -->
## Sara's mission: the notebook nobody dares to open

<p class="mission">DataDevilAngel's revenue notebook has 600 cells. It was written by Gigi, the ancient script nobody dares touch. Sara has to fix one join without breaking three reports.</p>

<div class="joke" markdown="1">
Gigi has survived four reorganizations and one office move. Nobody knows how.
</div>

Note: Sara and Gigi are fictional. Ask who has a notebook like this. The docs say plainly: do not treat notebooks as the primary container for business logic; use them for exploration and visualization. The module makes that sentence practical.

<!-- slide light | eyebrow: 02 - Concept | src: https://docs.databricks.com/aws/en/developers/best-practices -->
## Logic in modules, not in notebooks

The developer best practices page says:

- Put core Python logic in importable `.py` modules (for example in `src/`) and call them from notebooks.
- Keep SQL queries in `.sql` files (for example in `src/sql/`) and reference them from jobs and pipelines.
- Notebooks stay thin: orchestration and visualization.
- Migrating a notebook-heavy project? Extract one module or SQL file at a time.

<div class="joke" markdown="1">
Cell 212 has never been tested. Cell 212 is very proud of it.
</div>

<div class="callout tip" markdown="1">
Why it matters: code in a module can be imported, tested and reused. Code in cell 212 cannot.
</div>

Note: This is the single most important idea of the module. Incremental migration is the docs' advice too: one reusable module or SQL file at a time, brought under the same deployment and testing workflow with a bundle.

<!-- slide light | eyebrow: 03 - Structure | src: https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel, https://github.com/databricks/cli/tree/main/libs/template/templates/default -->
## A project that can be tested

```
lab/
  databricks.yml          # bundle: variables, targets dev/prod, whl build
  pyproject.toml          # package + dev dependencies (pytest)
  resources/
    orders_tx.job.yml     # job with two tasks: transform, check
  src/orders_tx/          # the code: importable, no notebook
    data.py               # pure Python: synthetic rows
    transforms.py         # DataFrame in, DataFrame out
    main.py               # entry points of the wheel
  tests/
    conftest.py           # pytest fixtures
    test_*.py
```

The `default-python` template has the same idea: `src/`, `resources/`, `tests/` and a wheel built from `pyproject.toml` (it requires `uv`).

Note: The Python wheel docs page lists databricks.yml, resources/sample_job.job.yml, src/, tests/ and README as the interesting files of the default-python template, and says uv is required to run tests and install dependencies from an IDE. Our lab is a smaller version of the same shape.

<!-- slide light | eyebrow: 04 - Write it testable | src: https://docs.databricks.com/aws/en/notebooks/testing -->
## Small functions with one clear answer

The docs' advice for testable functions: each returns a single predictable outcome of a single data type.

```python
# src/orders_tx/transforms.py
def clean_orders(df: DataFrame) -> DataFrame:
    return (
        df.withColumn("product", F.lower(F.trim("product")))
        .filter(F.col("amount").isNotNull() & (F.col("amount") > 0))
        .dropDuplicates(["order_id"])
    )
```

- Input and output are DataFrames. No reading or writing inside.
- No global state. The Spark session is a parameter or a fixture, not a hidden global.
- Reading and writing live in `main.py`, the thin outer layer.

Note: The notebooks testing page uses the example "return true or false" for a check, "a non-negative whole number" for a count. Our function applies the same spirit: one input shape, one output shape. The "no global state" and "no I/O inside" lines are our design choice for testability, not a docs statement; say so if asked.

<!-- slide light | eyebrow: 05 - SQL | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/optimizations/ -->
## SQL: same rules, different files

- Queries in `.sql` files in the repo, referenced by jobs and pipelines.
- For SQL notebooks, the docs recommend storing functions as **SQL user-defined functions** in your schemas, and testing them from SQL.
- Table and column comments are part of the code: keep them in `.sql` files next to the bundle and deploy them with a job.
- Prefer built-in higher order functions to user-defined functions: the docs say they perform better.

Note: Three separate docs statements, all linked. The comments-as-code idea comes from the developer best practices page: comments should say what a row represents, units, valid values, not repeat the column name. Do not promise SQL unit-test tooling beyond SQL UDF tests: that is what the docs describe.

<!-- slide light | eyebrow: 06 - Test layers | src: https://docs.databricks.com/aws/en/developers/best-practices -->
## Three layers of tests

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 1. Unit
Business logic in `src/` covered by pytest. Runs on every pull request; failures block the merge.
</div>
<div class="card" markdown="1">
#### 2. Bundle validation
`bundle validate` locally. In CI, deploy to a non-production workspace to catch YAML and resource mapping problems.
</div>
<div class="card" markdown="1">
#### 3. Integration
After deploy to staging: run end-to-end jobs with completion checks and critical assertions such as row counts or schema.
</div>
</div>

The docs' gate for promoting to production: all tests pass on the main branch and in staging.

Note: This is the docs' own "three layers" list. For pipelines the docs add: test against small representative datasets that include records with errors, and use development mode before touching production tables.

<!-- slide light | eyebrow: 07 - Unit tests | src: https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/files/python-unit-tests -->
## pytest in two flavours

Pure Python, no Spark needed (fast, runs anywhere):

```python
def test_deterministic():
    assert make_orders(50, seed=1) == make_orders(50, seed=1)
```

With Spark (a fixture gives you a session):

```python
def test_clean_orders_drops_bad_rows(spark):
    df = spark.createDataFrame([(1, "c1", "  MUG ", 10.0, d), (2, "c2", "pen", None, d)], SCHEMA)
    out = clean_orders(df).collect()
    assert [(r.order_id, r.product) for r in out] == [(1, "mug")]
```

pytest finds files named `test_*.py` or `*_test.py` and functions starting with `test_`.

<div class="joke" markdown="1">
A test that can never fail is just a decoration.
</div>

Note: pytest is the framework the docs use for Python. The naming rule is on the workspace Python unit tests page. Push as much logic as you can into the pure Python layer: those tests run in milliseconds.

<!-- slide light | eyebrow: 08 - Where tests run | src: https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/files/python-unit-tests, https://github.com/databricks/cli/tree/main/libs/template/templates/default -->
## Three places to run them

- **Locally**: the `default-python` template's `conftest.py` creates the Spark session with Databricks Connect (`DatabricksSession`) and falls back to serverless compute.
- **In the workspace**: a Tests pane and inline run buttons discover pytest tests. In a bundle or Git folder space with attached compute, discovery covers the whole folder.
- **In CI**: the notebooks testing page says you can use a CI/CD system such as GitHub Actions to run unit tests when code changes (module 11).

<div class="callout tip" markdown="1">
Docs detail: the notebooks testing page also shows running pytest from inside a notebook with `pytest.main(...)`. Handy for a quick check, not a replacement for CI.
</div>

Note: The conftest behaviour is read from the CLI repository template, not from a docs page: say that. We did not run Databricks Connect in this lab's authoring environment, so the Spark tests are marked as not executed in sources.yml.

<!-- slide light | eyebrow: 09 - Integration check | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## An integration check is just another task

```yaml
tasks:
  - task_key: transform
    python_wheel_task:
      package_name: orders_tx
      entry_point: transform
  - task_key: check
    depends_on: [{task_key: transform}]
    python_wheel_task:
      package_name: orders_tx
      entry_point: check
```

`check` reads the real tables and asserts: expected columns, no bad amounts, no duplicate ids, totals agree. If it raises, the run fails and the job tells you.

Note: The docs' integration layer: end-to-end jobs with completion checks and critical data-quality assertions such as row-count or schema expectations. A python_wheel_task has a required entry_point; the wheel declares `transform` and `check` as scripts in pyproject.toml. For pipelines, expectations (module 05) play this role inside the pipeline.

<!-- slide dark | eyebrow: 10 - Live | src: https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel, https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Live: from tests to a deployed job

<div class="flow" markdown="1">
<span class="step">pytest</span><span class="arrow">→</span><span class="step">validate</span><span class="arrow">→</span><span class="step">deploy (builds whl)</span><span class="arrow">→</span><span class="step gold">run: transform, check</span>
</div>

<div class="terminal" markdown="1">
$ uv run pytest

*all tests passed*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle validate -t dev --profile <your-profile>

*Validation OK!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run orders_tx -t dev --profile <your-profile>

*transform, then check: check OK*
</div>
{: .fragment }

Note: Walk the lab README. `deploy` builds the wheel because databricks.yml has an `artifacts` entry (the same build line the default-python template uses). The lab README has the full numbered steps and expected output; those outputs are written from the docs and config, not pasted from a real run.

<!-- slide light | eyebrow: 11 - dbt | src: https://docs.databricks.com/aws/en/partners/prep/dbt -->
## dbt on Databricks: what it is

- dbt turns `select` statements into tables and views, compiles to SQL and runs it on Databricks.
- It does **only the transform step**: it does not extract or load, it assumes your data is already there.
- dbt Core runs from the command line in your IDE; the docs say the dbt CLI is free to use and open source.
- Install the `dbt-databricks` adapter in a virtual environment; the docs recommend version 1.8.0 or greater on that page.
- Authenticate with OAuth (recommended); do not put secrets in `profiles.yml`.

<div class="callout tip" markdown="1">
Good fit: a SQL-first team, models that are mostly select statements, version control, docs and tests around them.
</div>

Note: Everything on this slide is on the "Connect to dbt Core" page. "Good fit" is our reading of the docs' description (collaboration, version control, documentation, modularity), not a claim in the docs. Version note: the jobs dbt task page says dbt-databricks 1.6.0 or greater, this page says 1.8.0 or greater; the dbt-sql template pins >=1.8.0,<2.0.0. Use the template value. Also mention dbt Cloud exists.

<!-- slide light | eyebrow: 12 - dbt + bundles | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types, https://docs.databricks.com/aws/en/jobs/tasks/dbt -->
## dbt deployed by a bundle

```
databricks bundle init dbt-sql --profile <your-profile>
```

The `dbt-sql` template: dbt-core for local development, bundles for deployment, a job with a **dbt task**, and dbt profiles for deployed jobs.

```yaml
dbt_task:
  project_directory: ../
  profiles_directory: dbt_profiles/
  commands:
    - 'dbt deps --target=${bundle.target}'
    - 'dbt seed --target=${bundle.target}'
    - 'dbt run --target=${bundle.target}'
```

- The task needs a SQL warehouse and `CAN USE` for the Run As principal.
- Pin the `dbt-databricks` version so dev and prod match.

Note: The template and its job file were read from the CLI repository (templates/dbt-sql). Commands shown are the ones in the template (deps, seed, run; the template also adds a dev_schema variable for personal schemas). The dbt task accepts up to 10 commands. Pinning and CAN USE are on the jobs dbt task page. Not run in this module's lab: it needs a SQL warehouse and a profile.

<!-- slide light | eyebrow: 13 - Performance | src: https://docs.databricks.com/aws/en/optimizations/ -->
## Performance basics: measure, then tune

Most of the work is already done for you: adaptive query execution, disk caching, dynamic file pruning, predictive optimization are on by default.

What the docs recommend for most workloads:

- Liquid clustering for table layout.
- Unity Catalog managed tables.
- Photon-enabled compute, deletion vectors, a recent Databricks Runtime.
- Keep table statistics current: the cost-based optimizer uses them.

Slow query? Open the **Spark UI** to find the bottleneck before changing any configuration.

Note: All from the optimization recommendations page (last updated Dec 16, 2026). Some items depend on compute: deletion vectors must be enabled explicitly for Delta tables; Photon is needed for some features. Module 03 covers table layout. Do not quote numbers: the docs give none.

<!-- slide light | eyebrow: 14 - Where Sara got burned | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/notebooks/testing, https://docs.databricks.com/aws/en/jobs/tasks/dbt -->
## Pitfalls: where Sara got burned

- **Business logic in cell 212.** Move it to a module before you add one more cell.
- **Tests that need the whole platform.** Keep a pure Python layer; reserve Spark tests for DataFrame logic.
- **Only unit tests.** Good code, broken YAML or wrong table: add validate and an integration check.
- **Unpinned dbt version.** Dev and prod drift; pin `dbt-databricks`.
- **Secrets in `profiles.yml`.** Use OAuth or environment variables.
- **Committing the wheel.** The docs say do not commit build artifacts such as `.jar` or `.whl`; `.gitignore` them.
- **Shared dev schema.** Use a personal schema per developer.

<div class="joke" markdown="1">
The 3 a.m. alert always arrives on the one day nobody has the laptop.
</div>

Note: Each pitfall maps to a docs statement: logic in notebooks, testing layers, pinning on the dbt task page, no secrets in profiles.yml (dbt page), do not commit build artifacts and use personal schemas (developer best practices page).

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/developers/best-practices, https://docs.databricks.com/aws/en/partners/prep/dbt -->
## Mini quiz

1. Where does the docs say business logic should live?
2. Name the three testing layers.
3. A teammate asks dbt to also load files from cloud storage. What do you answer?
4. A query is slow. First step?

Note: Answers. 1) In importable .py modules (src/) and .sql files, not in notebooks. 2) Unit tests, bundle validation, integration tests in staging. 3) dbt does only the transform step and assumes the data is already loaded; ingest with another tool (module 04). 4) Use the Spark UI to find the bottleneck before changing configuration.

<!-- slide dark | eyebrow: 16 - Badge | src: https://docs.databricks.com/aws/en/dev-tools/bundles/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Transformation Tester
- You can structure transformation code as a small tested Python package.
- You can run unit tests and an integration check, and deploy both with a bundle.
- You can say when dbt on Databricks is a good fit, and how to measure before tuning.
- Next: the lab (`modules/08-transformations/lab`), the theory page, then module 05 (pipelines) or 11 (CI/CD).
</div>

Halo on Sara: the 3 a.m. alert slept through this one.

Note: Closing slide. Point to the lab README. Remind people to destroy the dev and prod deployments and drop the lab schemas when done. Recap in one breath: logic in modules, three test layers, bundle deploys wheel and check, dbt transforms only, measure with the Spark UI.
