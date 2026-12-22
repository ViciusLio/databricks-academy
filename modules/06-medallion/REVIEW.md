# Review: module 06 (Medallion in practice)

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Method: every URL in `sources.yml`, slide `src:` lines and theory links fetched live and read as text; the medallion page was read in full and each layer definition compared word by word with slides EN/IT, theory EN/IT and lab comments.
- Counts: about 58 statements checked, 51 confirmed, 7 corrected, 0 removed.
- Result: `status` stays **draft**, `verified_on: null`, `lab_tested: false`. Reason: three lab constructs are UNVERIFIED (below). They are now flagged, but the lab is the heart of the module and nobody has run it.

## Corrections (before -> after)
1. Slide 5 gold (EN, IT). Before: "Often a smaller number of tables than silver." After: "In the docs example, gold has fewer datasets than silver and bronze." The page says it for its `ops` example, not as a rule.
2. Slide 2 note (EN, IT). Before: the docs table "tells you who may read which layer and so how to grant permissions". After: it lists intended users; turning that into grants is our suggestion.
3. Slide 6 (EN, IT). "Permissions follow layers: bronze for engineers, gold for readers" now marked "Our suggestion, not a docs rule". `resources` page added to the slide `src:` for the "default catalog and schema" bullet.
4. Slide 10 (EN, IT). The NULL warning (and `coalesce`) is our SQL reasoning, not a docs sentence: marked as such.
5. Slide 14 (EN, IT). "Cleaning in bronze: you lose the raw evidence" now says the docs ask for minimal validation and the consequence is our reading.
6. Theory best practice 2 (EN, IT). "Never write to silver straight from ingestion" -> "Do not ...", with "the docs do not recommend it" (the page's words).
7. Slide 3 note (EN, IT). Added an UNVERIFIED flag for `:param` as the `read_files` path inside `STREAM` (see below).

## Medallion definitions checked against the page
Quoted/confirmed: layers "denote the quality of data"; bronze (raw), silver (validated), gold (enriched); multi-hop; "recommended best practice but not a requirement"; intended-user table; bronze: raw state, appended incrementally, not for analysts, single source of truth, minimal validation, store fields as string/VARIANT/binary, metadata columns such as `_metadata.file_name`; silver: do not write from ingestion, mostly streaming reads, at least one validated non-aggregated representation, the list of operations; gold: dimensional model, aggregated and filtered, several gold layers possible, history typically read from silver, `weekly_bookings` example. No "rule" invented by the authors remained except those corrected above and the clearly labelled "our opinion" items (layout and naming, owners per layer, NULL handling).

## Lab (static review only)
`python scripts/validate_bundles.py`: `ok` for `modules/06-medallion/lab/databricks.yml` (`resources/medallion.yml` is merged only by `bundle validate`, which I could not run). I re-derived every expected number from `land_files.py` and the SQL rules: bronze 40 / 62, silver 37 / 45, quarantine 3 / 5, status split 36 paid, 7 shipped, 2 cancelled, 9 customers in gold, order 9 cancelled: all match. Commands carry `--profile <your-profile>`; no host, secret or real data. **The lab was not executed.**

## Remaining UNVERIFIED
- `read_files(:orders_path, ...)`: the parameters page shows `:param` in table, `WHERE` and (inside `IDENTIFIER()`) identifier positions, not as a function argument.
- `schema => '...'` together with `STREAM read_files` in a pipeline: `schema` is a documented read_files option and `STREAM read_files` is documented; the combination is not shown.
- `CREATE TEMPORARY VIEW customers_typed AS ... FROM STREAM(bronze_customers)` used as an AUTO CDC source: the SQL page shows only batch temporary views; the CDC page shows the Python `temporary_view` over `readStream`.
- Whether dev mode prefixes the schema resource (README tells the learner to check).
- CLI and bundles on Free Edition: docs silent.
To move this module to `verified`: run the lab once on a real workspace, or replace the three constructs with forms shown verbatim in the docs.
