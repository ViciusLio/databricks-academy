# Review: module 04, Ingestion and connectors

- Date: 2026-12-22
- Reviewer: independent agent (not the author)
- Method: every URL in `sources.yml`, in slide `src:` and in theory was re-fetched live (raw page text) and the cited section read. Extra pages opened to settle the author's assumptions: serverless compute limitations, CREATE VOLUME reference, volume-files page, delta/update-schema, bundle resources reference.
- Lab: **not executed** (no workspace, no profile). `python scripts/validate_bundles.py` passed on `lab/databricks.yml` (it ran fine here; the author's note about a crash on `\p{...}` regex classes was not reproduced). Python and SQL in the lab were compared with the docs only.

## Counts
| Checked | Confirmed | Corrected | Removed | Still UNVERIFIED |
|---|---|---|---|---|
| 46 | 36 | 10 | 0 (two unsupported phrases were replaced by what the page says) | 4 (none taught as fact) |

## Corrections (before -> after; EN and IT kept in step)
1. Map slide: "Managed connectors ... Least code" -> "Most automation, for supported sources". Page: managed connectors "offer even more automation".
2. Map slide: Structured Streaming "Most control. You own checkpoints, triggers, code." -> "Most customizable. You write the code." Page: layers ordered "from most customizable to most managed"; nothing on checkpoints or triggers.
3. COPY INTO table: Schema changes "manual care" -> "not as strong (docs)". Page: Auto Loader "provides better primitive data types around schema inference and evolution"; "manual care" is not stated.
4. Detection slide: "Start simple, switch when listing gets slow or costly." -> "The docs recommend moving from directory listing to file events." The old line contradicted the page, which recommends file events for most workloads.
5. Kafka: "Needs `kafka.bootstrap.servers` and `subscribe`" -> "... and one of `subscribe`, `subscribePattern`, `assign`" (Kafka page).
6. Pitfalls callout: "Checkpoint or schema folder inside the source folder ... you reprocess or break the stream" -> checkpoint and schema go in a Unity Catalog managed location, never nested under the table directory (UC page), do not delete by hand because they hold the stream's state. The "inside the source folder" claim was the author's inference and is no longer stated as a doc rule; the note says which part is inference.
7. Quiz Q3: "Which mode never changes the schema and never fails the stream?" had two right answers (`rescue` and `none`, both on the page). Now asks for the mode that also puts new columns in the rescued data column.
8. Theory best practice 7: "retries on the task (our advice, not a docs rule)" -> the docs do recommend running Auto Loader streams from Lakeflow Jobs so they restart automatically (schema page).
9. Theory best practice 8: "Never full-refresh" -> "Avoid" (docs: "not recommended", it truncates existing data).
10. Lab README honesty note and `sources.yml` row (was `unchecked`): `trigger(availableNow=True)` is recommended on serverless (compute/serverless/limitations), `.writeStream.option("mergeSchema","true")` with Auto Loader is shown on delta/update-schema, `CREATE VOLUME IF NOT EXISTS` is on the CREATE VOLUME reference, `os.mkdir` on a `/Volumes` path is on the volumes page. The note now says that; the job itself was still not run.
Additions (caveats, not corrections): Notes on the pipeline slide (`read_sqs` needs a recent pipeline channel, DBR 19+ per the page) and the schema slide (`read_files` infers exact types by default, patterns page; patterns page added to `src:`).

## Confirmed (examples, read verbatim)
Three layers and "start with the most managed layer" (ingestion/); Lakeflow Connect types, Zerobus, community connectors without SLAs, no Beta/GA labels (overview); Auto Loader `cloudFiles`, formats, sources, RocksDB checkpoint and exactly-once (auto-loader/); COPY INTO retriable and idempotent, "recommends streaming tables", thousands vs millions, subset reload easier with COPY INTO (copy-into, cloud-object-storage); streaming tables and `read_files`, refresh appends new rows only, FULL warning, dedicated serverless pipeline (ldp/dbsql/streaming, read_files); pipelines recommendations, external locations, read_kafka/read_pubsub/read_sqs (ldp/load); schema: `schemaLocation`, 50 GB or 1000 files, `_schemas`, strings for JSON/CSV/XML, five evolution modes and defaults, type widening Public Preview DBR 16.4+, `_rescued_data` content and `rescuedDataColumn`, `schemaHints` example (schema); directory listing default, file events recommended, S3/ADLS/GCS DBR 14.3+, volumes: listing yes, notifications without file events no (file-detection-modes); UC: standard/dedicated, DBR 11.3+, managed locations (unity-catalog); SFTP: extends Auto Loader, DBR 17.3+, PEM recommended, not in COPY INTO/spark.read/dbutils.ls (sftp); Kafka binary key/value, `Trigger.AvailableNow` (kafka); federation: read-only, JDBC pushdown vs catalog federation, steps, Lakeflow Connect for volume and latency, ad hoc and proof of concept (query-federation); volume path format, managed default (volumes); Free Edition: serverless only, 5 concurrent tasks, CDC connectors excluded (limits). Lab YAML keys match the bundle reference; production mode needs run_as and permissions.
Stories and jokes (Gigi, angel or devil) carry no technical claim.

## Remaining UNVERIFIED (none taught as fact)
1. `free_edition: partial`: Free Edition pages do not mention Auto Loader, volumes, Kafka, SFTP, CLI or bundles. Flagged as a hint everywhere.
2. Lab expected output (150, 300 rows, the `UnknownFieldException` on batch 3, the `_rescued_data` blob for `coupon_code`, no reprocessing when batch 1 is landed again with identical file names): derived from the code and the docs, not run. Whether rewritten files with the same name are skipped relies on the default of not reprocessing modified files.
3. Whether JSON `null` values for `coupon_code` in batch 2 are rescued or not.
4. `inferColumnTypes` default `false`: implied by the schema page ("infers all columns as strings" by default); no page read states the literal default.

## Status
`status: verified`, `verified_on: 2026-12-22`, `lab_tested: false`. Reason: every claim in slides, theory and lab text is confirmed, corrected or removed; remaining unverified items are labelled or not taught.
