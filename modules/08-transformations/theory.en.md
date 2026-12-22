# Theory recap: Transformations & testing

How to structure SQL and PySpark transformation code so that it can be tested, deployed by a bundle and run in dev and prod. Every claim links to the official page it comes from. Checked 2026-12-22. Draft: not yet reviewed by a second person.

## Key concepts

- **Logic outside notebooks.** Databricks says not to treat notebooks as the primary container for business logic: put Python logic in importable `.py` modules (for example `src/`), keep SQL in `.sql` files (for example `src/sql/`) and use notebooks as a thin layer for orchestration and visualization. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Incremental migration.** For a notebook-heavy project, extract one reusable module or SQL file at a time and bring it under the same bundle deployment and testing workflow. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Testable functions.** A function should return a single predictable outcome of a single data type (for example true/false for a check, or a non-negative whole number for a count). [Unit testing for notebooks](https://docs.databricks.com/aws/en/notebooks/testing)
- **Where to keep functions.** For Python and R, Databricks recommends storing functions and their unit tests outside notebooks. For SQL notebooks, store functions as SQL user-defined functions in your schemas. [Unit testing for notebooks](https://docs.databricks.com/aws/en/notebooks/testing)
- **Three testing layers.** Unit tests (business logic in `src/`, pytest, on every pull request, failures block merges); bundle validation (`bundle validate` locally, deploy to a non-production workspace in CI); integration tests in staging (end-to-end jobs with completion checks and critical data-quality assertions such as row count or schema). "All tests pass on main and in staging" gates production. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Pytest discovery.** Files `test_*.py` or `*_test.py`; `test`-prefixed functions, or methods in `Test`-prefixed classes. The workspace shows a Tests pane and inline run buttons. [Python unit tests in the workspace](https://docs.databricks.com/aws/en/files/python-unit-tests)
- **Project shape.** The `default-python` template creates `databricks.yml`, a job resource, `src/`, `tests/` and a README, with whl build settings; `uv` is required to run tests and install dependencies from an IDE. [Build a Python wheel with bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel)
- **Wheel job.** The `python_wheel_task` needs an `entry_point`; a serverless job can list `../dist/*.whl` under an environment's `dependencies`. [Job task types](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **dbt.** dbt turns select statements into tables and views, compiles them to SQL and runs them on Databricks. It does only the transform step ("transform after load"); it does not extract or load. The docs say the dbt CLI is free to use and open source. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
- **dbt in a bundle.** The `dbt-sql` template uses dbt-core for local development and bundles for deployment, with a job that has a dbt task and dbt profiles for deployed jobs. [Bundle templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates) A bundle `dbt_task` takes `commands` (required, up to 10), `project_directory`, `profiles_directory`, `warehouse_id`, `catalog`, `schema`, `source`. [Job task types](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **Performance.** Recommendations for most workloads: liquid clustering, Unity Catalog managed tables, Photon-enabled compute, deletion vectors (must be enabled explicitly on Delta tables), a recent Databricks Runtime. Adaptive query execution, disk caching, dynamic file pruning and predictive optimization are automatic; the cost-based optimizer needs current statistics. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)

## Best practices

- Keep logic in `src/` modules and SQL files; keep notebooks thin. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Run unit tests on every pull request so failures block merges. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Add `bundle validate` and an integration check after deploy, not only unit tests. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- For pipelines, test with small representative datasets that include records with errors, and use development mode before touching production tables. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Use a personal schema per developer in non-production, for example `dev_${user_name}`. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Do not commit build artifacts such as `.whl` or `.jar`, tokens or credentials, or files with PII. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Treat table and column comments as code: keep them in `.sql` files next to the bundle and deploy them with a job. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Pin the `dbt-databricks` version of dbt tasks so development and production use the same one. [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
- Authenticate dbt with OAuth; do not put secrets in `profiles.yml`. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
- Prefer built-in higher order functions to user-defined functions. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)
- When a query is slow, use the Spark UI to find the bottleneck before changing configuration. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)
- Prefer small, focused bundles; use serverless compute; use service principals for non-development automation. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)

## Tools and connectors

| Tool | Use | Source |
|---|---|---|
| pytest | unit tests for Python | [notebooks testing](https://docs.databricks.com/aws/en/notebooks/testing) |
| Databricks Connect + `DatabricksSession` | Spark session for tests from your IDE (as in the `default-python` template's `conftest.py`) | [template](https://github.com/databricks/cli/tree/main/libs/template/templates/default) |
| Workspace Tests pane | discover and run pytest tests in the workspace | [workspace tests](https://docs.databricks.com/aws/en/files/python-unit-tests) |
| GitHub Actions | run tests when code changes | [notebooks testing](https://docs.databricks.com/aws/en/notebooks/testing) |
| `dbt-databricks` adapter | run dbt on Databricks | [dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt) |
| dbt task (Lakeflow Jobs) | run dbt projects as a job task | [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt) |
| `databricks bundle init dbt-sql` | starter project with dbt and a job | [templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates) |

## Common pitfalls

- **Logic stays in a giant notebook**, so nothing can be imported or tested. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **Only unit tests.** Broken resource mapping or wrong data is caught by validate and integration checks. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- **dbt version drift.** The docs recommend pinning. Note the docs disagree on the minimum: the dbt Core page says 1.8.0 or greater, the dbt task page says 1.6.0 or greater; the `dbt-sql` template pins `>=1.8.0,<2.0.0`. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt), [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt), [dbt-sql template](https://github.com/databricks/cli/tree/main/libs/template/templates/dbt-sql)
- **Expecting dbt to ingest.** It assumes the data is already loaded. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
- **dbt task permissions.** The Run As principal needs CAN USE on the SQL warehouse and the Unity Catalog privileges the models need. [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
- **Old runtimes and wheels.** The docs say a wheel on Databricks Runtime 12.2 LTS or below needs an extra `experimental: python_wheel_wrapper: true` setting. [Build a Python wheel with bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel)
- **Free Edition.** The docs say nothing about CLI, bundles or Databricks Connect there (UNVERIFIED); the documented limits (serverless only, one 2X-Small SQL warehouse) fit the lab. [Free Edition limits](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

## Quiz (5 questions, answers at the bottom)

1. According to the developer best practices, where should business logic live, and what are notebooks for?
2. Name the three testing layers and say which one runs on every pull request.
3. What does dbt do and what does it not do?
4. Your dbt job passes in dev and fails in prod after a new adapter release. Which docs recommendation was ignored?
5. A query is slow. What does the optimization page say to do before changing configuration?

**Answers**

1. In importable `.py` modules and `.sql` files; notebooks are for exploration, visualization and thin orchestration. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
2. Unit tests (every pull request), bundle validation, integration tests in staging. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
3. It turns select statements into tables and views and runs the compiled SQL; it only transforms, it does not extract or load. [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt)
4. Pin the `dbt-databricks` version for the task. [dbt task](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
5. Use the Spark UI to find the bottleneck. [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)

## Official sources

- [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- [Unit testing for notebooks](https://docs.databricks.com/aws/en/notebooks/testing)
- [Python unit tests in the workspace](https://docs.databricks.com/aws/en/files/python-unit-tests)
- [Build a Python wheel file using bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/python-wheel)
- [Bundle templates](https://docs.databricks.com/aws/en/dev-tools/bundles/templates) and the [dbt-sql template](https://github.com/databricks/cli/tree/main/libs/template/templates/dbt-sql)
- [Add tasks to jobs in bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- [Connect to dbt Core](https://docs.databricks.com/aws/en/partners/prep/dbt) and [dbt task for jobs](https://docs.databricks.com/aws/en/jobs/tasks/dbt)
- [Optimization recommendations](https://docs.databricks.com/aws/en/optimizations/)
