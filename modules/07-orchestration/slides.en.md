<!-- slide title | eyebrow: 07 - Build -->
# Lakeflow Jobs: <span class="accent">orchestrate</span> your pipeline

From a pile of notebooks to one job with a graph, a schedule, retries and alerts, defined as a bundle.

Note: About 55 minutes. Product name: Lakeflow Jobs (the docs describe it as workflow automation for Databricks). Lab uses synthetic data and `--profile <your-profile>`.

<!-- slide dark | eyebrow: Purgatory - Canto 2 | src: https://it.wikisource.org/wiki/Divina_Commedia/Purgatorio/Canto_IV -->
<p class="canto-verse">che sempre al cominciar di sotto è grave;<br>e quant’om più va sù, e men fa male.</p>

<small>Dante, Purgatorio IV, 89-90</small>

**Remake:** Il job, la prima notte, è sempre grave;<br>ritenta il task, ripara dove cade;<br>un solo avviso, e il resto va soave.

<small>*Gloss (ours): The job, the first night, is always heavy; retry the task, repair from where it fell; one single alert, and the rest goes smoothly.*</small>

Albedo, the whitening: Lakeflow Jobs.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/jobs/ -->
## Sara's mission: the 6 a.m. surprise

<p class="mission">DataDevilAngel wants fresh sales numbers on every manager's phone by 6 a.m. Sara has four notebooks (load, summarize per region, publish, alert) and a morning routine of running them by hand.</p>

- One day the load stops halfway. The summary runs anyway, on yesterday's data. Nobody is told.
- **Her mission:** one job that knows the order, the rules and who to tell. Gigi, the legacy script, retires.

<div class="joke" markdown="1">
The only thing that should run at 6 a.m. is the choir of angels.
</div>

Note: Ask who has a "run these 4 notebooks in order" checklist. That checklist is a job waiting to be written.

<!-- slide light | eyebrow: 02 - Concepts | src: https://docs.databricks.com/aws/en/jobs/ -->
## Job, task, trigger

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Job
The primary resource for coordinating, scheduling and running your operations. Holds trigger, parameters, notifications, Git.
</div>
<div class="card" markdown="1">
#### Task
A specific unit of work inside a job. Tasks and their dependencies form a DAG (directed acyclic graph).
</div>
<div class="card" markdown="1">
#### Trigger
What starts a run: a time or an event, such as new data arriving.
</div>
</div>

<div class="joke" markdown="1">
Job, task, trigger: three words, zero mystery.
</div>

Note: Three words are enough to read the whole product. The Jobs UI shows the DAG in the Graph view.

<!-- slide light | eyebrow: 03 - Task types | src: https://docs.databricks.com/aws/en/jobs/configure-task, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## What can a task be?

| In the UI | Bundle key |
|---|---|
| Notebook | `notebook_task` |
| Python script | `spark_python_task` |
| Python wheel | `python_wheel_task` |
| SQL | `sql_task` |
| Pipeline | `pipeline_task` |
| Run Job (job inside a job) | `run_job_task` |
| If/else | `condition_task` |
| For each | `for_each_task` |

Also listed: dbt, JAR, Spark Submit, dashboard, SQL alert, Power BI and more. Check the page for the current list.

Note: The list changes often, some entries carry Beta or Public Preview labels. Never promise a task type without opening the page. Serverless jobs do not cover every type: check the serverless page.

<!-- slide light | eyebrow: 04 - Dependencies | src: https://docs.databricks.com/aws/en/jobs/control-flow, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## Dependencies and "Run if"

```yaml
- task_key: publish
  depends_on:
    - task_key: per_region
  run_if: ALL_SUCCESS        # the default
```

"Run if" decides what the upstream result must be:

- All succeeded (default), At least one succeeded, None failed
- All done, At least one failed, All failed

<div class="callout tip" markdown="1">
"At least one failed" is how you build an alert branch inside the graph.
</div>

Note: Bundle enum values (ALL_SUCCESS, AT_LEAST_ONE_FAILED...) come from the bundle task-types page, the UI labels from the control-flow page. A disabled task is skipped and downstream tasks are judged by their Run if rule.

<!-- slide light | eyebrow: 05 - Control flow | src: https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types, https://docs.databricks.com/aws/en/jobs/control-flow -->
## If/else: branch on a value

```yaml
- task_key: check_mode
  condition_task:
    op: EQUAL_TO
    left: "{{job.parameters.run_mode}}"
    right: full
- task_key: full_reload_notice
  depends_on:
    - task_key: check_mode
      outcome: "true"
```

- Operators: equal, not equal, greater, less (and or-equal variants).
- `outcome` on `depends_on` works only for a condition task.
- A condition task does not support retries or notifications.

Note: The left and right values can be job parameters, task values or dynamic values. The lab branches on a job parameter, which is the simplest version.

