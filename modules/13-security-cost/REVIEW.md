# Independent review: module 13 (security and cost)

Date: 2026-12-22. Reviewer: independent agent (not the author). Method: every URL in `sources.yml`, slide `src:` and theory links was re-fetched live and the relevant passage read; quotes were compared with the text. Pages longer than the fetch window were read in chunks.

Counts (claims = sources.yml entries, 28, plus statements found in slides/theory/lab without an entry): checked about 60, confirmed about 52, corrected 6, removed 1 (an unsupported item inside a claim), UNVERIFIED and labelled 3.

## Corrections (before -> after)
1. Slides/theory EN+IT, `run_as`: "takes `user_name` or `service_principal_name`, not groups" -> top-level and target `run_as` do not support groups; a job's own `run_as` can also take `group_name` (run-as page).
2. Slide 07 EN+IT, budgets: "Creating one needs an account admin" -> account admins create and manage budgets; workspace admins can create budgets scoped to their workspaces via Governance Hub (budgets page).
3. Slide 08 EN+IT: "Records typically show up within 12 hours" -> same plus the serverless page's "up to a 24-hour delay" (the two pages differ, so say so).
4. sources.yml: `system.billing.attributed_cost` "is Beta" -> removed; the pricing page only says `cost` is Beta. Not used in slides.
5. sources.yml: run_as note "groups unsupported" made precise (see 1).
6. sources.yml: claim that secret-scope permission levels READ, WRITE, MANAGE are listed on the permissions page -> not re-verified; only `put-acl ... READ` and a MANAGE sentence are on the scopes page.
7. theory.en/it: "Draft: not yet reviewed" -> reviewed note.

## Confirmed (examples, all read verbatim)
cluster_policies key, "Added in 1.14.0", direct engine only, keys list, `CAN_USE` only, `definition` vs `policy_family_id`; policy rule types, `custom_tags.<tag>`, `defaultValue` and `apply_policy_default_values`; Private Preview of serverless compute policies; Public Preview of serverless usage policies; rate limits Beta; four thresholds; Block usage only when resource type is Unity Gateway; no absolute cap; credits and discounts ignored; billing columns, RETRACTION/RESTATEMENT, sample query; system table privileges; compute selection table; R not supported; secrets wording; service principal roles; bundle permission levels; `bundle.engine: direct` (migration page); job `tags`, `environments`, `environment_version` (page example uses `'2'`); `bundle plan`, deploy, run, destroy exist. No price, DBU or quota appears anywhere (grepped).

## UNVERIFIED (not taught as fact)
- `secret_scope` bundle resource section: the fetch cut the resources page before it; not used by the lab.
- `databricks bundle summary` and the `--var="name=value"` syntax: only seen in a model summary of the bundle-commands page, not verbatim. Standard commands; check `databricks bundle --help`.
- Free Edition: absence of policies, budgets, system tables, secrets, service principals on its limitations page (only "no account console or account-level APIs" and serverless-only are stated). Labelled UNVERIFIED in module.yml and README.
- Whether the job-level `tags` key reaches `system.billing.usage.custom_tags`: not in the docs; the lab already says so.
- Secrets Spark-config page contradicts itself on driver-log redaction (intro says redacted, a later line says not redacted); the module teaches the cautious reading ("not redacted") as a pitfall.

## Lab
Not executed (the reviewer has no workspace or profile). `python scripts/validate_bundles.py` passes for `databricks.yml` (CLI JSON schema, v1.14.0 at the time of authoring). All CLI commands carry `--profile <your-profile>`; no host, secret, client or personal name found. Synthetic data only.

## Status
`status: verified`, `verified_on: 2026-12-22`, `lab_tested: false`. Every claim is confirmed, corrected or removed; the UNVERIFIED items are taught as "check the docs".
