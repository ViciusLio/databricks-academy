# Review: module 00-welcome

Date: 2026-12-22. Reviewer: independent agent. Method: every URL in sources.yml, slide `src:` and theory links re-read live (WebFetch, passages requested verbatim; long pages were summarised by the fetch tool, so quotes are the tool's quotes).

Counts: 62 claims checked, 53 confirmed, 7 corrected/softened, 0 removed, 2 UNVERIFIED (left as taught-with-caveat).

## Corrections (before -> after)
1. Slide 03 callout (EN/IT): "The CLI steps are the same." -> "The CLI steps are in the install and authentication docs." (no page says company workspaces behave like Free Edition.)
2. Slide 06 macOS (EN/IT): `brew tap` then `brew install` -> `brew tap`, `brew trust databricks/tap`, then `brew install` (install page lists trust as a required step from Homebrew 6.0.0).
3. Slide 07 (EN/IT): "Service principals and CI/CD" -> "Service principals" (auth overview says "OAuth for service principals", nothing on CI/CD).
4. Slide 08 (EN/IT): "The CLI opens the browser" -> "guides you through a browser login" (page: "browser-based login flow"); "token goes to OS secure storage" -> "by default (CLI 1.0.0 and later)" (page: plaintext fallback exists).
5. Theory EN/IT, best practices: secure storage sentence gets "by default ... since CLI 1.0.0".
6. Theory EN/IT, unverified list: "Unity Catalog is not named" -> not named on the Free Edition pages; limits page says one metastore per account.
7. Theory EN/IT, best practices: "Keep names, hosts and catalogs as variables or CLI flags" (attributed to variables page) -> "names and catalogs as bundle variables, per target or with --var" (what the page shows).
Also: slide 12 src gained deployment-modes (mode: dev/prod is explained there, not on settings). Theory step 4 (EN/IT): `--profile` on `auth login` is documented on the auth-commands page (re-read 2026-12-29).

## UNVERIFIED
- `databricks auth login --host ... --profile ...`: the auth-commands page (re-read 2026-12-29) says the command takes a host and a profile name (`--profile`) and shows `auth login --profile my-profile --configure-cluster`. Closed; kept (owner rule: always --profile).
- CLI and bundles on Free Edition: docs silent (taught as "test it").
- Lab: environment_version "2" appears only in a doc example; that group `users` exists and that a task without compute runs serverless were not found on a page.
- Not re-checked: the `default-minimal` "no sample code" wording (tool paraphrase), "releases are frequent" (GitHub API shows v1.30.0, v1.31.0, v1.32.0 on weekly dates: consistent).

## Lab
Not executed against a workspace. `python scripts/validate_bundles.py` ran offline with local CLI v1.14.0: lab `ok`. No host, secret or real data in the lab; all commands carry `--profile <your-profile>`. Keys checked against the pages in sources.yml.

## Status decision
Left `status: draft`, `lab_tested: false`: the auth-login `--profile` and Free Edition CLI points are UNVERIFIED and slide 08 states the former plainly.
