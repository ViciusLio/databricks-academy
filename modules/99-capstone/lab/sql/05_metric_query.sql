-- Query the metric view with MEASURE() (module 14). Replace <catalog> and <gold_sales_schema> (`dev_gold_sales` in dev). Not executed by the author.
SELECT `Order Date`, MEASURE(`Total Revenue`) AS revenue, MEASURE(`Order Count`) AS orders
FROM <catalog>.<gold_sales_schema>.dda_revenue_metric
GROUP BY ALL
ORDER BY revenue DESC;
