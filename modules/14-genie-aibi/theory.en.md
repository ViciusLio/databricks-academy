# Theory recap: Genie & AI/BI

Recap page for module 14. Every factual claim is followed by a link to the official docs, read on 2026-12-22. What is **our** opinion is marked as such. Product names change fast: this is a snapshot, re-open the pages before you teach it.

## Key concepts

**The family.** Genie is the Databricks AI experience for users. Its members: Genie One (simplified interface for business users), Genie Agents (domain-specific environments where data teams set up trusted data, metrics and business rules) and Genie Code (AI coding and data assistant for developers). ([Genie](https://docs.databricks.com/aws/en/genie/))

**The rename.** Genie Spaces are now called Genie Agents; the docs say the capabilities are unchanged. ([July 2026 release notes](https://docs.databricks.com/aws/en/release-notes/product/2026/july), [Genie Agents](https://docs.databricks.com/aws/en/genie-agents/))

**AI/BI.** The AI/BI section describes a business intelligence solution built from AI/BI dashboards, Genie Agents, Unity Catalog semantics and Genie One. The docs call dashboards and Genie Agents two complementary experiences. ([AI/BI](https://docs.databricks.com/aws/en/ai-bi/), [AI/BI concepts](https://docs.databricks.com/aws/en/ai-bi/concepts))

**What a Genie Agent needs.** Datasets registered to Unity Catalog, plus example SQL, SQL expressions and text instructions curated by the data team. It requires a pro or serverless SQL warehouse. ([Genie Agents](https://docs.databricks.com/aws/en/genie-agents/), [Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))

**Metric views.** A metric view separates measure definitions from dimensions: a metric is defined once and queried by any available grouping. Create syntax: `CREATE VIEW ... WITH METRICS LANGUAGE YAML AS $$ ... $$`. Top-level YAML fields include `version`, `source`, `filter`, `joins`, `fields` (alias `dimensions`) and `measures`. ([Metric views](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [Create](https://docs.databricks.com/aws/en/uc-semantics/metric-views/create), [YAML reference](https://docs.databricks.com/aws/en/uc-semantics/metric-views/yaml-reference))

**Querying them.** Measures must be evaluated with `MEASURE`, and `SELECT *` is not supported. They work from SQL editors, notebooks, dashboards, Genie Agents, alerts and JDBC/ODBC. ([Query a metric view](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query))

**Dashboards.** AI/BI dashboards have AI-assisted authoring, draft collaboration and publishing, and are manageable with Declarative Automation Bundles. ([Dashboards](https://docs.databricks.com/aws/en/dashboards/))

**Bundle resources.** The resources page lists `dashboards`, `genie_spaces` and `genie_agents` (YAML keys). `genie_agents` fields include `display_name`, `warehouse_id`, `definition`; `genie_spaces` takes `warehouse_id` and either `serialized_space` or `file_path`. Both Genie keys need the direct deployment engine. The page marks `genie_agents` as added in CLI 1.29.0 and `genie_spaces` in 1.3.0 (re-read on the page on 2026-12-22). The page does not say which Genie key replaces the other. ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))

**Generate.** `databricks bundle generate` has `dashboard` and `genie-space` subcommands that create resource YAML plus the definition file from an existing object. Deploying a bundle that includes generated config creates a new resource unless you bind the existing one (`--bind` is listed for `generate dashboard`, not for `generate genie-space`; the page also names `bundle deployment bind`). For dashboards, `--force` overwrites a dashboard changed in the workspace after the last deploy; without it the deploy fails. ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands))

## Best practices

1. **Document gold in Unity Catalog.** Table and column descriptions are critical for Genie accuracy; clear column names help; check AI-generated descriptions. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
2. **Keep the desk small.** Up to 50 tables, views or metric views per agent are allowed, but five or fewer is the advice; hide unneeded columns. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up), [Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
3. **Pre-join with views or metric views** to resolve column ambiguity. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
4. **Define each business metric once** in a metric view so dashboards and Genie share it. ([Metric views](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [Query](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query))
5. **Measure quality with benchmarks.** The docs treat at least five benchmark questions and 80% correct on the latest full run as readiness. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))
6. **Check permissions.** End users need SELECT on attached tables and CAN VIEW or CAN RUN on the agent. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))
7. **Mind row filters and masks.** A row filter excludes the whole table from prompt matching; a column mask only the masked columns. ([Tune quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality))
8. **Use a serverless SQL warehouse** for performance, as the docs recommend. ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up))
9. **Generate, do not hand-write,** the dashboard and Genie definition files, and review them in Git. (Our practice; commands in [bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands))
10. **Dashboards: know the limits.** 15 pages, 100 datasets, 100 widgets per page, 100,000 table rows rendered. ([Dashboard limits](https://docs.databricks.com/aws/en/dashboards/limits))

## Limits and cost (as stated on 2026-12-22)

- Genie One and Genie Agents usage by users is free through January 31, 2027; service principals are excluded and billed. Genie Code is pay-as-you-go with a per-user free monthly allowance. Pricing after that date is not stated. ([Genie](https://docs.databricks.com/aws/en/genie/), [July 2026 release notes](https://docs.databricks.com/aws/en/release-notes/product/2026/july))
- Per agent: 100 instructions, 200 knowledge store snippets ([Tune quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality)), 200,000 conversations, 10,000 messages per conversation ([Set up](https://docs.databricks.com/aws/en/genie-agents/set-up)).
- Prompt matching: up to 120 columns, 1,024 distinct values per column, 127 characters per value. ([Tune quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality))

## Common pitfalls

- Cryptic names and no comments: Genie works from what you give it. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
- Too many tables in one agent. ([Best practices](https://docs.databricks.com/aws/en/genie-agents/best-practices))
- `SELECT *` or a bare column instead of `MEASURE()` on a metric view. ([Query](https://docs.databricks.com/aws/en/uc-semantics/metric-views/query))
- `bundle generate` then deploy without binding: a new object appears. ([bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands))
- Using a Genie key your CLI does not know: upgrade the CLI first. ([Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources))
- Quoting a price or a free-usage date from memory. Re-read the Genie page. ([Genie](https://docs.databricks.com/aws/en/genie/))

## Quiz (5 questions, answers at the bottom)

1. What replaced the name "Genie Spaces"?
2. Which function must queries on a metric view use for measures?
3. How many tables, views or metric views may an agent hold, and what is the advised size?
4. Which two commands generate bundle files from an existing dashboard and an existing Genie agent?
5. Until when is Genie One and Genie Agents usage free for users, and who is excluded?

**Answers.** 1) Genie Agents. 2) `MEASURE`. 3) Up to 50; five or fewer advised. 4) `databricks bundle generate dashboard` and `databricks bundle generate genie-space`. 5) Through January 31, 2027; service principals are excluded.

## Official sources
- [Genie](https://docs.databricks.com/aws/en/genie/), [Genie Agents](https://docs.databricks.com/aws/en/genie-agents/), [AI/BI](https://docs.databricks.com/aws/en/ai-bi/)
- [Metric views](https://docs.databricks.com/aws/en/uc-semantics/metric-views/), [Dashboards](https://docs.databricks.com/aws/en/dashboards/)
- [Bundle resources](https://docs.databricks.com/aws/en/dev-tools/bundles/resources), [bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands)
