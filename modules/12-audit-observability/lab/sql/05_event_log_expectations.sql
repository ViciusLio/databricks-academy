-- Expectation metrics from the pipeline event log, all updates together.
-- Replace <pipeline-id> with the id shown by `databricks bundle summary`. Not executed by the author.
SELECT row_expectations.dataset, row_expectations.name,
       SUM(row_expectations.passed_records) AS passing,
       SUM(row_expectations.failed_records) AS failing
FROM (
  SELECT explode(from_json(details:flow_progress:data_quality:expectations,
         'array<struct<name: string, dataset: string, passed_records: int, failed_records: int>>')) AS row_expectations
  FROM event_log('<pipeline-id>')
  WHERE event_type = 'flow_progress'
)
GROUP BY row_expectations.dataset, row_expectations.name;
