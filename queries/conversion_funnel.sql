-- Funnel Conversion
-- Calculates daily conversion funnel metrics using cohort analysis
WITH customer_funnel AS (
    SELECT 
        customer_id,
        MIN(CASE WHEN event_type = 'signup' THEN event_date END) AS signup_date,
        MIN(CASE WHEN event_type = 'email_verified' THEN event_date END) AS email_verified_date,
        MIN(CASE WHEN event_type = 'first_purchase' THEN event_date END) AS first_purchase_date
    FROM funnel_events
    GROUP BY customer_id
)
SELECT 
    signup_date AS date,
    COUNT(customer_id) AS signups,
    COUNT(email_verified_date) AS email_verified,
    COUNT(first_purchase_date) AS first_purchase,
    ROUND(
        CASE 
            WHEN COUNT(customer_id) = 0 THEN 0.0
            ELSE (COUNT(first_purchase_date) * 100.0) / COUNT(customer_id)
        END, 
        2
    ) AS conversion_pct
FROM customer_funnel
GROUP BY signup_date
ORDER BY date ASC;

