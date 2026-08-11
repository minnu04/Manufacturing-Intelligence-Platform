# KPI Reference Manual
**Manufacturing Intelligence Platform (MIP) Operations & Finance**

This document serves as the single source of truth for the definition, formulas, data columns, target parameters, and owners for key business performance indicators (KPIs) tracked by the platform.

---

## 1. Monthly Active Users (MAU)
- **Definition**: The count of unique, authenticated users who log in and interact with the platform at least once within a rolling 30-day window.
- **Formula**:
  $$\text{MAU} = \text{Count of unique } \texttt{user\_id} \text{ where } \texttt{login\_date} \in [\text{Current Date} - 30 \text{ days}, \text{Current Date}]$$
- **Data Source and Columns**:
  - Table: `kpi_logins` (telemetry database)
  - Columns: `user_id`, `login_date`
- **Target Range**: $1,000$ to $1,500$ unique users
- **Owner**: Director of Product Operations
- **Update Frequency**: Daily (rolling 30-day window)
- **Notes**: MAU is the primary metric for platform adoption and user retention. Any sharp drops indicate usability friction, login bugs, or user churn.

---

## 2. Revenue per Customer
- **Definition**: The average contract value or total billing contributed by a unique paying customer during a specific period.
- **Formula**:
  $$\text{Revenue per Customer} = \frac{\text{Total Transaction Amount for Successful Payments}}{\text{Count of Unique Paying Customers}}$$
- **Data Source and Columns**:
  - Table: `kpi_transactions` (billing database)
  - Columns: `customer_id`, `amount`, `payment_status` (where status is `'Success'`)
- **Target Range**: $\$200.00$ to $\$300.00$
- **Owner**: VP of Finance
- **Update Frequency**: Monthly
- **Notes**: Measures pricing model efficiency. If the value drops, it indicates discounting dilution or customer contraction.

---

## 3. Churn Rate
- **Definition**: The percentage of paying customers who deactivate their accounts or fail to renew subscriptions during a specific period (e.g. 30 days).
- **Formula**:
  $$\text{Churn Rate (\%)} = \frac{\text{Count of Churned Customers during Period}}{\text{Total Active Customers at Start of Period}} \times 100$$
- **Data Source and Columns**:
  - Table: `kpi_transactions` (billing database)
  - Columns: `customer_id`, `churn` (where churn = 1)
- **Target Range**: $2.0\%$ to $4.5\%$
- **Owner**: VP of Customer Success
- **Update Frequency**: Monthly
- **Notes**: Critical indicator of value delivery. Churn rates exceeding $4.5\%$ indicate product dissatisfaction or onboarding friction.

---

## 4. Payment Success Rate
- **Definition**: The percentage of attempted payment transactions that complete successfully without failing or getting declined.
- **Formula**:
  $$\text{Payment Success Rate (\%)} = \frac{\text{Count of Transactions where } \texttt{payment\_status} = \text{'Success'}}{\text{Total Count of Attempted Transactions}} \times 100$$
- **Data Source and Columns**:
  - Table: `kpi_transactions` (billing database)
  - Columns: `transaction_id`, `payment_status`
- **Target Range**: $95.0\%$ to $99.9\%$
- **Owner**: Lead Billing Engineer
- **Update Frequency**: Real-time / Daily summaries
- **Notes**: Measures transaction gateway health. Drops in success rate signal gateway timeouts, API changes, or card processor disruptions.

---

## 5. Customer Acquisition Cost (CAC)
- **Definition**: The total sales and marketing cost required to acquire a single new paying customer during a specific period.
- **Formula**:
  $$\text{CAC} = \frac{\text{Total Sales \& Marketing Spend in Period}}{\text{Number of New Customers Acquired in Period}}$$
- **Data Source and Columns**:
  - Tables: `kpi_marketing` (financial spend database) and `kpi_transactions` (billing database)
  - Columns: `marketing_cost` (spend table), `customer_id` / `date` (new customers acquired)
- **Target Range**: $\$40.00$ to $\$60.00$
- **Owner**: Director of Growth Marketing
- **Update Frequency**: Monthly
- **Notes**: Measures marketing efficiency. If CAC exceeds $\$60.00$, customer acquisition channels are inefficient relative to their margins.
