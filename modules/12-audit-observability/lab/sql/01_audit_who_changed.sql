-- Who touched a table in the last 7 days? Filter on event_date, not event_time (docs advice).
-- Columns used are listed on the audit log page. The exact action_name values are not taught here:
-- read the rows first, then narrow the filter. Replace the table name. Not executed by the author.
SELECT event_time, user_identity, service_name, action_name, request_params
FROM system.access.audit
WHERE event_date >= current_date() - INTERVAL 7 DAYS
  AND to_json(request_params) LIKE '%orders_checked%'
ORDER BY event_time DESC
LIMIT 50;
