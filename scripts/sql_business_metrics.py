"""
SQL Business Metrics Query Design & Validation (Assignment 2.38)
Manufacturing Intelligence Platform (MIP)

This script:
1. Prepares the SQLite database with transactions, user_logins, and funnel_events.
2. Executes three SQL files: monthly_active_users.sql, revenue_by_segment.sql, conversion_funnel.sql.
3. Validates business logic and constraints (no nulls, values > 0, logical consistency).
4. Generates summary and validation reports.
"""

import os
import sys
import random
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

# Ensure standard output supports UTF-8 encoding
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_query(query_name, queries_dir="queries"):
    """
    Load SQL query content from a file.
    """
    file_path = os.path.join(queries_dir, f"{query_name}.sql")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"SQL file not found at: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def setup_database_tables(engine):
    """
    Setup transactions, user_logins, and funnel_events tables with realistic,
    consistent synthetic data linked to customers_cleaned.
    """
    print("=== Database Setup and Data Syncing ===")
    
    # 1. Load customers_cleaned
    try:
        cust_df = pd.read_sql("SELECT customer_id, customer_type, signup_date FROM customers_cleaned", con=engine)
        print(f"Loaded {len(cust_df)} customers from customers_cleaned table.")
    except Exception as e:
        print(f"Error reading customers_cleaned: {e}")
        print("Please run scripts/db_integration.py first to create and populate customers_cleaned.")
        sys.exit(1)

    np.random.seed(42)
    random.seed(42)

    # 2. Sync and populate transactions table
    raw_tx_path = "data/raw/kpi_transactions.csv"
    if os.path.exists(raw_tx_path):
        print(f"Syncing transactions from {raw_tx_path} ...")
        tx_raw = pd.read_csv(raw_tx_path)
        
        # We need to map tx_raw customer_id values to customer_ids that exist in customers_cleaned
        # of the same customer_type to keep segments consistent.
        unique_tx_custs = tx_raw[['customer_id', 'customer_type']].drop_duplicates()
        cust_mapping = {}
        for _, row in unique_tx_custs.iterrows():
            old_id = row['customer_id']
            ctype = row['customer_type']
            matches = cust_df[cust_df['customer_type'] == ctype]['customer_id'].tolist()
            if not matches:
                matches = cust_df['customer_id'].tolist()
            cust_mapping[old_id] = np.random.choice(matches)
        
        tx_raw['customer_id'] = tx_raw['customer_id'].map(cust_mapping)
        tx_raw.to_sql("transactions", con=engine, if_exists="replace", index=False)
        print(f"✓ Saved {len(tx_raw)} transaction records to 'transactions' table.")
    else:
        print(f"Error: {raw_tx_path} not found.")
        sys.exit(1)

    # 3. Sync and populate user_logins table
    raw_logins_path = "data/raw/kpi_logins.csv"
    if os.path.exists(raw_logins_path):
        print(f"Syncing logins from {raw_logins_path} ...")
        logins_raw = pd.read_csv(raw_logins_path)
        
        unique_users = logins_raw['user_id'].unique()
        all_cust_ids = cust_df['customer_id'].tolist()
        user_to_cust = {uid: np.random.choice(all_cust_ids) for uid in unique_users}
        logins_raw['customer_id'] = logins_raw['user_id'].map(user_to_cust)
        
        logins_raw[['customer_id', 'login_date']].to_sql("user_logins", con=engine, if_exists="replace", index=False)
        print(f"✓ Saved {len(logins_raw)} login records to 'user_logins' table.")
    else:
        print(f"Error: {raw_logins_path} not found.")
        sys.exit(1)

    # 4. Populate funnel_events table
    print("Synthesizing conversion funnel events ...")
    funnel_records = []
    for _, row in cust_df.iterrows():
        cust_id = row['customer_id']
        signup_str = row['signup_date']
        if pd.isna(signup_str):
            signup_str = '2026-06-01'
        signup_date = pd.to_datetime(signup_str)
        
        # Signup event
        funnel_records.append({
            'customer_id': cust_id,
            'event_type': 'signup',
            'event_date': signup_date.strftime('%Y-%m-%d')
        })
        
        # Email verified (70% probability)
        if np.random.rand() < 0.70:
            verified_date = signup_date + pd.Timedelta(days=int(np.random.randint(0, 3)))
            funnel_records.append({
                'customer_id': cust_id,
                'event_type': 'email_verified',
                'event_date': verified_date.strftime('%Y-%m-%d')
            })
            
            # First purchase (43% of verified, which gives ~30% overall conversion)
            if np.random.rand() < 0.43:
                purchase_date = verified_date + pd.Timedelta(days=int(np.random.randint(0, 6)))
                funnel_records.append({
                    'customer_id': cust_id,
                    'event_type': 'first_purchase',
                    'event_date': purchase_date.strftime('%Y-%m-%d')
                })
                
    funnel_df = pd.DataFrame(funnel_records)
    funnel_df.to_sql("funnel_events", con=engine, if_exists="replace", index=False)
    print(f"✓ Saved {len(funnel_df)} funnel event records to 'funnel_events' table.")
    print("-" * 60)


