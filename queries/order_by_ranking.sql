-- Order By Ranking Query
-- Groups by customer segment and product, calculating total revenue and ranking them.
SELECT 
    c.customer_type AS segment,
    t.product,
    COUNT(DISTINCT t.customer_id) AS unique_customers,
    ROUND(SUM(t.amount), 2) AS total_revenue,
    ROUND(AVG(t.amount), 2) AS average_order,
    RANK() OVER (ORDER BY SUM(t.amount) DESC) as revenue_rank
FROM transactions t
JOIN customers_cleaned c ON t.customer_id = c.customer_id
WHERE 
    t.payment_status = 'Success'
    AND t.amount > 0
GROUP BY segment, t.product
ORDER BY total_revenue DESC
LIMIT 20;
