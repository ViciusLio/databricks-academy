# Review: module 05 (Lakeflow Spark Declarative Pipelines)

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Method: every URL in `sources.yml`, in slide `src:` lines and in theory links was fetched live and the relevant section read as text (docs.databricks.com/aws/en). Slides EN/IT, theory EN/IT, lab README and lab code were compared with it.
- Counts: about 62 statements checked, 56 confirmed, 6 corrected, 0 removed.
- Result: `status: verified`, `verified_on: 2026-12-22`, `lab_tested: false`.

## Corrections (before -> after)
1. Slide 9 (EN, IT). Before: "Docs recommend a continuous *job* for production." After: "For continuous runs, docs recommend a continuous *job* over the pipeline's own continuous mode." Page (Triggered vs. continuous): "Databricks recommends running continuous pipelines with a continuous job rather than setting the value of Pipeline mode to continuous". It does not say "for production". `sources.yml` entry set to `corrected`.
2. Slide 14 burn 4, its note, theory pitfall (EN, IT). Before: full refresh on a source that dropped old files cannot rebuild history "(our reading)". After: stated as documented. Updates page: full refresh "can result in dropped records if input data is no longer available"; table row for files in object storage: files no longer in the source directory "are dropped from the target table".
3. Slide 14 burn 2 (EN, IT). Before: "One bad row stopped the whole update." After: "made the update fail". Expectations page: for a triggered pipeline a failing flow does not make parallel flows fail.
4. Slide 10 callout (EN, IT). The "two pipelines fighting over one table" claim is on no docs page. Now marked "Our advice, not a docs sentence" and reworded.
5. Theory best practices (EN, IT). "drop for bad rows you can lose, fail only when bad data must stop the line" was attributed to the expectations page. Now quotes the page: fail "when invalid records are unacceptable".
6. Theory best practices (EN, IT). "Deploy dev and prod from the same bundle with different schemas" was attributed to deployment modes, which does not say it. Now marked as our advice.

## Confirmed (examples, not exhaustive)
Rename DLT -> Lakeflow Spark Declarative Pipelines (release note); `pyspark.pipelines` imported as `dp`, `dlt` still usable but not recommended; DLT -> SDP mapping table (`@dp.table`, `@dp.materialized_view`, `@dp.temporary_view`); dataset-function rules and the forbidden calls list; `CREATE [OR REFRESH] [PRIVATE] STREAMING TABLE / MATERIALIZED VIEW`; streaming query and `STREAM` required; `ALTER TABLE` disallowed on streaming tables; expectation actions, SQL and Python syntax, `_all` variants (Python only), constraint limits, metrics location, no metrics for fail, no expectations with AUTO CDC FROM SNAPSHOT; AUTO CDC replaces APPLY CHANGES with the same syntax, SQL form (`CREATE FLOW ... AS AUTO CDC INTO`, `KEYS`, `APPLY AS DELETE WHEN`, `SEQUENCE BY`, `COLUMNS * EXCEPT`, `STORED AS SCD TYPE 1`) and Python `create_auto_cdc_flow` match the page examples; `__START_AT`/`__END_AT`; NULL sequence unsupported; serverless or Pro/Advanced required; triggered default; fast-start vs automatic retry; refresh / full refresh / reset checkpoints; `pipelines.reset.allowed`; development mode marks pipelines `development: true` and prefixes `[dev <user>]`; production validates `development: false`; pipeline resource keys; `libraries.file.path`; `serverless` needs ADVANCED; configuration read with `spark.conf.get` (Python) and `${key}` (SQL); `bundle run` flags `--refresh-all`, `--full-refresh-all`, `--validate-only`; `bundle open`, `bundle destroy` exist; Free Edition "One active pipeline per pipeline type" and serverless only; Auto Loader adds `_rescued_data` (lab excludes it from the CDC target).

## Lab (static review only)
`python scripts/validate_bundles.py`: `ok` for `modules/05-pipelines/lab/databricks.yml`. Commands carry `--profile <your-profile>`; no host, secret, client or personal name; data is synthetic. I re-derived the expected counts from `generate_landing.py` (202 orders, 2 dropped, 200 silver; 20 inserts - 2 deletes = 18 customers): they match the README. **The lab was not executed** (no workspace, no profile).

## Remaining UNVERIFIED (none taught as fact)
- CLI and bundles on Free Edition: docs silent; slides say "test before you promise".
- Target-level `permissions` in `databricks.yml` was rejected by an older CLI schema according to the author's note; validator here says ok. Not re-checked on a live `bundle validate`.
- Expected CLI output strings ("Validation OK!") and row counts are labelled as expected values, not observed.
- The pipeline-resource key table was read in full; `libraries.file.path` is documented as an "absolute path" while the lab uses a relative path (same as the docs tutorial style). A live `bundle validate` would settle it.
