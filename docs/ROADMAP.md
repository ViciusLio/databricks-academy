# Roadmap and open decisions

Kept in the repo so it does not live only in a chat. Update it whenever something moves. Last update: 2026-12-28.
Status words: `owner` = needs the owner's decision or action; `agent` = can be done by a session; `blocked` = waits for something.

## 1. In flight
| Item | Who | Status |
|---|---|---|
| One big bundle (`academy-bundle/`) and the Free Edition deploy guide (`docs/DEPLOY_ACADEMY*.md`, `docs/FREE_EDITION.md`, `docs/LAB_TEST_LOG.md`) | agent | PR open when the session reports |
| A book edition of the Academy (Italian first, 12 chapters). It is prepared privately, outside this repository, on purpose. | agent | in progress, not tracked here |

## 2. First real test on Free Edition (owner), then record it
1. Smoke test: the hello job of module 00 (`bundle validate`, `bundle deploy`, `bundle run`, `bundle destroy`) on the owner's Free Edition account. This is how we learn whether CLI and bundles work there: the docs do not say.
2. Then the labs in the order of `docs/DEPLOY_ACADEMY.md`. Write every result in `docs/LAB_TEST_LOG.md` (date, CLI version, command, result, error text).
3. Only the owner sets `lab_tested: true` in a `module.yml`, after a real run with evidence.
Known things to watch in the first run:
- Module 10: does `${resources.schemas.orders_schema.name}` resolve to the dev-prefixed schema name that the job receives as its schema parameter? What does `bundle destroy` do to the schema, volumes and tables? Does passing both `-t` and `--profile` work? (see `modules/10-dabs-advanced/REVIEW.md`)
- Module 14: the metric view is created by a serverless job on `environment_version: '2'`; the docs say a metric view needs Databricks Runtime 16.4+ (its example needs 17.3+) and do not say which runtime that environment provides. If the job fails, run the statement in the SQL editor (see the lab README). Genie resources need `engine: direct`. (see `modules/14-genie-aibi/REVIEW.md`)
- Limits of the account, from the Free Edition page: serverless only, one 2X-Small SQL warehouse, 5 concurrent job tasks, one active pipeline per type, no account console (governed tags, account-level OIDC and similar may be unavailable).

## 3. Quality work (agent, after merges)
- Independent review of the modules never reviewed: 15, 16, 17, 99. Close the open items that kept 00, 06, 07 and 12 in `draft` (see each `REVIEW.md`).
- Re-open the filters-and-masks page: module 16 found that it seems to recommend ANSI mode, which the module 02 review says it never did.
- Module 17: Agent Bricks and the Agent Bricks CLI are Beta; Knowledge Assistant and Supervisor Agent are labelled legacy on the pages read; not a bundle resource. Re-check before the book or any release.
- Re-check every `Preview` and `Beta` label before each release; product names change fast.

## 4. Owner decisions
- Licence: decided on 2026-12-28 on the owner's delegation: MIT for code (`LICENSE`), CC BY-NC-SA 4.0 for texts (`LICENSE-CONTENT.md`). The owner may change it.
- Terzine in `docs/CANTI.md` still `draft`: approve or ask for rewrites (weakest by our own score: 03, 05, 11, 16, 17).
- Book (private, outside this repo): chapters decided on 2026-12-28 (12 = 4 stages x 3 operations, plus prologue and epilogue). Open: title, English edition timing, KDP disclosure of AI-generated content, tax and account steps.
- Local housekeeping: rename the folder `Databricks-Academy-new` (close the session first). Done 2026-12-28: global Git identity is ViciusLio. The `delete_repo` scope of the token stays, usable only after the owner's explicit consent.

## 5. Later ideas
- Keep Free Edition compatibility current in `docs/FREE_EDITION.md` whenever the page changes.
- English edition of the book.
