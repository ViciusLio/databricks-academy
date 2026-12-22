# Independent review: module 14 (Genie and AI/BI)

Date: 2026-12-22. Reviewer: independent agent (not the author). Method: every URL in `sources.yml`, slide `src:` and theory links was re-fetched live; the resources page was read in chunks (verbatim), so the earlier "extracted summary" items are now confirmed.

Counts (26 sources.yml entries plus statements without an entry): checked about 55, confirmed about 44, corrected 8, removed 3, UNVERIFIED and labelled 3.

## Corrections and removals (before -> after)
1. REMOVED slides 05 EN+IT and theory EN+IT: "500 benchmark questions per agent" (also sources.yml). Not found on set-up, tune-quality, best-practices; the only benchmark rule found is five questions and 80% (set-up).
2. CORRECTED slides 11, 14, quiz, theory, lab README step 9, EN+IT: `--bind` was presented for both generate commands. The bundle-commands page lists `--bind` only for `generate dashboard`; `generate genie-space` has no `--bind` (it names `bundle deployment bind`). Text now says so.
3. REMOVED slide 08 EN+IT: datasets from "uploaded files" (dashboards page: tables, views or custom queries).
4. CORRECTED theory EN+IT: "prompt matching covers string columns only" -> removed "string columns only" (not on the page); source moved to tune-quality (120 columns, 1,024 values, 127 characters are there, not on best-practices).
5. CORRECTED sources/slides/theory: the serverless-warehouse recommendation is on set-up, not best-practices; instruction (100) and snippet (200) limits are on tune-quality, not set-up. Slides 05 and 14 now cite tune-quality.
6. CORRECTED slide 13 EN+IT and theory: "Genie Code is pay-as-you-go with a free allowance" -> "per-user free monthly allowance" (Genie page). The July release note says "150 DBUs" instead; the module does not quote that number.
7. CORRECTED slide 13 note: the "budget controls do not apply to the free usage" line comes from the July 15 entry, but the July 21 entry says Genie costs are "netted out of budget enforcement". Note now says the entries read differently and to read them.
8. CORRECTED slide 10 note, theory, lab README: version numbers (genie_agents 1.29.0, genie_spaces 1.3.0, dashboard fields 0.232.0) were "from an extracted copy"; now re-read verbatim.
9. ADDED lab README: Genie keys need `engine: direct` under `bundle:` (lab `databricks.yml` does not set it); and an UNVERIFIED note on the runtime for metric views (see below).
10. CORRECTED lab README Free Edition line: the sign-up page says "Create interactive dashboards: Use Genie..." and "Access Genie Code", not a Genie list entry.

## Confirmed (examples, verbatim)
Genie One / Agents / Code descriptions; "Genie Spaces are now called Genie Agents" (July 8, 2026) and "formerly known as Genie Spaces"; Databricks Assistant is now Genie Code (March 11, 2026); free usage "through January 31, 2027", service principals excluded and billed, pricing after the date not stated (only a link to the pricing page); 50 tables/views/metric views, five or fewer, SELECT and CAN VIEW/CAN RUN, pro or serverless warehouse, 200,000 conversations, 10,000 messages; row filter vs column mask; agent edits do not overwrite Unity Catalog metadata; "AI/BI dashboards" and Genie Agents are "two complementary product experiences" (ai-bi/concepts); metric view `WITH METRICS LANGUAGE YAML`, `version: 1.1`, `fields` and `dimensions` equivalent, DBR 16.4+ to create (example uses 17.3+), `MEASURE`, no `SELECT *`; dashboard limits 15/100/100/100,000, 15,000 rows for most charts; resources table has `dashboards`, `genie_spaces`, `genie_agents`, no deprecation label; `bundle generate` flags `--existing-id`, `--resource-dir`, `--dashboard-dir`, `--genie-space-dir`, `--watch`, `--force`; deploy without bind creates a new resource. The name "AI/BI Genie" is not on the pages read.

## UNVERIFIED (not taught as fact)
- Which runtime the serverless job environment (`environment_version: "2"`) provides, and so whether `CREATE VIEW ... WITH METRICS` in `build_gold.py` runs there. The create page needs DBR 16.4+ (17.3+ for its example). README now tells learners to fall back to the SQL editor.
- Which of `genie_spaces` / `genie_agents` is current: the page does not say; the slides tell learners to check.
- Free Edition with CLI/bundles: not stated.
- The generate page's intro list of resources omits `genie-space` although the subcommand exists; CLI version for `generate` is not stated.
- `databricks bundle summary` (slide 12, README) not seen verbatim.

## Lab
Not executed (no workspace, no profile). `python scripts/validate_bundles.py` passes with the local CLI schema (v1.14.0), which has no `genie_agents` key (noted in the module). No host, secret, client or personal name; data is synthetic with a fixed seed. Commands carry `--profile <your-profile>`; `bundle generate` lines in the README carry it too.

## Status
`status: verified`, `verified_on: 2026-12-22`, `lab_tested: false`. All claims confirmed, corrected or removed; remaining items are taught as "check the docs".
