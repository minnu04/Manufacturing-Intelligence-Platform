-- Revenue by Segment
-- Calculates segment revenue metrics grouped by customer segment and calendar month
SELECT 
    c.customer_type AS segment,
    STRFTIME('%Y-%m', t.date) AS month,
    COUNT(t.transaction_id) AS order_count,
    ROUND(SUM(t.amount), 2) AS monthly_revenue,
    ROUND(AVG(t.amount), 2) AS avg_order_value,
    COUNT(DISTINCT t.customer_id) AS unique_customers,
    ROUND(SUM(t.amount) / COUNT(DISTINCT t.customer_id), 2) AS revenue_per_customer
FROM transactions t
JOIN customers_cleaned c ON t.customer_id = c.customer_id
WHERE t.payment_status = 'Success'
GROUP BY segment, month
ORDER BY month DESC, monthly_revenue DESC;
