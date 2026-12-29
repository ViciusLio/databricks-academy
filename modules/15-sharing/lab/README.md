# Lab: share a gold table and publish a team template

You will build a **synthetic** DataDevilAngel gold table with a bundle job, document and tag it, share it with a share and a recipient (SQL), and
turn a bundle layout into a template other teams start from with `databricks bundle init`. Nothing here is real data. Every command that talks to a
workspace carries `--profile <your-profile>`: replace the placeholder with a profile you created yourself (module 00). Never commit a host, token,
secret or workspace id.

## Prerequisites
- Databricks CLI and a profile (modules 00 and 09). Unity Catalog workspace, a catalog you may write to, and a SQL warehouse or compute for the SQL files.
- The **base bundle** deployed first (`base/` in the repo root, README there): it creates the schema `gold_sales`. This lab only uses it.
- Optional: `academy.config.yml` and `python scripts/academy_config.py --apply` (repo root) so you do not type `--var` for catalog and prefix.
- Privileges: `CREATE SHARE` and `CREATE RECIPIENT` (or metastore admin) for steps 6 to 8, per the create-share and create-recipient pages.
- A recipient: a **sharing identifier** from a colleague (they run `SELECT CURRENT_METASTORE();` in their workspace). Without one, stop after step 6
  and read the docs for the recipient side. Tested: `CREATE RECIPIENT` with the sharing identifier of your OWN metastore works and `GRANT SELECT ON SHARE` too (log row 35), but you will not see anything on the recipient side: `SHOW PROVIDERS` stays empty, so step 8 needs a second metastore.
- Free Edition: the Free Edition limitations page does not mention sharing at all (silent), and says Free accounts cannot become Marketplace providers.
  Tested 2026-12-29 on a personal Free Edition workspace: `CREATE SHARE`, `ALTER SHARE ... ADD TABLE`, `CREATE RECIPIENT` and `GRANT` all worked (log row 35). `ADD TABLE` needed `USE CATALOG` and `USE SCHEMA` granted to you first (step 6).

## Steps
1. `cd modules/15-sharing/lab`. Read `databricks.yml`, `resources/gold_job.yml`, `src/build_gold.py`. Note the table and column `COMMENT`s, and the schema: the table to share is `gold_sales.store_order` (the [naming standard](../../../docs/NAMING_STANDARD.md): layer schema `gold_sales`, `dev_` in front in dev, no user name).
2. Validate: `databricks bundle validate -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: `Validation OK!`.
3. Deploy: `databricks bundle deploy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected: the deploy ends without an error (older CLI versions print `Deployment complete!`; CLI 1.14 did not in our first test).
4. Run: `databricks bundle run build_gold -t dev --profile <your-profile> --var="catalog=<your-catalog>"`. Expected log line:
   `Built store_order (500 rows) in <your-catalog>.dev_gold_sales`. (Seen in a real run, log row 35.)
5. Open `sql/01_document.sql`, replace `<catalog>` and `<schema>` (`dev_gold_sales`), run it in the SQL editor. Then open the table in Catalog Explorer:
   the comment and the four proposed tags (`domain`, `owner`, `classification`, `pii`) are visible. The certified tag may fail without `ASSIGN` on the governed tag: read the error, it is the docs' rule in action.
6. Open `sql/02_share.sql`, replace the placeholders, run the first two statements (`CREATE SHARE`, `ALTER SHARE ... ADD TABLE ... AS gold_sales.store_order`). The `AS` clause gives the table a fixed name in the share, so the recipient does not see your `dev_` prefix. Check the share in Catalog Explorer. If `ADD TABLE` fails with `PERMISSION_DENIED ... grant yourself USE_CATALOG / USE_SCHEMA` (it did on Free Edition), run `GRANT USE_CATALOG ON CATALOG <your-catalog> TO `<you>`;` and `GRANT USE_SCHEMA ON SCHEMA <your-catalog>.dev_gold_sales TO `<you>`;` and retry. Take those two grants away again at the end (`REVOKE`).
7. With a colleague's sharing identifier, run `CREATE RECIPIENT` and `GRANT SELECT ON SHARE`.
8. On the recipient's side, they run `sql/03_recipient_side.sql` (they replace `<provider-name>`). Expected: four rows (one per city) whose counts add up to 500. **UNVERIFIED:** that the recipient sees the table as `partner_orders.gold_sales.store_order` is read from the `AS` clause description (the name can be qualified with a schema name), not tested.
9. Try `REVOKE`, ask the recipient to query again, and read what the docs say about already issued cloud tokens (up to one hour).
10. Template: `cd team-template`. Read `databricks_template_schema.json` and the `template/` folder. From an empty folder elsewhere run
    `databricks bundle init <path-to-team-template> --profile <your-profile>`. Expected: it asks for `project_name` and `catalog` and prints the success message.
    Then `databricks bundle validate --profile <your-profile>` inside the new folder.
11. Put the template in its own Git repository, root = the folder with `databricks_template_schema.json` (the docs require it at the root for a Git URL),
    and run `bundle init` with that URL. Add a short runbook to the generated README and open a pull request for review.
12. Clean up: delete the share and the recipient (Catalog Explorer, or SQL as the owner: `DROP SHARE IF EXISTS orders_gold_share;` and `DROP RECIPIENT IF EXISTS partner_team;`, before the `DROP SCHEMA`; `DROP SHARE` and `DROP RECIPIENT` need the owner, and `IF EXISTS` avoids an error if they are already gone), `databricks bundle destroy -t dev --profile <your-profile> --var="catalog=<your-catalog>"`,
    then drop the table you built (destroying this lab removes only the job; the table stays in `dev_gold_sales`, a schema of the base bundle shared with other labs): `DROP TABLE IF EXISTS <catalog>.dev_gold_sales.store_order;`. Destroy the base bundle last, when you are done with the whole Academy.

## Notes
- "Expected" outputs come from the docs and the code, except where a step says it was seen in a real run (log rows 25 and 35). Not run: the recipient side (step 8, needs a second metastore).
- Shares and recipients are not bundle resources (no such key in the resources page on 2026-12-22), so they live in `sql/`.
- The template folder is not validated by `scripts/validate_bundles.py` (its files are Go templates, not valid YAML until rendered). The
  lab bundle in this folder is.
- Drop and delete syntax for shares and recipients is not taught from memory here: check the docs.
