<!-- slide title | eyebrow: 15 - The Return -->
# Sharing: <span class="accent">the way back down</span>

The data and the knowledge leave the tower. Share a gold table, document it, and hand other teams a template.

Note: About 50 minutes. Prerequisites: Unity Catalog (02), medallion gold (06), bundles (09, 10), Genie and dashboards (14). All data is synthetic. The docs pages for Delta Sharing are titled "OpenSharing" today, and the URL paths still say delta-sharing: names move, so say "check the page" when unsure. Facts were read from the live docs on 2026-12-22.

<!-- slide dark | eyebrow: The Return - Canto 6 | src: https://it.wikisource.org/wiki/Divina_Commedia/Paradiso/Canto_I -->
## Canto 6: the way back down

<p class="mission">Veramente quant’io del regno santo<br>ne la mia mente potei far tesoro,<br>sarà ora materia del mio canto.</p>

*Dante, Paradiso, canto I, lines 10 to 12. Gloss (ours): what I could store in my mind of the holy realm will now be the matter of my song.*

<div class="joke" markdown="1">
**Remake:** Quel che serbai nel gold è condiviso:<br>un buon modello per chi viene dopo,<br>ogni colonna ha il suo senso preciso.

*Gloss (ours): What I kept in gold is shared: a good template for whoever comes after, and every column has its precise meaning.*
</div>

Stage: **rubedo**, the reddening. In the tradition, the Work is complete when it returns to the world. Here: sharing what you built.

Note: 20 seconds. The verse was copied from it.wikisource.org (Paradiso I, lines 10 to 12). The remake is ours and carries no technical claim.

<!-- slide dark | eyebrow: 01 - Mission | src: https://docs.databricks.com/aws/en/delta-sharing/ -->
## Sara's mission

<p class="mission">A partner team at DataDevilAngel wants the gold orders table. Sara emails them a CSV every Monday. Another team wants to build its own pipeline "like Sara's", and Sara explains the folder layout out loud, every time, to every person.</p>

<div class="flow" markdown="1">
<span class="step">gold table + a bundle</span><span class="arrow">→</span><span class="step">?</span><span class="arrow">→</span><span class="step gold">people who help themselves</span>
</div>

<div class="joke" markdown="1">
Gigi, the legacy script, volunteers as the company's sharing system. It "shares" by copying the file to three places and forgetting which.
</div>

Note: The scenario is made up. The lesson: sharing is a product of its own (access, docs, a way to start), not a favour done by hand.

<!-- slide light | eyebrow: 02 - Names | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/opensharing/ -->
## One idea, two kinds of recipient

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 🏢 Databricks-to-Databricks
The recipient has a workspace on a Unity Catalog metastore. **No token or credential file**: the shared data appears in their workspace.
</div>
<div class="card" markdown="1">
#### 🌍 Open sharing
Anyone with a client that speaks the protocol. Access through a **bearer token** (credential file plus activation link) or OIDC federation.
</div>
</div>

- The docs now call the platform **OpenSharing**. The `/delta-sharing/` URL paths and some audit event names keep the old name.
- You need a Unity Catalog workspace to **manage** shares and recipients with UC. The FAQ says you do not need UC to share or consume.

<div class="callout tip" markdown="1">
Terms: the **provider** shares, a **share** is the named bundle of assets, a **recipient** is the object that stands for who receives.
</div>

Note: Notebook, volume and AI model sharing are Databricks-to-Databricks only (overview page). Email sharing is Beta: do not teach it as GA.

<!-- slide light | eyebrow: 03 - What | src: https://docs.databricks.com/aws/en/delta-sharing/create-share -->
## What can go in a share?

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📊 Data
Tables and partitions, streaming tables, views, materialized views, metric views, whole schemas.
</div>
<div class="card" markdown="1">
#### 📁 Files and code
Volumes, notebooks, Python UDFs.
</div>
<div class="card" markdown="1">
#### 🧠 AI assets
AI models, Genie Agents and more, per the page.
</div>
</div>

- **One metastore per share.** A share holds assets from only one Unity Catalog metastore.
- You keep the privileges: lose SELECT on a shared table and the recipient loses access.

