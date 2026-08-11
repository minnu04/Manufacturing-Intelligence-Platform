"""
SQL Filtering, Grouping & Aggregation Validation Script (Assignment 2.39)
Manufacturing Intelligence Platform (MIP)

This script:
1. Connects to the SQLite database.
2. Loads and executes 5 SQL queries:
   - where_filtering.sql
   - group_by_aggregation.sql
   - having_filtering.sql
   - where_having_combined.sql
   - order_by_ranking.sql
3. Performs logical validations on the results (non-empty, value ranges, constraints).
4. Prints visual previews of the results and exits with SUCCESS.
"""

import os
import sys
import pandas as pd
from sqlalchemy import create_engine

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


def main():
    db_path = "data/analytics.db"
    if not os.path.exists(db_path):
        print(f"Error: SQLite database does not exist at {db_path}.")
        sys.exit(1)

    connection_url = f"sqlite:///{db_path}"
    engine = create_engine(connection_url)

    queries = [
        "where_filtering",
        "group_by_aggregation",
        "having_filtering",
        "where_having_combined",
        "order_by_ranking"
    ]

    dfs = {}

    print("=== Executing SQL Queries ===")
    for q_name in queries:
        try:
            print(f"Loading and executing {q_name}.sql ...")
            q_sql = load_query(q_name)
            dfs[q_name] = pd.read_sql_query(q_sql, con=engine)
            print(f"✓ Completed {q_name}.sql. Returned {len(dfs[q_name])} rows.")
        except Exception as e:
            print(f"✗ Failed executing {q_name}.sql. Error: {e}")
            sys.exit(1)
    print("-" * 60 + "\n")

    # Display Previews
    for q_name, df in dfs.items():
        print(f"--- PREVIEW: {q_name} (Top 5 rows) ---")
        print(df.head(5).to_string(index=False))
        print("\n")
    print("-" * 60 + "\n")

    # Perform Validations
    print("=== Performing Validations ===")
    validation_passed = True
    checks = []

    # 1. where_filtering validation
    where_df = dfs["where_filtering"]
    non_empty_where = not where_df.empty
    valid_amounts = (where_df["amount"] > 0).all() if non_empty_where else False
    valid_status = (where_df["payment_status"] == "Success").all() if non_empty_where else False
    # check date range
    valid_dates = True
    if non_empty_where:
        for d in where_df["date"]:
            if not ("2026-06-01" <= d <= "2026-06-30"):
                valid_dates = False
                break
    checks.append(("where_filtering: Non-empty results", non_empty_where))
    checks.append(("where_filtering: Amounts > 0", valid_amounts))
    checks.append(("where_filtering: Payment status is 'Success'", valid_status))
    checks.append(("where_filtering: Dates in range June 2026", valid_dates))

    # 2. group_by_aggregation validation
    gb_df = dfs["group_by_aggregation"]
    non_empty_gb = not gb_df.empty
    gb_rev = (gb_df["total_revenue"] > 0).all() if non_empty_gb else False
    gb_counts = (gb_df["transaction_count"] > 0).all() if non_empty_gb else False
    gb_cust = (gb_df["unique_customers"] > 0).all() if non_empty_gb else False
    checks.append(("group_by_aggregation: Non-empty results", non_empty_gb))
    checks.append(("group_by_aggregation: Total Revenue > 0", gb_rev))
    checks.append(("group_by_aggregation: Transaction Count > 0", gb_counts))
    checks.append(("group_by_aggregation: Unique Customers > 0", gb_cust))

    # 3. having_filtering validation
    hav_df = dfs["having_filtering"]
    non_empty_hav = not hav_df.empty
    hav_rev = (hav_df["total_revenue"] > 10000.0).all() if non_empty_hav else False
    hav_counts = (hav_df["transaction_count"] >= 5).all() if non_empty_hav else False
    checks.append(("having_filtering: Non-empty results", non_empty_hav))
    checks.append(("having_filtering: Group Total Revenue > $10,000", hav_rev))
    checks.append(("having_filtering: Group Transaction Count >= 5", hav_counts))

    # 4. where_having_combined validation
    wh_df = dfs["where_having_combined"]
    non_empty_wh = not wh_df.empty
    wh_counts = (wh_df["transaction_count"] > 50).all() if non_empty_wh else False
    wh_rev = (wh_df["total_revenue"] > 0).all() if non_empty_wh else False
    checks.append(("where_having_combined: Non-empty results", non_empty_wh))
    checks.append(("where_having_combined: Group Transaction Count > 50", wh_counts))
    checks.append(("where_having_combined: Group Total Revenue > 0", wh_rev))

    # 5. order_by_ranking validation
    rank_df = dfs["order_by_ranking"]
    non_empty_rank = not rank_df.empty
    rank_count_valid = len(rank_df) <= 20
    # verify sorting of total_revenue is descending
    sorted_desc = True
    if non_empty_rank:
        sorted_desc = rank_df["total_revenue"].is_monotonic_decreasing
    # verify rank column sequence is monotonically increasing
    rank_seq = True
    if non_empty_rank:
        rank_seq = rank_df["revenue_rank"].is_monotonic_increasing
    checks.append(("order_by_ranking: Non-empty results", non_empty_rank))
    checks.append(("order_by_ranking: Rows <= 20", rank_count_valid))
    checks.append(("order_by_ranking: Sorted by Revenue Descending", sorted_desc))
    checks.append(("order_by_ranking: Revenue rank ordering is consistent", rank_seq))

    # Print Validation Status
    for desc, passed in checks:
        status = "PASS" if passed else "FAIL"
        if not passed:
            validation_passed = False
        print(f"[{status}] {desc}")

    print("\n" + "=" * 60)
    if validation_passed:
        print("SUCCESS")
    else:
        sys.exit("Validation checks failed. Script exiting with failure.")


if __name__ == "__main__":
    main()
