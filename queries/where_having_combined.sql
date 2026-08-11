-- WHERE and HAVING Combined Query
-- Combines WHERE and HAVING to extract business segments with high transactional volume.
SELECT 
    customer_type AS segment,
    STRFTIME('%Y-%m', date) AS month,
    COUNT(transaction_id) AS transaction_count,
    ROUND(SUM(amount), 2) AS total_revenue,
    ROUND(AVG(amount), 2) AS avg_transaction_value
FROM transactions
WHERE 
    -- WHERE Filter: Filters individual rows before aggregation occurs.
    -- Keeps database engine from processing invalid or unsuccessful transactions.
    payment_status = 'Success'
    AND amount > 0
GROUP BY segment, month
HAVING 
    -- HAVING Filter: Filters aggregated segment groups.
    -- Only keeps segments in a month with more than 50 successful transactions.
    transaction_count > 50
ORDER BY total_revenue DESC;
