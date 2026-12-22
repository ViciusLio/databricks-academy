# Review: module 11 (CI/CD with GitHub Actions)

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Lab executed: NO. The reviewer has no workspace, no profile and no GitHub repository. Only `python -m pytest -q` in `lab/` was run locally (4 passed) and `python scripts/validate_bundles.py` (ok for `databricks.yml`).
- Result: `status: verified`, `lab_tested: false`.

Method: every source page was re-fetched live; the sections holding each claim were read (long pages were read in parts; where a part came back only as a summary it is marked below).

## Counts
Claims checked: 47 (33 `sources.yml` entries plus 14 statements found in slides, theory and lab that had no entry). Confirmed: 38. Corrected: 8. Removed: 1. Unverified, not taught as fact: see below.

## Corrections (before -> after)
1. Slide 06 EN/IT: "An OAuth secret lives at most 365 days" -> "Secret lifetime limits change on dated rules in 2027: check the page". The OAuth M2M page says the 365 day maximum applies to all accounts from 15 March 2027; until then up to 730 days. On 2026-12-22 the old text was wrong.
2. Theory EN/IT, OAuth M2M bullet: "each valid up to 365 days" -> maximum 365 days and 14-day default on dated rules, longer maximum until 15 March 2027 for existing accounts. `sources.yml` entry aligned.
3. Slide 06 EN/IT, personal token card: "Legacy." removed (the cited pages recommend OAuth M2M over PATs but do not call PATs legacy).
4. Slide 05 notes EN/IT and `sources.yml`: "v1.32.0 was the latest release seen" -> "v1.32.0 is the tag used in the README examples; latest release not confirmed" (the Releases list did not render).
5. Slide 05 notes EN/IT: "docs build_jar example" -> "docs JAR example" (comment "Pin to a specific version" confirmed on `setup-cli@v1.23.0` line).
6. Theory EN/IT, pipeline tests: "Beta enabled for your workspace" -> "enabled by your account team" (page wording).
7. Theory EN/IT, bundle validate: "so give the job an identity" -> marked as our reading of the sample output.
8. `lab/README.md` step 4 and `sources.yml`: added a note that the bundle-commands page says to use `--profile` and not `--target` when overriding authentication from inside the bundle folder; the lab combines `--profile` with `-t dev` (untested), with a fallback.
9. `sources.yml`: environment protection rules for private repos "Pro, Team or Enterprise" -> "Pro or Team" (Enterprise is not named on the page).

## Removed
- "Legacy" label on personal access tokens (see 3).

## Confirmed (highlights)
Recommended approach and flow (ci-cd, flows pages); trunk-based and versioned artifacts; setup-cli forms `@main`, `@tag`, `with: version`; GitHub Actions page is Public Preview and `databricks pipelines test` is Beta (CLI v1.27.0+); bundle validate/plan/deploy flags (`--auto-approve`, `--force`, `--force-lock`, `--fail-on-active-runs`), `root_path` identity; `DATABRICKS_BUNDLE_TARGET`; federation policy command and JSON shape; issuer, audience and Environment recommendations; `id-token: write`; `DATABRICKS_AUTH_TYPE: github-oidc` listed in env-vars; the CLI fetches and exchanges the token itself; exact subject match; numeric-ID format ("on or after" on the Databricks page, "after" on the GitHub page); not on GitHub Enterprise Server (both pages); `pull_request` sub only without an environment; required reviewers up to 6, one approval, prevent self-review, nonexistent environment is created without rules; five OAuth secrets, 90-day deletion; `BUNDLE_VAR_` precedence; production mode and `run_as`; Free Edition "No access to the account console or account-level APIs"; no token in the workflow body (service-principals page).

## UNVERIFIED (none is taught as fact)
- Boundary day 2026-07-15: Databricks says "on or after", GitHub says "after". The module already says to read the real token's `sub`.
- Free Edition cannot create the federation policy: inference from "no account-level APIs", flagged in text.
- GitHub Actions syntax (`concurrency` string form, job-level `environment`) was confirmed only through a model summary of the workflow-syntax page; `permissions: id-token: write`, `defaults.run.working-directory`, `on.push/pull_request.branches` were read verbatim. Action tags `actions/checkout@v4`, `actions/setup-python@v5` are not on any page we fetched.
- `bundle validate` needs an identity: our reading of the sample output, labelled so.
- Whether `--profile` together with `-t dev` is accepted: untested (see correction 8).
- Python 3.10+ in the lab README is the lab's own requirement, not a docs claim.
- Output samples in slides and README are illustrative, not captured.