def validate_metrics(mau_df, revenue_df, funnel_df):
    """
    Performs data validation checks on calculated business metrics:
    - no unexpected nulls
    - revenue > 0 and monthly revenue > 0
    - conversion percentage between 0 and 100
    - order count > 0
    - logical consistency
    """
    checks = []
    
    # Check 1: No unexpected nulls
    nulls_mau = mau_df.isnull().any().any()
    nulls_rev = revenue_df.isnull().any().any()
    nulls_funnel = funnel_df.isnull().any().any()
    has_nulls = nulls_mau or nulls_rev or nulls_funnel
    checks.append(("No unexpected null values", not has_nulls, "Contains nulls" if has_nulls else "Clean"))
    
    # Check 2: Revenue > 0 and monthly revenue > 0
    revenue_min = revenue_df['monthly_revenue'].min()
    checks.append(("Monthly revenue > 0 for all segments", revenue_min > 0, f"Min monthly revenue: {revenue_min}"))
    
    # Check 3: Order count > 0
    order_count_min = revenue_df['order_count'].min()
    checks.append(("Order count > 0 for all active segments", order_count_min > 0, f"Min order count: {order_count_min}"))
    
    # Check 4: Conversion percentage between 0 and 100
    funnel_pct_min = funnel_df['conversion_pct'].min()
    funnel_pct_max = funnel_df['conversion_pct'].max()
    valid_range = (funnel_pct_min >= 0.0) and (funnel_pct_max <= 100.0)
    checks.append(("Conversion percentage between 0% and 100%", valid_range, f"Range: {funnel_pct_min}% to {funnel_pct_max}%"))
    
    # Check 5: Logical consistency - Active User breakdown
    # Enterprise + SMB MAU should be <= total MAU for each month
    consistent_mau = True
    for _, row in mau_df.iterrows():
        if row['enterprise_mau'] + row['smb_mau'] > row['monthly_active_users']:
            consistent_mau = False
            break
    checks.append(("MAU Segment Breakdown <= Total MAU", consistent_mau, "Consistent" if consistent_mau else "Breakdown exceeds total"))
    
    # Check 6: Logical consistency - Funnel stage sequence
    # signups >= email_verified >= first_purchase for each day
    consistent_funnel = True
    for _, row in funnel_df.iterrows():
        if not (row['signups'] >= row['email_verified'] >= row['first_purchase']):
            consistent_funnel = False
            break
    checks.append(("Funnel stages follow logical sequence (Signup >= Verified >= Purchase)", consistent_funnel, "Consistent" if consistent_funnel else "Invalid stage ordering"))
    
    # Check 7: Logical consistency - Revenue metrics
    # avg_order_value * order_count should be approximately equal to monthly_revenue
    consistent_revenue = True
    for _, row in revenue_df.iterrows():
        calc_rev = row['avg_order_value'] * row['order_count']
        diff = abs(calc_rev - row['monthly_revenue'])
        # Allow tolerance of $0.01 per order due to rounding of average order value to 2 decimals
        tolerance = max(1.0, 0.01 * row['order_count'])
        if diff > tolerance:
            consistent_revenue = False
            break
    checks.append(("Average order value * order count aligns with monthly revenue", consistent_revenue, "Consistent" if consistent_revenue else f"Revenue mismatch: diff {diff} > tolerance {tolerance}"))

    return checks


