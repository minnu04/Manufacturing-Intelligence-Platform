-- HAVING Filtering Query
-- Calculates total revenue and order count per customer, filtering results using HAVING.
SELECT 
    t.customer_id,
    c.email,
    c.customer_type AS segment,
    COUNT(t.transaction_id) AS transaction_count,
    ROUND(SUM(t.amount), 2) AS total_revenue
FROM transactions t
JOIN customers_cleaned c ON t.customer_id = c.customer_id
WHERE 
    -- WHERE clause: Filters individual transaction records BEFORE grouping.
    -- Only aggregates successful transactions with positive revenue.
    t.payment_status = 'Success'
    AND t.amount > 0
GROUP BY t.customer_id, c.email, segment
HAVING 
    -- HAVING clause: Filters the aggregated groups AFTER the GROUP BY computation.
    -- Only returns customers who spent more than $10,000 in total across 5 or more transactions.
    total_revenue > 10000.00
    AND transaction_count >= 5
ORDER BY total_revenue DESC;
