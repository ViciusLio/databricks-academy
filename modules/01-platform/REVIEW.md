# Review: module 01-platform

Date: 2026-12-22. Reviewer: independent agent. Method: every URL in sources.yml and every slide `src:` re-fetched from live docs.databricks.com (AWS) and the relevant passage read; module text compared claim by claim, EN against IT.

## Counts
- Claims checked: 75 (sources.yml entries plus statements found in slides, theory, lab, speaker notes)
- Confirmed: 66 (several with a wording or source-link fix, counted below)
- Corrected: 9
- Removed: 1 (counted inside the corrections)
- UNVERIFIED but taught as "check/test it": 3 (see below)

## Corrections (before -> after, EN; IT mirrors)
1. Slide 2: "One copy of the data serves BI, data engineering and ML." -> "One platform for BI, data engineering and ML workloads, on the same governed data." (the page says one platform, single source of truth, not "one copy").
2. Slide 3 tip: "the same `samples.nyctaxi.trips` path works in both" -> "the same `catalog.schema.table` name points to the same data in both" (nothing says the samples catalog is shared by metastore).
3. Slide 4 note: "The networking page lists three connection points (...)" -> removed; now "The overview links separate networking pages for the serverless and the classic compute plane". The overview has no such list.
4. Slide 5 and theory: "Databricks recommends [volumes] over DBFS/for that" -> "Volumes organize and govern access to non-tabular data" (the concepts page says that and that DBFS root/mounts are deprecated; the recommendation there is Unity Catalog for managing data access). Note "recommend UC for all data access" -> "for managing data access"; "storage bucket in your account" tied to the page wording.
5. Slide 11 note: column names "come from the official notebook tutorial" -> "appear in the chart steps of the quick start tutorial" (they are not in code there).
6. Slide 12 note: "steps 1 to 4 by hand" -> "1 to 6" (Part A has six steps).
7. Slides 6 and 8 `src:`: added warehouse-types, concepts (DBU), compute/configure (the "recommends standard" sentence is there, not on use-compute).
8. Lab README step 10: "`Deployment complete!`" -> "the CLI reports a successful deployment (exact message not checked in the docs)".
9. Lab README step 13 and databricks.yml comment: "production mode checks run_as and permissions" -> qualified "without a service principal" (deployment-modes page).
Also: theory header "Draft: not yet reviewed" updated to point to this file.

## Confirmed without change (examples)
Account/workspace/metastore/control plane/compute plane/workspace storage and the do-not-delete warning (overview); lakehouse definition, Spark decoupling, Delta/UC (lakehouse); serverless limits including trigger lists, ANSI, UTC, Spark UI, relative paths (limitations); standard/dedicated, Auto rule (configure, use-compute); 2-6 s and ~4 min, pro conditions (warehouse-types); serverless job task types, 4-6 min standard mode (run-serverless-jobs); omit cluster, environment_key (resource-examples); base_parameters + dbutils.widgets.get (job-task-types); notebook source format; samples schemas; Free Edition limits; CI/CD sentence; DAB rename date (release notes 2026-03-16); `--var="k=v"`, `Validation OK!`, destroy confirmation (bundle-commands).

## Jokes
Checked: none carries a technical claim.

## UNVERIFIED (remaining)
- Free Edition and CLI/bundles/`samples` catalog: docs silent; the module says "test it" (not taught as fact).
- Table schema of `samples.nyctaxi.trips` (fare_amount, trip_distance, pickup_zip): seen only in quick-start UI steps; module says trust DESCRIBE.
- Lab: `permissions: group_name: users` and the deployment of a `.py` notebook-source file as a notebook are not shown on the pages read; SQL beyond DESCRIBE TABLE not re-read.
- Azure/GCP pages not checked (module says so).

## Lab
Lab not executed (no workspace, no profile). `python scripts/validate_bundles.py` ran offline with local Databricks CLI v1.14.0: `ok modules\01-platform\lab\databricks.yml`. No hard-coded host, secret, client or personal name found; all CLI commands carry `--profile <your-profile>`. `lab_tested: false`.

## Status
`verified`: every claim is confirmed, corrected or removed, and the unverified items are taught as "test/check". The lab itself has not been run.
