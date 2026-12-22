-- Query the metric view with MEASURE() (module 14). Replace <catalog> and <schema>. Not executed by the author.
SELECT `Order Date`, MEASURE(`Total Revenue`) AS revenue, MEASURE(`Order Count`) AS orders
FROM <catalog>.<schema>.revenue_metrics
GROUP BY ALL
ORDER BY revenue DESC;
