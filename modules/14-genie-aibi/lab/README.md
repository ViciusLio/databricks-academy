# Lab: gold tables Genie can read, plus a dashboard and a Genie Agent as bundle files

You will build **synthetic** DataDevilAngel gold tables (with comments) and a metric view with a bundle job, then create a dashboard and a
Genie Agent in the workspace and pull them back into the bundle with `databricks bundle generate`. Nothing here is real data. Every command
carries `--profile <your-profile>`: replace the placeholder with a profile you created yourself (see module 00). Never paste a host, token,
secret or workspace id of a real workspace into a file you commit.

## Prerequisites
- Databricks CLI installed and a profile logged in (module 00, module 09). Bundles need v0.218.0 or later per the docs. For Genie
  resources use a recent release: the docs' resources page marks `genie_agents` as added in CLI 1.29.0 and `genie_spaces` as added in 1.3.0
  (re-read on the page on 2026-12-22; re-check before you rely on the numbers). Both need the `direct` deployment engine: add `engine: direct` under `bundle:` in `databricks.yml` before you deploy a Genie resource (the resources page examples do the same).
  Check yours with `databricks -v`. Install: https://docs.databricks.com/aws/en/dev-tools/cli/install
- A workspace with Unity Catalog, serverless jobs and a **pro or serverless SQL warehouse** (Genie Agents require one).
- Observed 2026-12-29: the job created the metric view on `environment_version: "2"` (log row 40). The docs still do not say which runtime that is. The create page says metric view creation needs Databricks Runtime 16.4+ (its example needs 17.3+). The docs we read do not say which runtime the serverless job environment (`environment_version: "2"`) provides: the [environment versions page](https://docs.databricks.com/aws/en/release-notes/serverless/environment-version/) lists for version 2 Databricks Connect 15.4.5 and Python 3.11.10, and names no Databricks Runtime. If the `CREATE VIEW ... WITH METRICS` statement in `build_gold.py` fails, run it in the SQL editor on a warehouse instead and read the error.
- Free Edition: the sign-up page mentions dashboards with Genie and Genie Code, but says nothing about CLI and bundles there. Observed 2026-12-29 on a personal workspace: steps 2 to 6 work (docs/LAB_TEST_LOG.md, row 40), including the metric view on `environment_version: "2"`. Step 7 (Genie Agent) was done by the owner in the UI on 2026-12-30 (row 51): it was created on the three tables and, by the owner's report, answered questions correctly and drew charts by itself. Steps 8 to 11 (dashboard, `bundle generate`, the deliberate break) were not run. The owner says a dashboard can be made on Free Edition, which we did not check.
- Genie usage is free until 31 January 2027 for users (service principals excluded), per the docs on 2026-12-29. Check the Genie page for today's rule.

## Steps

1. `cd modules/14-genie-aibi/lab`. Read `databricks.yml`, `resources/gold_job.yml` and `src/build_gold.py`. Find the table and column `COMMENT`s and the metric view.
2. Validate: `databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: `Validation OK!`.
3. Deploy: `databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test).
4. Run: `databricks bundle run build_gold -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: the task log ends with
   `Built gold_orders (2000 rows), gold_stores (4 rows) and view revenue_metrics in <catalog>.genie_lab_dev`.
5. In the SQL editor, query the metric view (the docs require `MEASURE()` for measures and do not support `SELECT *` on metric views):
   ```sql
   SELECT City, MEASURE(`Total Revenue`), MEASURE(`Order Count`)
   FROM <catalog>.genie_lab_dev.revenue_metrics GROUP BY ALL ORDER BY 2 DESC;
   ```
   Expected: 4 rows (in a real run: Napoli, Bologna, Torino, Palermo, by revenue) whose order counts add up to 2000 (516, 504, 505 and 475).
6. In Catalog Explorer open `gold_orders`: the table and column comments are visible. They are what Genie reads first.
7. Create a **Genie Agent** in the UI (sidebar **Genie Agents**, **New** in the upper-right corner, select the data sources, **Create**): pick your SQL warehouse, add `gold_orders`, `gold_stores` and `revenue_metrics`
   (the docs allow up to 50 tables, views or metric views; the best-practices page advises five or fewer tables). Ask: "Which city had the highest revenue?"
   Expected: an answer with the SQL it ran. Compare it with step 5. Add two or more benchmark questions and run them.
8. Create a small **dashboard** in the UI (one dataset on `revenue_metrics` or `gold_orders`, one chart), and publish it.
9. Pull both into the bundle. Find the ids in the URLs of the two objects, then:
   ```
   databricks bundle generate dashboard --existing-id <dashboard-id> --resource-dir resources --dashboard-dir src --profile <your-profile>
   databricks bundle generate genie-space --existing-id <genie-id> --resource-dir resources --genie-space-dir src --profile <your-profile>
   ```
   Expected: a YAML file in `resources/` and a `*.lvdash.json` and a `*.geniespace.json` file in `src/`. Read the generated YAML:
   which keys does it use (`dashboards`, `genie_spaces`)? Add `--bind` (listed for `generate dashboard` only) if you want the existing dashboard updated instead of duplicated; for the Genie object the page names `databricks bundle deployment bind`.
   Without binding, deploying a bundle with that resource creates a NEW one (docs, `bundle generate` page).
10. Validate again, then deploy: step 2 and 3. Expected: the dashboard and the Genie resource appear in `databricks bundle summary -t dev --profile <your-profile>`.
    If your CLI is older than the Genie keys, the schema rejects the file: upgrade the CLI or skip the Genie part (the dashboard part still works).
11. Break it on purpose: remove a column comment in `build_gold.py`, rerun, and ask Genie a question that needs that column. Notice what changes.
12. Clean up: `databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`, then drop the schema:
    `DROP SCHEMA <catalog>.genie_lab_dev CASCADE;`. Also delete the UI-created agent and dashboard if they are not bound to the bundle.

## Notes
- "Expected" outputs are written from the docs and the code, not pasted from a real run: wording may differ by CLI version. Steps 2 to 6 were run for real (log row 40); steps 7 to 11 were not.
- The dashboard and Genie YAML are NOT shipped in this folder on purpose: their file contents (`.lvdash.json`, `.geniespace.json`) are produced by the
  CLI from objects you made, so we never hand-write a format we have not read in the docs.
- `python scripts/validate_bundles.py` checks `databricks.yml` plus `resources/*.yml` against the local CLI schema. The local CLI the author used (v1.14.0)
  knows `dashboards` and `genie_spaces` but has no `genie_agents` key.
