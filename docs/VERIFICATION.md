# Verification protocol (no invented facts)

Principle: every technical statement is a hypothesis until checked against the **official Databricks docs, read live**
(`docs.databricks.com`, `learn.microsoft.com/azure/databricks`, `github.com/databricks/*`). Memory, blog posts, forum answers and
AI-written notebooks (including ours) are NOT sources. Today's docs may differ from model knowledge: product names and CLI flags
change (e.g. Databricks Asset Bundles is now called Declarative Automation Bundles in the docs).

## Per module, in this order
1. Fetch the relevant official pages (WebFetch/WebSearch with allowed domains). Write what you read into `sources.yml`:
   one entry per claim: `claim`, `url`, `checked_on`, `status`.
2. Write slides/theory using ONLY confirmed claims. Each content slide carries `src:` links (build enforces official domains).
3. Code: every `databricks.yml` must pass `python scripts/validate_bundles.py` (CLI JSON schema). SQL/Python snippets must be
   checked against the docs' syntax; if you cannot run them, say so in `sources.yml` (`status: confirmed`, note "not executed").
4. Where something is uncertain, say "check the docs" with the link. Never fill a gap with plausible text.
5. **Independent review**: a second agent (not the author) re-opens every URL and re-checks each claim; disagreements are fixed or the
   claim removed. Only then set `status: verified` and `verified_on` in `module.yml`.
6. Run `python site/build.py --strict` and `python scripts/check_links.py`.

## Red flags to reject
Invented option names or limits, numbers without a source (prices, quotas, DBU rates), "always/never" rules the docs do not state,
screenshots-in-prose of UI that may have changed, version numbers copied from memory.

## Conventions for labs
- Synthetic data only (generated in the lab or Databricks sample datasets); never client data or names.
- No hard-coded workspace host, profile or secret. Commands always show an explicit placeholder: `--profile <your-profile>`.
  Never read `~/.databrickscfg`.
- Targets: `dev` (development mode) and `prod`; catalog/schema names are bundle variables.
