-- WHERE Filtering Query
-- Filter transactions by date range, positive amounts, and completed status.
SELECT 
    transaction_id,
    customer_id,
    product,
    amount,
    payment_status,
    date
FROM transactions
WHERE 
    -- Filter 1: Limit transactions to the specific date range of June 2026 to focus on the active reporting period.
    date BETWEEN '2026-06-01' AND '2026-06-30'
    -- Filter 2: Only include transactions with positive amount (revenue > 0) to exclude refunds or adjustments.
    AND amount > 0
    -- Filter 3: Only retrieve completed (successful) transactions to ensure we report on realized revenue.
    AND payment_status = 'Success';
