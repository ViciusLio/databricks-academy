# Base bundle

Creates the shared layer schemas of the Academy once: `landing`, `bronze`, `silver`, `gold_shared`, `gold_sales`
(with the prefix `dev_` in dev). Module bundles write into them by name.

1. Fill `academy.config.yml` (copy `academy.config.example.yml` from the repo root), then `python scripts/academy_config.py --apply`.
2. `databricks bundle deploy -t dev --profile <your-profile>` from this folder.
3. Deploy and run the modules you want.
4. When you are completely done: destroy the modules first, then this bundle last. Destroying it deletes the schemas **and every table inside them**.

Why a separate bundle: two bundles that declare the same schema fail with `SCHEMA_ALREADY_EXISTS`
(see [the design page](../docs/DESIGN_MODULAR_BUNDLES.md)). The schema names come from variables, so a renamed layer in
`academy.config.yml` is used here and by the modules.

Adding a gold domain: add a variable and a resource in `resources/schemas.yml` (the file cannot loop over a list).