Note: The list is the one on the create-share page on 2026-12-22 (it also names managed Iceberg tables, foreign tables, agent skills and FeatureSpecs). Recheck before you promise a type: the list grows. Some types need a recipient of the Databricks-to-Databricks kind.

<!-- slide dark | eyebrow: 04 - Watch it happen | src: https://docs.databricks.com/aws/en/delta-sharing/create-share, https://docs.databricks.com/aws/en/delta-sharing/create-recipient, https://docs.databricks.com/aws/en/delta-sharing/grant-access -->
## Four statements

<div class="flow" markdown="1">
<span class="step">CREATE SHARE</span><span class="arrow">→</span><span class="step">ADD TABLE</span><span class="arrow">→</span><span class="step">CREATE RECIPIENT</span><span class="arrow">→</span><span class="step gold">GRANT</span>
</div>

<div class="terminal" markdown="1">
CREATE SHARE IF NOT EXISTS orders_gold_share COMMENT "Gold orders, synthetic";

ALTER SHARE orders_gold_share ADD TABLE main.gold_sales.store_order AS gold_sales.store_order;
</div>
{: .fragment }

<div class="terminal" markdown="1">
CREATE RECIPIENT IF NOT EXISTS partner_team USING ID '&lt;sharing-identifier&gt;';

GRANT SELECT ON SHARE orders_gold_share TO RECIPIENT partner_team;
</div>
{: .fragment }

Note: Syntax is from the three docs pages (create-share, create-recipient, grant-access). SELECT is the only privilege you can grant on a share. The recipient's sharing identifier (cloud:region:uuid) comes from the recipient: `SELECT CURRENT_METASTORE();` on their side. For a token-based open recipient, read the create-recipient page for the exact form: we do not teach it from memory. `AS gold_sales.store_order` exposes the table under a fixed name qualified with a schema (ALTER SHARE page), so the recipient does not see a dev prefix.

<!-- slide light | eyebrow: 05 - Who may | src: https://docs.databricks.com/aws/en/delta-sharing/create-share, https://docs.databricks.com/aws/en/delta-sharing/create-recipient, https://docs.databricks.com/aws/en/delta-sharing/grant-access -->
## Who is allowed to do what

| Step | The docs ask for |
|---|---|
| Create a share | `CREATE SHARE` on the metastore |
| Put a table in | share owner, plus `USE CATALOG`, `USE SCHEMA`, `SELECT` on the table |
| Create a recipient | metastore admin, or `CREATE RECIPIENT` |
| Grant the share | metastore admin, or (`USE SHARE` and `SET SHARE PERMISSION`, or share owner) and (`USE RECIPIENT` or recipient owner) |

<div class="callout tip" markdown="1">
Table history: tables shared from compute on Databricks Runtime 16.2 or above get `WITH HISTORY` by default. Older versions default to `WITHOUT HISTORY`.
</div>

Note: Read the exact privilege sentences on the pages before an audit. Streaming tables: WITH HISTORY has no effect (D2D page).

<!-- slide light | eyebrow: 06 - The other side | src: https://docs.databricks.com/aws/en/opensharing/read-data-databricks, https://docs.databricks.com/aws/en/opensharing/recipient, https://docs.databricks.com/aws/en/delta-sharing/create-share -->
## The recipient mounts it as a catalog

<div class="terminal" markdown="1">
CREATE CATALOG IF NOT EXISTS partner_orders USING SHARE &lt;provider-name&gt;.orders_gold_share;
</div>

- The recipient needs `USE PROVIDER` to see providers and shares, and `CREATE CATALOG`, to create the catalog (or be metastore admin).
- Reading a shared table needs `SELECT`. Users get read access only.
- **Revoking** stops new access: `REVOKE SELECT ON SHARE ... FROM RECIPIENT ...`. Cloud tokens already issued stay valid up to one hour.
- Open-sharing bearer tokens are valid for at most one year, and you can download the credential file only once.

Note: Everything on this slide is from the recipient, read-data-databricks and create-share pages. Audit: sharing events are in the audit log system table (module 12), see the OpenSharing audit page.

