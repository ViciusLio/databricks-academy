# Review: 09-dabs-101

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Method: every URL in `sources.yml`, in slide `src:` and in theory links was re-read live from its official `.md` source on docs.databricks.com (the long pages in full or by section), plus the local CLI v1.14.0 (`databricks bundle schema`, `databricks bundle --help`, `python scripts/validate_bundles.py`, which passes for this lab). Nothing was run against a workspace.
- **Lab not executed.** No profile or workspace was available. "Expected" outputs are unverified wording.
- Result: status `verified`, `lab_tested: false`.

## Counts

| | |
|---|---|
| Claims checked (30 `sources.yml` entries, including 2 added, plus slide/theory/lab statements without an entry) | 41 |
| Confirmed unchanged | 31 |
| Corrected | 9 |
| Removed | 1 |

## Corrections (before -> after)

1. **Presets only in a target (wrong).** Slide 5, quiz Q3 and answer, theory Q3 and the Presets bullet said "presets live inside a target, not at the top level". The configuration reference has a top-level `## presets` section ("Defines bundle deployment presets") and the CLI schema lists top-level `presets`. After: "set per target (`targets.<name>.presets`); the reference also lists a top-level `presets`". Question reworded to "Where can presets be set?". EN and IT.
2. **Production mode "expects run_as and permissions" (incomplete).** The page makes this check conditional: "If you do not use service principals ... validates that the run_as and permissions mappings are specified". Fixed in slide 6 table, slide 12 note, theory (modes bullet, pitfall), lab README step 11, lab comment. The Git branch check applies only if the target sets `git.branch`.
3. **Lab comment was false.** `lab/databricks.yml` said a target-level `permissions` key "is rejected by the CLI v1.14.0 schema". The schema lists `permissions` among target properties and the permissions page documents it. Comment rewritten.
4. **destroy scope.** "jobs, pipelines and artifacts" -> the commands page says "jobs, pipelines, other resources, and artifacts ... permanently". Slide 12, theory pitfall, README step 12. Effect on tables stays "docs do not say".
5. **Literal `Deployment complete!`** was not found on any page read. Removed from the lab README ("the CLI reports that the deployment finished"). `Validation OK!` is on the validate page and stays.
6. **Slide 13 note** said each card maps to documented behaviour. The secrets card is an Academy rule (the settings page recommends the `host` mapping for portability). Note corrected.
7. **Terraform removal in CLI 1.20.0** was "per docs/FACTS.md, not re-checked" on slide 9 and `unchecked` in `sources.yml`. Re-read on the direct engine page: confirmed; "new bundles on 1.3.0+ use direct by default". Slide note and `src:` updated, entry now `confirmed`.
8. **`validate`/`plan` best practice** was presented with a docs link though the page only describes the commands. Labelled "Academy advice".
9. **`sources.yml` environment_version note** ("differs between pages") resolved: the resources page marks `environment_version` as Required. Added a lab note that `"2"` is the docs example and newer versions exist (link to the Environment versions page); no end-of-support date is taught.

Removed: the literal `Deployment complete!` (item 5).

Added to lab README notes: the bundle commands page says to use `--profile` without `--target` to change authentication inside a bundle folder; the lab passes both (the bundle sets no host or profile). Whether the CLI objects is UNVERIFIED.

## Checked and confirmed (no change)

CLI v0.218.0 minimum; "formerly Databricks Asset Bundles"; one databricks.yml; top-level keys; `include`; only one `default: true` target; dev-mode effects (prefix `[dev <short_name>]`, `dev` tag, pipelines development, paused schedules/triggers, concurrent runs, lock off); presets names and precedence over mode; variables keys, `${var.}`, precedence order (verbatim), deploy-time note, "same method for deploy and run"; substitutions list; `root_path` default and "identity"; `files` folder in the tutorial; commands list; deploy default target and flags; `run` flags `--params --no-wait --restart`; run waits unless `--no-wait`; templates list; `environment_key` required for Python tasks on serverless; serverless page recommends an explicit environment version; Free Edition serverless-only and 5 concurrent tasks; `validate` is a syntax check and warns on unknown properties; `--params` error case. Jokes and story lines carry no technical claim. IT matches EN line for line (same line counts, same code spans, URLs and numbers; changed lines edited in both).

## Remaining UNVERIFIED (taught as "check the docs", not as fact)

- Free Edition: whether CLI and bundles work (docs silent).
- What `destroy` does to tables written by the job (docs silent); the lab drops the schemas by hand.
- Whether production mode accepts the top-level `permissions` as "specified" (assumed from wording).
- `bundle plan`: minimum CLI version and any preview label are not on the page; README says "use a recent release".
- Whether passing both `-t` and `--profile` works as the lab does (see note above).
- Exact CLI output wording; run output streaming.
- Lab not executed; the job code (`CREATE SCHEMA`, `saveAsTable` on serverless) was read, not run.
