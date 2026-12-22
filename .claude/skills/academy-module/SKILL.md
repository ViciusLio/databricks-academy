---
name: academy-module
description: Write, update or verify one module of the Databricks Academy (slides EN+IT, theory recap, DAB lab, sources). Use whenever the task is to create or refresh a modules/NN-slug/ folder, or to fact-check one against the official Databricks docs.
---

# Academy module procedure

Read `CLAUDE.md`, `docs/VERIFICATION.md`, `docs/CURRICULUM.md`, `docs/FACTS.md` first. Work only inside your `modules/<id>/`.

## 1. Research (live docs only)
Use WebSearch/WebFetch restricted to official domains (docs.databricks.com, learn.microsoft.com/azure/databricks, github.com/databricks).
Note the current product names and any renames. Fill `sources.yml` as you read: claim, url, checked_on.

## 2. Design (before writing)
Fix in `module.yml`: title, summary ("after this module you can..."), level, prerequisites, duration (30-60 min), free_edition (check the docs).
Plan 12-18 slides: hook with a real scenario, 3-5 concepts, a live-coding/lab section, pitfalls, recap, mini quiz.

## 3. Write
- `slides.en.md` first, then `slides.it.md` (same structure, natural Italian, technical terms stay English). Format: see `site/build.py` docstring
  and `modules/_template/`. Every non-title slide needs `src:` official links. Speaker notes via `Note:`.
- `theory.{en,it}.md`: best practices, tools/connectors, pitfalls, quiz with answers, official links after each claim.
- `lab/`: a minimal bundle (`databricks.yml`, `resources/`, `src/`) plus README with numbered steps and expected output. Synthetic data, variables
  for catalog/schema, targets dev/prod, commands with `--profile <your-profile>`.
- Style: examples before definitions, small steps, light humour allowed, no hype, no long dashes.

## 4. Check
`python site/build.py --strict`, `python scripts/validate_bundles.py`, `python scripts/check_links.py`. Then request an independent review
(another agent re-opens every URL and re-checks every claim). Set `status: verified` + `verified_on` only after the reviewer signs off.

## 5. Deliver
Commit on your branch, one PR per module, PR body lists: claims count, anything unverified or removed, Free Edition result.
