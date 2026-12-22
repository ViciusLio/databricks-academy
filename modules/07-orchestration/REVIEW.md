# Review: module 07 Lakeflow Jobs (orchestration)

Date: 2026-12-22 · Reviewer: independent agent · Lab: **not executed** (no workspace, no profile; no command that contacts a workspace was run).

Method: every cited page re-read live through a fetch agent, claim by claim, quotes compared. Pages that came back only partly verbatim are listed under UNVERIFIED.

Counts: claims checked 38 · confirmed 34 · corrected 4 · removed 0 · unverified 1 group.

## Corrections
1. Retry keys (`max_retries`, `min_retry_interval_millis`): sources/theory/lab README said "not in the docs". They ARE on the job-task-types page. Before: "pages did not list them". After: listed, milliseconds, no recommended values.
2. For each default concurrency: For each page says 1, job-task-types says "if not specified, all iterations may run in parallel". Before: "Default concurrency is 1" (slide, theory, quiz, EN+IT). After: both pages cited, "set it explicitly".
3. Pitfall slide 14 EN+IT: "with the queue off, extra runs are skipped". After: "runs from most trigger types are skipped over the limit" (job completion triggers are an exception).
4. sources.yml note on the 10,000-character limit: it applies when dynamic values are used (Jobs page); reworded.

## Confirmed (examples)
Run if names and enums, condition_task ops and `outcome` (true/false), For each limits and rules, task values 48 KiB, repair rules (graph must match, 2+ tasks, no single iterations, idempotency), notifications (3 system destinations, no job-level on retried failures, Succeeded with failures), triggers (5 per job, Beta labels, pause), serverless task types and 4 to 6 minutes, Free Edition 5 tasks, `bundle run --params k=v` comma separated, `bundle plan` exists, dev mode pauses schedules, Quartz example format.

## UNVERIFIED (remaining)
- `environment_version: "2"` in the lab: pages show "5" in examples and give no list of valid values.
- `run_as` key names, `max_concurrent_runs`, `timeout_seconds`, `environments` in the bundle resources page: only read as summary. Slide 11 teaches the run_as keys.
- Free Edition CLI/bundle support (already flagged in the module).
- Jokes and story lines carry no technical claim. IT matches EN (no drift found).

## Status
Left `draft`: UNVERIFIED items above are taught or used. `lab_tested: false`.
