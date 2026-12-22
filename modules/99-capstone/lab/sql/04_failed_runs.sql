-- Job runs that ended in a failure-like state in the last 7 days.
-- result_state is only set on the row that ends a run, so filter on NOT NULL.
SELECT workspace_id, job_id, run_id, result_state, termination_code, period_end_time
FROM system.lakeflow.job_run_timeline
WHERE period_start_time >= current_date() - INTERVAL 7 DAYS
  AND result_state IS NOT NULL
  AND result_state <> 'SUCCEEDED'
ORDER BY period_end_time DESC;