<!-- slide light | eyebrow: 06 - Control flow | src: https://docs.databricks.com/aws/en/jobs/for-each, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## For each: one task, many inputs

```yaml
- task_key: per_region
  for_each_task:
    inputs: "{{job.parameters.regions}}"
    concurrency: 2
    task:
      task_key: summarize_region
      # ... a normal task, uses {{input}}
```

- Inputs: a JSON array, a task value reference or a job parameter.
- `{{input}}` is the current item; `{{input.<key>}}` a field of an object.
- Default concurrency is 1 on the For each page (the bundle page words it differently): set it explicitly. No nested For each.
- Downstream tasks depend on the For each task, not on the nested one.

<div class="joke" markdown="1">
For each: when one angel is not enough, and neither is a for loop in a notebook.
</div>

Note: Input size limits exist (5,000 characters typed in the UI, 48 KB via task values, 10,000 for job parameters). Mind the Free Edition cap of 5 concurrent job tasks.

<!-- slide light | eyebrow: 07 - Data between tasks | src: https://docs.databricks.com/aws/en/jobs/task-values, https://docs.databricks.com/aws/en/jobs/dynamic-value-references -->
## Parameters and task values

- **Job parameters**: values fixed at run start. Reference with <code>&#123;&#123;job.parameters.name&#125;&#125;</code>. Can be overridden for a manual run, a trigger or a repair.
- **Task values**: a task sets one, a later task reads it: `dbutils.jobs.taskValues.set(key=..., value=...)`.
- Read it as a task parameter: <code>&#123;&#123;tasks.&lt;task_name&gt;.values.&lt;value_name&gt;&#125;&#125;</code> (the docs recommend this over `get`).
- A task value must be JSON and under 48 KiB.

Dynamic references also give you `job.id`, `job.run_id`, `job.start_time.iso_date`, `job.trigger.type`.

Note: A typo inside double curly braces is silently kept as literal text for unknown syntax, so print the parameter in your first run. Date arithmetic in references is Beta and needs an admin.

<!-- slide light | eyebrow: 08 - Triggers | src: https://docs.databricks.com/aws/en/jobs/triggers, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## When does it run?

- **Scheduled** (Quartz cron + time zone), **table update**, **file arrival**, **continuous**, **manual**. Model update and job completion are Beta.
- Up to five triggers per job; a continuous trigger cannot be combined with others.
- By default only one run of a job is active at a time.
- Pause a trigger: current runs continue, no new runs start.

```yaml
schedule:
  quartz_cron_expression: "0 0 6 * * ?"
  timezone_id: UTC
  pause_status: PAUSED
```

Note: In the bundle, development mode pauses schedules and triggers for you. The lab keeps the schedule PAUSED in every target, so no surprise runs. Cron details live on the "scheduled" page linked from the triggers page.

<!-- slide light | eyebrow: 09 - Failure | src: https://docs.databricks.com/aws/en/jobs/repair-job-failures, https://docs.databricks.com/aws/en/jobs/configure-task -->
## Retry or repair?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### Retry
Automatic, per task, while the run is going. By default most configurations do not retry. With a timeout and retries, the timeout applies to each retry.
</div>
<div class="card" markdown="1">
#### Repair
Manual, after the run failed. Re-runs only unsuccessful tasks and their dependents, with the current settings, from the beginning of each task.
</div>
</div>

- Repair needs a job with two or more tasks, and the same task graph.
- You cannot repair single iterations of a For each.

<div class="callout warn" markdown="1">
Jobs does not make tasks idempotent. A rerun after a partial write can duplicate data. Prefer overwrite or merge.
</div>

<div class="joke" markdown="1">
Retry is the cook trying again. Repair is the manager saying: only redo the burnt ones.
</div>

Note: Job-level notifications are not sent when failed tasks are retried; use task-level notifications to hear about each failed attempt.

<!-- slide light | eyebrow: 10 - Alerts | src: https://docs.databricks.com/aws/en/jobs/notifications -->
## Tell a human, once

- Events: start, success, failure, duration over a threshold, streaming backlog over a threshold.
- Destinations: email, or system destinations (Slack, Microsoft Teams, PagerDuty, HTTP webhooks). An admin sets up system destinations.
- Up to three system destinations per event type per job or task.
- A run that ends "Succeeded with failures" counts as success.

```yaml
email_notifications:
  on_failure:
    - ${var.alert_email}
```

Note: The duration warning needs an expected duration to be set. Mutes exist for skipped and canceled runs.

<!-- slide light | eyebrow: 11 - Identity and compute | src: https://docs.databricks.com/aws/en/jobs/run-serverless-jobs, https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes -->
## Who runs it, on what?