<!-- slide light | eyebrow: 07 - Document | src: https://docs.databricks.com/aws/en/comments/, https://docs.databricks.com/aws/en/database-objects/tags -->
## A shared table that explains itself

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📝 Comments
On any securable object and on columns. Anyone with `BROWSE` can read them. Check AI-generated suggestions before you keep them.
</div>
<div class="card" markdown="1">
#### 🏷️ Tags
Key and value on catalogs, schemas, tables, columns and more. Need `APPLY TAG` plus `USE SCHEMA` and `USE CATALOG`, or ownership.
</div>
</div>

<div class="terminal" markdown="1">
ALTER TABLE main.gold_sales.store_order ALTER COLUMN order_total_eur COMMENT 'Total in euro, tax included';
</div>
{: .fragment }

<div class="callout warn" markdown="1">
Saving a comment runs an ALTER command, which can disturb pipelines and jobs reading the table.
</div>

Note: Docs limits for tags: 50 per object, keys and values up to 256 characters. Markdown in a comment renders in Catalog Explorer, not in DESCRIBE output.

<!-- slide light | eyebrow: 08 - Certified | src: https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data, https://docs.databricks.com/aws/en/uc-semantics/domains -->
## "Certified" is a tag, not a stamp

<div class="terminal" markdown="1">
SET TAG ON TABLE main.gold_sales.store_order `system.certification_status` = `certified`;
</div>

- The key is the system governed tag `system.certification_status`. Values: `certified` or `deprecated`.
- You need `ASSIGN` on that governed tag, plus `APPLY TAG`, `USE SCHEMA` and `USE CATALOG`.
- **Domains and subdomains** group assets by business purpose on the Discover page, built on governed tags.

<div class="joke" markdown="1">
A certified table is not the same as a table that has seen a priest. It has seen a data owner.
</div>

Note: The joke carries no claim. Search syntax on the page: `type:table certificationStatus:certified`. Domain REST API is Public Preview, new domains start as draft: say so if you teach domains.

<!-- slide light | eyebrow: 09 - Self-service | src: https://docs.databricks.com/aws/en/genie/, https://docs.databricks.com/aws/en/dashboards/ -->
## For people who do not write SQL

<div class="flow" markdown="1">
<span class="step">documented gold</span><span class="arrow">→</span><span class="step">Genie Agent</span><span class="arrow">→</span><span class="step gold">a manager who answers herself</span>
</div>

- **Genie One** lets business users explore AI/BI dashboards and data. **Genie Agents** are set up by data teams.
- Dashboards: published AI/BI dashboards are the other self-service path.
- Everything about Genie, metric views and dashboards is **module 14**. Do not repeat it here: link it.

<div class="callout tip" markdown="1">
Good comments help twice: Genie reads them, and so does the next engineer.
</div>

Note: Beatrice, in our story, is Genie. The story is framing: the facts are on the Genie page. Genie Agents can also appear in the list of shareable assets (create-share page): check the page for conditions.

<!-- slide light | eyebrow: 10 - Bundles | src: https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## What a bundle can deploy for sharing

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### ✅ In a bundle
`jobs` that build the table, `schemas`, `volumes`, `dashboards`, `genie_spaces`, `genie_agents`.
</div>
<div class="card" markdown="1">
#### 🖱️ SQL, UI, CLI
Shares, recipients, grants on shares. No `share` or `recipient` resource key is in the resources list on 2026-12-22.
</div>
</div>

- So the lab keeps the share statements in a **SQL file**, versioned next to the bundle, run by a person or a job.
- Before you rely on a key, ask the CLI: `databricks bundle schema`.

Note: The resource list was re-read on 2026-12-22 (44 keys, see docs/FACTS.md). The `catalogs` resource has fields for an OpenSharing catalog (provider and share names) according to a summary of the page: UNVERIFIED, not taught. Direct engine requirements for some keys: module 10 and 14.

<!-- slide light | eyebrow: 11 - Templates | src: https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
## Write the layout down once

