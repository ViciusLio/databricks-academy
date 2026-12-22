# Theory recap: Lakeflow Jobs

Official pages: [Lakeflow Jobs](https://docs.databricks.com/aws/en/jobs/) · [tasks](https://docs.databricks.com/aws/en/jobs/configure-task) · [control flow](https://docs.databricks.com/aws/en/jobs/control-flow). Checked 2026-12-22; the docs change often, so re-open a page before quoting a limit.

## Key concepts

- **Job, task, trigger.** A job is the primary resource for coordinating, scheduling and running operations; a task is a unit of work in it; a trigger starts a run. Tasks and dependencies form a DAG. [source](https://docs.databricks.com/aws/en/jobs/)
- **Task types** include notebook, Python script, Python wheel, SQL, pipeline, dbt, JAR, Run Job, If/else and For each (some are Beta or Public Preview). [source](https://docs.databricks.com/aws/en/jobs/configure-task)
- **Run if** has six rules: All succeeded (default), At least one succeeded, None failed, All done, At least one failed, All failed. In a bundle the values are `ALL_SUCCESS`, `AT_LEAST_ONE_SUCCESS`, `NONE_FAILED`, `ALL_DONE`, `AT_LEAST_ONE_FAILED`, `ALL_FAILED`. [UI names](https://docs.databricks.com/aws/en/jobs/control-flow), [bundle keys](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **If/else** (`condition_task`) compares two values with `EQUAL_TO`, `NOT_EQUAL`, `GREATER_THAN`, `GREATER_THAN_OR_EQUAL`, `LESS_THAN`, `LESS_THAN_OR_EQUAL`; dependents pick a branch with `outcome: "true"` or `"false"`. A condition task does not support retries or notifications. [source](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
- **For each** runs a nested task once per input (JSON array, task value reference or job parameter). `{{input}}` is the current item. Default concurrency is 1 on the For each page, while the bundle task-types page says that if not set all iterations may run in parallel: set it explicitly; no nested For each; downstream tasks depend on the For each task. [source](https://docs.databricks.com/aws/en/jobs/for-each)
- **Parameters.** Job parameter keys may contain only `_ - .` or alphanumerics; if a job parameter and a task parameter share a key, the job parameter wins. They can be overridden for a manual run, a trigger and a repair. [source](https://docs.databricks.com/aws/en/jobs/job-parameters)
- **Dynamic value references** include `{{job.id}}`, `{{job.run_id}}`, `{{job.parameters.<name>}}`, `{{job.start_time.iso_date}}`, `{{job.trigger.type}}`, `{{tasks.<task_name>.values.<value_name>}}`. Unknown syntax in double braces is treated as literal text without an error. [source](https://docs.databricks.com/aws/en/jobs/dynamic-value-references)
- **Task values** are set with `dbutils.jobs.taskValues.set` and must be JSON under 48 KiB. [source](https://docs.databricks.com/aws/en/jobs/task-values)
- **Triggers:** scheduled, table update, file arrival, continuous, manual; model update and job completion are Beta. A job can have up to five triggers; a continuous trigger cannot be combined with others; by default one run is active at a time. [source](https://docs.databricks.com/aws/en/jobs/triggers)
- **Repair run** re-runs unsuccessful tasks and their dependents with current settings; the task graph must match the original; single For each iterations cannot be repaired; the job needs two or more tasks. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- **Notifications:** events start, success, failure, duration and streaming backlog thresholds; email or system destinations (Slack, Microsoft Teams, PagerDuty, webhooks), up to three system destinations per event type; job-level notifications are not sent for retried failures. [source](https://docs.databricks.com/aws/en/jobs/notifications)
- **Serverless:** supported task types are notebook, Python script, dbt, Python wheel and JAR; needs Unity Catalog and standard access mode; the docs recommend an explicit environment version. [source](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)
- **Limits on the Jobs page:** 2000 concurrent task runs per workspace, 12000 saved jobs, 1000 tasks per job. [source](https://docs.databricks.com/aws/en/jobs/)

## Best practices

1. **Make tasks idempotent.** Jobs does not do it for you; rerunning a task that wrote partly can duplicate data. Use overwrite or merge. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
2. **Keep tasks small.** Repair and retry work per task, so a smaller task means a cheaper rerun. (Design advice, follows from the repair behavior above.)
3. **Put an alert branch in the graph** with `run_if: AT_LEAST_ONE_FAILED`, and add job notifications. [source](https://docs.databricks.com/aws/en/jobs/control-flow)
4. **Use task-level notifications** if you need to hear about every failed attempt of a retried task. [source](https://docs.databricks.com/aws/en/jobs/notifications)
5. **Prefer serverless** where the task type is supported; the docs recommend it for all job tasks. Pin the environment version. [source](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)
6. **Run production as a service principal**, not a person. [source](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
7. **Define the job in a bundle**, with variables for catalog and schema and a target per environment; development mode pauses schedules and triggers. [source](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
8. **Read parameters from the run, not from code.** Use job parameters for run-time values and bundle variables for deploy-time values. [source](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)

## Common pitfalls

- Append writes plus retry or repair give duplicates. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- Changing tasks or dependencies before a repair: not allowed, the graph must match. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
- A For each fails if the upstream task that supplies its input is disabled. [source](https://docs.databricks.com/aws/en/jobs/for-each)
- Large For each inputs: 5,000 characters in the UI, 48 KB through task values, 10,000 for job parameters. [source](https://docs.databricks.com/aws/en/jobs/for-each)
- Overlapping runs: only one active run by default; with queueing off, runs from most trigger types are skipped over the limit. [source](https://docs.databricks.com/aws/en/jobs/triggers)
- Free Edition: serverless only, max 5 concurrent job tasks. Whether CLI and bundles work there is not stated in the docs (UNVERIFIED): test first. [source](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)
- Retry numbers: the pages do not give a recommended number of retries. `max_retries` and `min_retry_interval_millis` (milliseconds) are listed on the bundle task-types page; `max_retries` is not retried on classic compute if not set. [source](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)

## Quiz (5 questions, answers at the bottom)

1. Which Run if rule starts a task even if some upstream tasks failed, as long as all are finished?
2. A job has one task and it failed. Can you use Repair run?
3. You added `--fail-region west` for a test and removed it. What must be true before Repair run works?
4. Why does `summarize_region` use overwrite and not append?
5. A For each has `concurrency` not set. How many iterations run at once?

**Answers**
1. All done. [source](https://docs.databricks.com/aws/en/jobs/control-flow)
2. No. Repair needs two or more tasks; trigger the job again with Run now. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
3. The task graph (tasks and dependencies) must match the original run. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
4. So reruns (retry or repair) do not duplicate rows. [source](https://docs.databricks.com/aws/en/jobs/repair-job-failures)
5. The For each page says one (the default); the bundle page words it differently, so set `concurrency` explicitly. [source](https://docs.databricks.com/aws/en/jobs/for-each)

## Official sources

- https://docs.databricks.com/aws/en/jobs/
- https://docs.databricks.com/aws/en/jobs/configure-task
- https://docs.databricks.com/aws/en/jobs/control-flow
- https://docs.databricks.com/aws/en/jobs/for-each
- https://docs.databricks.com/aws/en/jobs/task-values
- https://docs.databricks.com/aws/en/jobs/job-parameters
- https://docs.databricks.com/aws/en/jobs/dynamic-value-references
- https://docs.databricks.com/aws/en/jobs/triggers
- https://docs.databricks.com/aws/en/jobs/repair-job-failures
- https://docs.databricks.com/aws/en/jobs/notifications
- https://docs.databricks.com/aws/en/jobs/run-serverless-jobs
- https://docs.databricks.com/aws/en/dev-tools/bundles/resources
- https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types
