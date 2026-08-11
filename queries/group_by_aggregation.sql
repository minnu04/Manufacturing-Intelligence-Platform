-- Group By Aggregation Query
-- Groups transactions by customer type (segment) and month, calculating aggregations.
SELECT 
    customer_type AS segment,
    STRFTIME('%Y-%m', date) AS month,
    COUNT(DISTINCT customer_id) AS unique_customers,
    COUNT(transaction_id) AS transaction_count,
    ROUND(SUM(amount), 2) AS total_revenue,
    ROUND(AVG(amount), 2) AS average_transaction
FROM transactions
WHERE 
    -- Pre-aggregation filtering: exclude pending, failed or zero/negative transactions
    payment_status = 'Success'
    AND amount > 0
GROUP BY segment, month
ORDER BY month DESC, total_revenue DESC;