- **Run as**: the identity the job runs with. In a bundle `run_as` takes one of user, service principal or group; it defaults to the creator. Production mode recommends a service principal.
- **Serverless**: no cluster to configure. Supported task types: notebook, Python script, dbt, Python wheel, JAR. Needs Unity Catalog and standard access mode.
- Pick an explicit environment version for repeatable runs.
- Performance-optimized is the default; standard mode starts slower (4 to 6 minutes per the docs) and costs less.

Note: Run as should be a service principal in production so the job does not break when a person leaves. Free Edition is serverless only, which fits.

<!-- slide light | eyebrow: 12 - Bundle | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources, https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types -->
## The whole job is a bundle resource

<div class="flow" markdown="1">
<span class="step">ingest</span><span class="arrow">→</span><span class="step">check_mode</span><span class="arrow">+</span><span class="step">per_region ×4</span><span class="arrow">→</span><span class="step gold">publish</span><span class="arrow">or</span><span class="step">alert_on_failure</span>
</div>

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📄 databricks.yml
Variables, targets dev and prod.
</div>
<div class="card" markdown="1">
#### 🍕 resources/daily_orders.yml
The job: tasks, schedule, alerts.
</div>
<div class="card" markdown="1">
#### 🐍 src/
The Python each task runs.
</div>
</div>

Note: This reuses the layout of module 09. If the room skipped it, spend five minutes on databricks.yml, include and targets first.

<!-- slide dark | eyebrow: 13 - Live | src: https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands -->
## Watch it happen: deploy, run, break, repair

<div class="flow" markdown="1">
<span class="step">validate</span><span class="arrow">→</span><span class="step">deploy</span><span class="arrow">→</span><span class="step gold">run</span><span class="arrow">→</span><span class="step">break</span><span class="arrow">→</span><span class="step">repair</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle deploy -t dev --profile <your-profile>

*Deployment complete!*
</div>
{: .fragment }

<div class="terminal" markdown="1">
$ databricks bundle run daily_orders -t dev --profile <your-profile>

*prints a run URL: open it, read the graph*
</div>
{: .fragment }

<div class="terminal" markdown="1">
add --fail-region west, redeploy, run again

*west fails, publish is skipped, alert_on_failure runs*
</div>
{: .fragment }

Note: Expected outputs are written from the docs, not pasted from a real run; wording may differ. Remove the failure, redeploy, then Repair run in the UI: only the failed work and its dependents rerun.

<!-- slide light | eyebrow: 14 - Pitfalls | src: https://docs.databricks.com/aws/en/jobs/repair-job-failures, https://docs.databricks.com/aws/en/jobs/triggers, https://docs.databricks.com/aws/en/jobs/dynamic-value-references -->
## Where Sara got burned

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🔥 Twin halos
Append writes plus retry or repair equal duplicate rows. Prefer overwrite or merge.
</div>
<div class="card" markdown="1">
#### 🔥 Moved the furniture
Changing the task graph before a repair is not allowed: it must match the original run.
</div>
<div class="card" markdown="1">
#### 🔥 Two runs, one table
By default one run is active; with queueing off, runs from most trigger types are skipped over the limit.
</div>
<div class="card" markdown="1">
#### 🔥 Silent typo
A wrong dynamic value stays as literal text, no error. Print it in the first run.
</div>
</div>

<div class="callout warn" markdown="1">
Also: one giant task (repair gets expensive) and an accidentally unpaused schedule.
</div>

Note: Pick the pitfall your audience has actually hit. Each one is on the linked page.

<!-- slide light | eyebrow: 15 - Recap | src: https://docs.databricks.com/aws/en/jobs/ -->
## Recap

- A job is tasks in a DAG plus triggers, parameters and notifications.
- `depends_on`, `run_if`, if/else and for each give you the control flow.
- Retry is automatic and per task; repair is manual and per run.
- Write idempotent tasks. Alert on failure.
- The job is a bundle resource: reviewable, versioned, deployed per target.

Note: Link back to module 09 for deploy and destroy, and forward to module 11 for CI/CD.

<!-- slide light | eyebrow: 16 - Quiz | src: https://docs.databricks.com/aws/en/jobs/control-flow, https://docs.databricks.com/aws/en/jobs/repair-job-failures, https://docs.databricks.com/aws/en/jobs/for-each -->
## Mini quiz

1. Which Run if rule starts a task when at least one upstream task failed?
2. What does Repair run re-execute?
3. Can a downstream task depend on the nested task of a For each?

Note: Answers. 1: "At least one failed". 2: only unsuccessful tasks and their dependent tasks, with current settings. 3: no, it depends on the For each task itself.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/jobs/ -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Orchestra Conductor
- You can build a multi-task job with dependencies, if/else and for each.
- You can retry, repair and alert when a run goes wrong.
- You can define the whole job as a bundle resource.
- Next: the lab, the theory recap, then module 08.
</div>
