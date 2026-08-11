-- Monthly Active Users
-- Calculates MAU and segment-specific counts (Enterprise, SMB) using SQLite functions
SELECT 
    STRFTIME('%Y-%m', ul.login_date) AS month,
    COUNT(DISTINCT ul.customer_id) AS monthly_active_users,
    COUNT(DISTINCT CASE WHEN c.customer_type = 'Enterprise' THEN ul.customer_id END) AS enterprise_mau,
    COUNT(DISTINCT CASE WHEN c.customer_type = 'SMB' THEN ul.customer_id END) AS smb_mau
FROM user_logins ul
LEFT JOIN customers_cleaned c ON ul.customer_id = c.customer_id
GROUP BY month
ORDER BY month DESC;
