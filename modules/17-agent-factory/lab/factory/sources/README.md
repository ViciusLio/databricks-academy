# sources/

One file per ingested table. The job `ingest_sources` reads every `*.yml` here and builds the table from synthetic rows.

Fields (all required): `name` (lowercase letters, digits, underscore), `owner`, `description`, `rows` (1 to 10000), `key` (a column name),
`contains_personal_data` (true or false), `columns` (list of `{name, type}`; type is one of `int`, `string`, `double`, `date`).

Agents may add or edit files in this folder. They may not touch anything else (see the rules in `tools/policy_check.py`).
