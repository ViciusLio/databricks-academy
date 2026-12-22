# Review: module 08 Transformations & testing

Date: 2026-12-22 · Reviewer: independent agent · Lab: **not executed** against a workspace. Only the pure-Python tests were run locally: `python -m pytest tests/test_data.py -q` gave 3 passed. Spark tests, `uv build`, deploy, run and dbt were not executed.

Counts: claims checked 34 · confirmed 28 · corrected 5 · removed 1 · unverified 2.

## Corrections
1. Lab README step 11 said to edit `main.py`; `clean_orders` is in `transforms.py`. Fixed.
2. Production gate: slides quoted "All tests pass on main and in staging" as if verbatim. Page: "all tests pass on the main branch and in staging". Reworded EN+IT.
3. "dbt Core is free and open source": page says "The dbt CLI is free to use and open source." Reworded slide + theory EN+IT.
4. "never false-or-the-thing" attributed to the notebooks testing page: not on the page. Page examples: true/false, non-negative whole number. Reworded slide note + theory EN+IT.
5. Lab step 13 "It asks for a SQL warehouse": template prompts are not on the docs page. Softened.
6. REMOVED: slide note "the jobs docs also list a dbt platform task" (not on the dbt task page), EN+IT.

## Confirmed (examples)
Best-practices page items (logic in modules, three layers, personal schema, do not commit .whl, comments as code, small bundles), pytest naming and Tests pane, default-python files and uv, `python_wheel_wrapper` for DBR 12.2 LTS or below, dbt 1.8.0 vs 1.6.0 mismatch (reported as is), Run As CAN USE, dbt_task keys and max 10 commands, templates page wording, optimization lists, Spark UI first, `python_wheel_task` entry_point required, `environment_key` required on serverless wheel tasks, `../dist/*.whl` dependencies shown on job-task-types, template job commands, `bundle plan` exists. IT matches EN.

## UNVERIFIED (remaining, both flagged in lab README as check the docs)
- `environment_version: "2"`: not listed on the serverless dependencies page.
- Free Edition CLI/bundles/Databricks Connect/dbt.

## Status
`verified`, `lab_tested: false`: every claim is confirmed or removed, and the two unverified items are taught only as "check the docs".