def main():
    db_path = "data/analytics.db"
    if not os.path.exists(db_path):
        print(f"Error: SQLite database does not exist at {db_path}.")
        print("Please run scripts/db_integration.py first.")
        sys.exit(1)

    connection_url = f"sqlite:///{db_path}"
    engine = create_engine(connection_url)

    # 1. Setup and synchronize tables
    setup_database_tables(engine)

    # 2. Load and run queries
    print("=== Executing Business Metrics Queries ===")
    
    try:
        mau_query = load_query("monthly_active_users")
        revenue_query = load_query("revenue_by_segment")
        funnel_query = load_query("conversion_funnel")
    except Exception as e:
        print(f"Error loading SQL files: {e}")
        sys.exit(1)

    try:
        print("Running Monthly Active Users (MAU) Query...")
        mau_df = pd.read_sql_query(mau_query, con=engine)
        
        print("Running Revenue by Segment Query...")
        revenue_df = pd.read_sql_query(revenue_query, con=engine)
        
        print("Running Conversion Funnel Query...")
        funnel_df = pd.read_sql_query(funnel_query, con=engine)
    except Exception as e:
        print(f"Error executing queries: {e}")
        sys.exit(1)

    print("✓ All queries completed successfully.\n")

    # 3. Print query previews
    print("--- Monthly Active Users (Top 5 rows) ---")
    print(mau_df.head(5).to_string(index=False))
    print("\n--- Revenue by Segment (Top 5 rows) ---")
    print(revenue_df.head(5).to_string(index=False))
    print("\n--- Conversion Funnel (Top 5 rows) ---")
    print(funnel_df.head(5).to_string(index=False))
    print("-" * 60 + "\n")

    # 4. Perform metrics validation
    print("=== Performing Business Metrics Validation ===")
    checks = validate_metrics(mau_df, revenue_df, funnel_df)
    
    all_passed = True
    validation_lines = []
    validation_lines.append("SQL BUSINESS METRICS VALIDATION REPORT")
    validation_lines.append("=" * 60)
    
    for desc, passed, detail in checks:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False
        line = f"[{status}] {desc} ({detail})"
        print(line)
        validation_lines.append(line)
        
    validation_lines.append("=" * 60)
    if all_passed:
        result_status = "SUCCESS: All validation checks passed."
    else:
        result_status = "FAILURE: Some validation checks failed."
    print(f"\n{result_status}\n")
    validation_lines.append(result_status)

    # 5. Write outputs
    os.makedirs("output", exist_ok=True)
    
    # Save validation report
    validation_report_path = "output/sql_metrics_validation.txt"
    with open(validation_report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(validation_lines) + "\n")
    print(f"✓ Validation report saved to: {validation_report_path}")

    # Save business metrics summary
    summary_report_path = "output/sql_business_metrics_summary.txt"
    summary_content = []
    summary_content.append("SQL BUSINESS METRICS SUMMARY REPORT")
    summary_content.append("=" * 60)
    summary_content.append("\n1. MONTHLY ACTIVE USERS (MAU) SUMMARY")
    summary_content.append(mau_df.to_string(index=False))
    
    summary_content.append("\n" + "=" * 60)
    summary_content.append("\n2. REVENUE BY SEGMENT SUMMARY")
    summary_content.append(revenue_df.to_string(index=False))
    
    summary_content.append("\n" + "=" * 60)
    summary_content.append("\n3. DAILY CONVERSION FUNNEL SUMMARY")
    summary_content.append(funnel_df.to_string(index=False))
    summary_content.append("\n" + "=" * 60)
    
    with open(summary_report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(summary_content) + "\n")
    print(f"✓ Summary report saved to: {summary_report_path}")

    if all_passed:
        print("\nSUCCESS")
    else:
        sys.exit("Validation checks failed. Script exiting with failure.")


if __name__ == "__main__":
    main()