<div class="flow" markdown="1">
<span class="step">databricks_template_schema.json</span><span class="arrow">+</span><span class="step">template/</span><span class="arrow">→</span><span class="step gold">bundle init</span>
</div>

<div class="terminal" markdown="1">
$ databricks bundle init &lt;path-or-git-url-of-your-template&gt; --profile &lt;your-profile&gt;
</div>
{: .fragment }

- Custom templates use Go templating. The schema file asks the questions (properties, defaults, messages).
- A Git URL needs the schema file at its root.
- Admins can point a workspace folder at custom templates (Settings, Development).

Note: Syntax from the templates page. Details of module 10 (templates) are not repeated. Flags such as `--branch` or `--output-dir` are not on that page: check `databricks bundle init --help` before teaching them.

<!-- slide light | eyebrow: 12 - People | src: https://docs.databricks.com/aws/en/dev-tools/ci-cd/, https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews -->
## The human part (our practice)

<div class="cards" markdown="1">
<div class="card" markdown="1">
#### 📖 Runbook
One page: what the job does, who owns it, what to do at 3 a.m.
</div>
<div class="card" markdown="1">
#### 🧭 Onboarding
New joiner: `bundle init` from the template, deploy to dev, open a PR.
</div>
<div class="card" markdown="1">
#### 👀 Peer review
Changes to bundles and shares go through a pull request.
</div>
</div>

- These three are **our recommendation**, not a docs rule. The docs cover the tools: CI/CD with bundles (module 11) and pull request reviews on GitHub.

<div class="joke" markdown="1">
The best runbook is the one that Gigi cannot delete, because Gigi cannot read.
</div>

Note: Be honest in class: the human practices are opinion. The docs facts are only the CI/CD page and the GitHub review page.

<!-- slide light | eyebrow: 13 - Pitfalls | src: https://docs.databricks.com/aws/en/delta-sharing/create-share, https://docs.databricks.com/aws/en/comments/, https://docs.databricks.com/aws/en/database-objects/tags -->
## Where Sara got burned

- **Dropped her own SELECT** on the table: the recipient lost access too.
- **Revoked a share** and assumed it was instant: issued cloud tokens live up to an hour.
- **Cross-metastore share:** a share holds one metastore only.
- **Typo in a comment** saved on a busy table: an ALTER ran under a live job.
- **Tag key with a dash:** the docs forbid some characters in keys.
- **Wrote the template once** and never ran `bundle init` on it. The first user found the bug.

Note: Each item maps to a claim in sources.yml. The last bullet is our practice, not a docs rule.

<!-- slide light | eyebrow: 14 - Quiz | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/delta-sharing/grant-access -->
## Mini quiz

1. What is the difference between a Databricks-to-Databricks recipient and an open one?
2. Which is the only privilege you can grant on a share?
3. How many metastores can one share draw from?
4. Which tag key marks a table as certified?
5. Does the resources page list a bundle key for shares?

<div class="callout tip" markdown="1">
Answers on the next slide. Try first.
</div>

<!-- slide light | eyebrow: 15 - Quiz | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/delta-sharing/grant-access, https://docs.databricks.com/aws/en/data-governance/unity-catalog/certify-deprecate-data, https://docs.databricks.com/aws/en/dev-tools/bundles/resources -->
## Quiz answers

1. D2D needs a Unity Catalog workspace and no token. Open uses a bearer token or OIDC federation.
2. `SELECT`.
3. One.
4. `system.certification_status`, value `certified`.
5. No (checked 2026-12-22): shares and recipients live in SQL, UI and CLI.

Note: Question 5 is time sensitive: re-open the page and the bundle schema before you answer in a class.

<!-- slide dark | eyebrow: 99 - Badge | src: https://docs.databricks.com/aws/en/delta-sharing/, https://docs.databricks.com/aws/en/dev-tools/bundles/templates -->
<div class="badge-slide" markdown="1">
### 🏅 Badge unlocked: Bridge Builder
- You can create a share, a recipient and a grant in SQL.
- You can document and certify a data product as the docs describe.
- You can hand other teams a bundle template.
- Next: the lab and the theory page.
</div>
