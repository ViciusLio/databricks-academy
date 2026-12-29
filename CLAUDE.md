# Databricks Academy: project rules

Goal: a modular "From Zero to Hero" Academy for Data and AI Engineers on Databricks, developed with Declarative Automation Bundles (DABs,
formerly Databricks Asset Bundles). Bilingual: English default, Italian alongside. Published as HTML decks on GitHub Pages.

## ABSOLUTE ISOLATION RULE (applies to every agent, session and subagent)
- Work ONLY inside this repository. Never open, list, search, read, summarize or mention any other project, folder, repo, session
  transcript or memory (including anything under `~/.claude/projects`, other `Documents\*` folders, or the owner's client work).
- Never use material from other projects as input, inspiration or example, and never refer to its existence, in files, PRs, commits or chat.
- If a task seems to need outside material, stop and ask the owner. Nothing else is a valid source: official docs and this repo only.

## Non-negotiables (owner's working style)
- Other people's content is a hypothesis, not truth (see `docs/VERIFICATION.md`). Verify against live official docs; link them.
- Never invent. Unsure means "check the docs" + link, or leave it out.
- Public repo: synthetic data only. No client names, workspace hosts, tokens, profiles.
- Databricks CLI commands always carry `--profile <your-profile>` as a placeholder. Never read `~/.databrickscfg`.
- Criticizing is not discarding: if a check cannot break a claim, keep it and say so.

## Layout
- `modules/<NN-slug>/`: `module.yml`, `slides.{en,it}.md`, `theory.{en,it}.md`, `sources.yml`, `lab/` (a bundle). Start from `modules/_template/`.
- `site/build.py` + `site/theme.css`: builds Reveal.js decks (owner's navy/azure/gold style), theory pages, index. `python site/build.py --strict`.
- `scripts/validate_bundles.py` (CLI JSON schema), `scripts/check_links.py` (link rot). CI in `.github/workflows/`.
- `docs/CURRICULUM.md` module map, `docs/FACTS.md` verified platform facts shared by all modules.
- Skill: `.claude/skills/academy-module/` is the procedure to write or update a module.

## Writing style
Friendly, concrete, one idea per slide, real use cases, short sentences. Avoid long dashes, AI-sounding triplets and filler.
Each module: hook, concept, hands-on, pitfalls, quiz. Slides stay light; depth goes in the theory page.

## Parallel work
One module per session/worktree; modules never share files. Shared files (`site/`, `docs/`, `scripts/`) change only in dedicated PRs.
