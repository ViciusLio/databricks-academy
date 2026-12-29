# Roadmap and open decisions

Kept in the repo so it does not live only in a chat. Update it whenever something moves. Last update: 2026-12-29.
Status words: `owner` = needs the owner's decision or action; `agent` = can be done by a session; `blocked` = waits for something.

## 1. Where we are
- The Academy has 19 modules (00 to 17 and the capstone 99), English and Italian, decks and theory pages built by `site/build.py` and published on GitHub Pages.
- Modular path (design: `docs/DESIGN_MODULAR_BUNDLES.md`): one configuration file (`academy.config.example.yml`, read by `scripts/academy_config.py`), one `base/` bundle that declares the layer schemas once, and one bundle per module.
  - Use the base schemas by name: 04, 05, 06, 08, 15 and 99. Each was deployed, run and destroyed on a personal Free Edition workspace (`docs/LAB_TEST_LOG.md`, rows 18 to 28).
  - Standalone, with their own `sandbox_mNN` schema: 00, 01, 02, 03, 07, 09 and 10. 01, 03, 09 and 10 were run for real; 00, 02 and 07 only validated offline.
  - The generator of the big bundle (`scripts/build_academy_bundle.py`) reads the configuration file too (`--config`); old flags still work. Tested offline only.
  - The profile is never in a file of the repo. Tested: the environment variable `DATABRICKS_CONFIG_PROFILE` with the override file `variable-overrides.json`, no `--profile` and no `--var` (log row 33). Never run a command with no profile at all: the CLI uses the default profile of the machine (log row 34).
- Facts learned on the real runs (all in the log and in the lab READMEs): two bundles declaring one schema fail with `SCHEMA_ALREADY_EXISTS`; `bundle destroy` of a module leaves the tables it wrote in the base schemas, so each README lists what to drop; destroy the base last; `IDENTIFIER(:p || '.name')` is rejected in `AUTO CDC INTO`, `${key}` from the pipeline `configuration` works.
- Module 15 SQL steps: `01_document.sql` and `02_share.sql` ran (log row 35); `ADD TABLE` needed `USE_CATALOG` and `USE_SCHEMA` granted first.
- Pilot path for trainees: `docs/PILOT.md` and `docs/PILOT.it.md`.

## 2. In flight
Nothing is open at the time of writing: no pull request, no open session.

## 3. Not run yet (agent for the preparation, owner for the account)
Real runs still missing, see also "Not run yet" at the end of `docs/LAB_TEST_LOG.md`:
- Module 07 (alerts need an e-mail) and the steps of 00 and 02 that were only validated offline.
- Module 99 step 8 (system tables, see module 12) and the `prod` target of the labs.
- `sql/03_recipient_side.sql` of module 15: needs a second metastore (`SHOW PROVIDERS` was empty with one).
- Tiers `ops` (modules 11 to 14) and modules 16 and 17: account-level features (11, 12, 13) are not available on Free Edition; module 14 needs CLI 1.29.0 or newer for `genie_agents` and the metric view runtime is unchecked (`modules/14-genie-aibi/REVIEW.md`); 16 and 17 are not mapped in the generator yet.
- The generator `--config` path and the override file with a real deploy of the big bundle.
- Only the owner sets `lab_tested: true` in a `module.yml`, after a real run with evidence. It is `false` everywhere today.

## 4. Quality work (agent)
- Independent review of the modules never reviewed: 15, 16, 17, 99. Close the open items that kept 00, 06, 07 and 12 in `draft` (see each `REVIEW.md`).
- Map modules 16 and 17 in the generator after their review.
- Re-open the filters-and-masks page: module 16 found that it seems to recommend ANSI mode, which the module 02 review says it never did.
- Module 17: Agent Bricks and the Agent Bricks CLI are Beta; Knowledge Assistant and Supervisor Agent are labelled legacy on the pages read; not a bundle resource. Re-check before any release.
- Re-check every `Preview` and `Beta` label before each release; product names change fast.
- Gold domains are fixed in `base/resources/schemas.yml` (`gold_shared`, `gold_sales`): a bundle cannot loop over a list. If the configuration file should create more, the script has to write that file (decision below).
- Governance values from the configuration file (`owner`, `tags`) are not read by any module yet.

## 5. Owner decisions
- Terzine in `docs/CANTI.md` still `draft`: approve or ask for rewrites (weakest by our own score: 03, 05, 11, 16, 17).
- Governance tag names (`domain`, `owner`, `classification`, `pii`) and the `readers_group` are proposals in `docs/NAMING_STANDARD.md`; `account users` is the only group seen on Free Edition.
- Whether the configuration script should generate the gold schemas from the list in the file.
- Free Edition is for non-commercial use: say so to trainees before the pilot.
- Licence: MIT for code (`LICENSE`), CC BY-NC-SA 4.0 for texts (`LICENSE-CONTENT.md`), decided on 2026-12-28. The owner may change it.
- Local housekeeping: rename the folder `Databricks-Academy-new` (close the session first). Global Git identity is ViciusLio. The `delete_repo` scope of the token stays, usable only after the owner's explicit consent.

## 6. Later ideas
- Keep Free Edition compatibility current in `docs/FREE_EDITION.md` whenever the page changes.
