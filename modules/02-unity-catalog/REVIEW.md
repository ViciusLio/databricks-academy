# Review: module 02 Unity Catalog and governance

Date: 2026-12-22. Reviewer: independent agent. Method: every URL in `sources.yml` and every slide `src:` re-opened with WebFetch and the relevant passage read again (the bundle `resources` page was read from its markdown source in chunks). The lab was **not executed**; no workspace was contacted.

## Counts
- Claims checked: about 60 (slides EN+IT as one set; IT compared with EN)
- Corrected: 8 items listed below (ANSI, quote, CSV/checkpoints, cost, catalogs note, privilege-note, summary markers, README)
- Removed: 2 ("often one per environment or domain"; the ANSI recommendation)
- Confirmed: all the rest
- Unverified, kept only as "check the docs": 3

## Corrections (before -> after)
1. ANSI setting (slides EN/IT slide 14 note, theory EN/IT best practices)
   - Before: "the docs recommend spark.sql.ansi.enabled = true" / "Turn on `spark.sql.ansi.enabled = true` when using masks".
   - After: the docs only warn that with ANSI mode disabled uncastable values silently become NULL and that parameter types must match the column. The page never recommends the setting.
2. Theory "(summary)" claims (privileges). Re-read on the privileges reference: SELECT needs USE CATALOG and USE SCHEMA; MODIFY also needs SELECT; EXECUTE per function, schema-level CREATE TABLE/CREATE VOLUME and volumes instead of READ/WRITE FILES are all on the page. The "(summary)" markers and the "Draft" warning were removed; MODIFY-needs-SELECT added.
3. Wrong direct quote: `USE CATALOG` "required to interact with any object inside a catalog" was not found verbatim. Now a paraphrase: a usage privilege, no data access by itself.
4. Slide 2 "Often one per environment or domain": not on the page, removed (EN+IT).
5. Slide 4 "CSV drops, images, PDFs, checkpoints": the page lists images, audio, video, PDFs, libraries. Replaced (EN+IT).
6. Slide 14 "files stay and cost money": cost not on the page. Now "files stay" (EN+IT).
7. sources.yml: the `catalogs` resource note was wrong ("only seen in a model summary"); the docs page does list it (direct engine only). Still not taught.
8. Lab README: added that Free Edition has no account console access (may block creating `pii_readers`) and flagged `SHOW GRANTS ON VOLUME`.

## Remaining UNVERIFIED
- Bundle privilege spellings `USE_SCHEMA`, `READ_VOLUME`: not listed on the docs page (only examples such as `USE_CATALOG`, `SELECT`). Slides tell the learner to check; the CLI schema accepted them.
- `SHOW GRANTS ON VOLUME`: the SHOW GRANTS page does not name VOLUME. Flagged in the lab.
- Free Edition support for UC grants, masks, volumes, CLI, bundles (`free_edition: partial`): not stated by the docs.
- Not checked against live docs: `bundle destroy` behaviour on non-empty schemas (README already says the docs are silent), `mode: production` requirements for the prod target, `CREATE OR REPLACE TABLE ... AS SELECT * FROM VALUES` syntax (standard Spark SQL, not looked up).

## Lab
`python scripts/validate_bundles.py` ran (CLI v1.14.0 installed, offline `bundle schema`): `ok modules\02-unity-catalog\lab\databricks.yml`. No host, secret, profile or real data in the lab; all CLI commands carry `--profile <your-profile>`. **Lab not executed.**

## Status
`status: verified`, `verified_on: 2026-12-22`, `lab_tested: false`. Every taught claim is confirmed, corrected or removed; the unverified items above are taught as "check the docs" or flagged.
