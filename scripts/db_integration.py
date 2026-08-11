"""
SQL Database Integration & Auditing Pipeline (Assignment 2.37)
Manufacturing Intelligence Platform (MIP)

This script automates database operations:
1. Loads and enriches raw customer metrics
2. Establishes a SQLite database using SQLAlchemy
3. Loads data to the customers_cleaned table
4. Validates row counts and database schema
5. Executes SELECT and GROUP BY queries using pandas
6. Generates a database architecture report
"""

import os
import sys
import pandas as pd
from sqlalchemy import create_engine, inspect, text


# Ensure standard output supports UTF-8 encoding
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_and_enrich_customer_data(raw_path):
    """
    Load raw customer data and enrich it with:
    - email
    - signup_date
    """

    print(f"Loading raw customer data from: {raw_path}")

    if not os.path.exists(raw_path):
        raise FileNotFoundError(
            f"Source file not found at: {raw_path}"
        )

    df = pd.read_csv(raw_path)

    # Create email
    df["email"] = df["customer_id"].str.lower() + "@example.com"

    # Create signup date
    ref_date = pd.to_datetime("2026-08-01")

    df["signup_date"] = df["retention_days"].apply(
        lambda x: (
            ref_date - pd.Timedelta(days=int(x))
        ).strftime("%Y-%m-%d")
        if pd.notna(x)
        else "2026-01-01"
    )

    # Select required columns
    cleaned_df = df[
        [
            "customer_id",
            "email",
            "signup_date",
            "customer_type",
            "lifetime_value",
        ]
    ].copy()

    # Fill missing values
    cleaned_df["customer_type"] = (
        cleaned_df["customer_type"].fillna("Unknown")
    )

    cleaned_df["lifetime_value"] = (
        cleaned_df["lifetime_value"].fillna(0.0)
    )

    print(
        f"✓ Data enriched. Total records: {len(cleaned_df)}"
    )
    print("-" * 60)

    return cleaned_df


def load_cleaned_data_to_database(
    df,
    table_name,
    database_path="data/analytics.db",
):
    """
    Load DataFrame into SQLite database.

    Parameters:
        df: DataFrame to load
        table_name: Database table name
        database_path: SQLite database path

    Returns:
        SQLAlchemy engine
    """

    print(
        f"Connecting to SQLite database at: "
        f"{database_path} ..."
    )

    # Create database directory if needed
    database_directory = os.path.dirname(database_path)

    if database_directory:
        os.makedirs(
            database_directory,
            exist_ok=True,
        )

    # Create SQLAlchemy engine
    connection_url = f"sqlite:///{database_path}"

    engine = create_engine(connection_url)

    # Test connection
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))

        if result.scalar() != 1:
            raise RuntimeError(
                "Database connection test failed."
            )

    print("✓ Database connection test successful.")

    # Load DataFrame into database
    print(
        f"Writing DataFrame to table "
        f"'{table_name}' using pd.to_sql..."
    )

    df.to_sql(
        table_name,
        con=engine,
        if_exists="replace",
        index=False,
    )

    # Verify table exists
    inspector = inspect(engine)

    if table_name not in inspector.get_table_names():
        raise RuntimeError(
            f"Verification failed: "
            f"table '{table_name}' was not created."
        )

    print(
        f"✓ Verified: Table '{table_name}' "
        f"exists in the database."
    )

    # Verify row count
    with engine.connect() as conn:
        db_count = conn.execute(
            text(
                f"SELECT COUNT(*) FROM {table_name}"
            )
        ).scalar()

    df_count = len(df)

    if db_count != df_count:
        raise ValueError(
            f"Verification failed: Row count mismatch. "
            f"DB: {db_count}, DF: {df_count}"
        )

    print(
        f"✓ Verified: Row counts match exactly "
        f"({db_count} records)."
    )

    print("-" * 60)

    return engine


def inspect_database_schema(
    engine,
    table_name,
):
    """
    Inspect database schema and validate:
    - Column names
    - SQL data types
    - Nullability
    - Expected data types
    """

    print(
        f"=== Inspecting Database Schema "
        f"for Table: {table_name} ==="
    )

    inspector = inspect(engine)

    columns = inspector.get_columns(table_name)

    schema_details = []

    print(
        f"{'Column Name':<18} | "
        f"{'SQL Data Type':<15} | "
        f"{'Nullable?':<10}"
    )

    print("-" * 55)

    # Display all columns
    for col in columns:

        name = col["name"]
        data_type = str(col["type"])
        nullable = col["nullable"]

        print(
            f"{name:<18} | "
            f"{data_type:<15} | "
            f"{str(nullable):<10}"
        )

        schema_details.append(
            {
                "name": name,
                "type": data_type,
                "nullable": nullable,
            }
        )

    # -----------------------------------------
    # DATATYPE VALIDATION
    # -----------------------------------------

    expected_types = {
        "customer_id": "INTEGER",
        "email": "TEXT",
        "signup_date": "TEXT",
    }

    print("\nDATATYPE VALIDATION:")

    for col_name, expected_type in expected_types.items():

        actual = next(
            (
                column["type"]
                for column in schema_details
                if column["name"] == col_name
            ),
            None,
        )

        if actual and expected_type in actual.upper():
            status = "✓"
        else:
            status = "✗"

        print(
            f"{status} {col_name}: "
            f"{actual} "
            f"(expected {expected_type})"
        )

    print("-" * 60)

    return schema_details


def run_database_queries(
    engine,
    table_name,
):
    """
    Execute SELECT and GROUP BY queries
    using pandas read_sql.
    """

    print("=== Executing Database Queries ===")

    # -----------------------------------------
    # QUERY 1: SELECT ENTERPRISE CUSTOMERS
    # -----------------------------------------

    query_ent = f"""
        SELECT *
        FROM {table_name}
        WHERE customer_type = 'Enterprise'
        LIMIT 5
    """

    ent_df = pd.read_sql(
        query_ent,
        con=engine,
    )

    print(
        "\nQuery 1: Sample of Enterprise Customers:"
    )

    print(
        ent_df.to_string(index=False)
    )

    # -----------------------------------------
    # QUERY 2: GROUP BY CUSTOMER TYPE
    # -----------------------------------------

    query_group = f"""
        SELECT
            customer_type,
            COUNT(*) AS customer_count,
            ROUND(
                AVG(lifetime_value),
                2
            ) AS avg_lifetime_value
        FROM {table_name}
        GROUP BY customer_type
        ORDER BY avg_lifetime_value DESC
    """

    group_df = pd.read_sql(
        query_group,
        con=engine,
    )

    print(
        "\nQuery 2: Segment Averages & Counts:"
    )

    print(
        group_df.to_string(index=False)
    )

    print("-" * 60)

    return ent_df, group_df


def generate_architecture_report(
    schema_details,
    group_df,
    report_path,
):
    """
    Generate a text report explaining:
    - Database schema
    - Segment metrics
    - SQLite vs PostgreSQL
    - SQLAlchemy
    - pandas SQL integration
    - Schema validation and evolution
    """

    print(
        "=== Generating SQL Database Report ==="
    )

    # Format schema information
    schema_str = ""

    for col in schema_details:

        schema_str += (
            f"- {col['name']:<15} "
            f"(Type: {col['type']:<8} | "
            f"Nullable: {col['nullable']})\n"
        )

    # Format group results
    group_str = ""

    for _, row in group_df.iterrows():

        group_str += (
            f"- {row['customer_type']:<12}: "
            f"Count: {int(row['customer_count']):<4} | "
            f"Avg LTV: "
            f"${row['avg_lifetime_value']:,.2f}\n"
        )

    # Create report
    report_content = f"""
SQL DATABASE INTEGRATION & COMPILATION REPORT

Manufacturing Intelligence Platform (MIP)


1. DATABASE SCHEMA VALIDATION
(customers_cleaned)

The SQLite table was mapped and validated
with the following schema:

{schema_str}


2. SEGMENT LIFE-TIME VALUE METRICS

{group_str}


3. ARCHITECTURAL DISCUSSION


A. SQLite vs PostgreSQL

SQLite:
- Serverless
- File-based
- Zero configuration
- Entire database stored in one file
- Suitable for local analytics,
  testing, and smaller applications

PostgreSQL:
- Client-server architecture
- Supports multiple users
- Better concurrency
- Suitable for production systems
- Suitable for large-scale applications


B. SQLAlchemy Purpose

SQLAlchemy acts as a database abstraction
layer and ORM.

It provides:

- Database connection management
- SQL abstraction
- Connection pooling
- Schema inspection
- Support for SQLite, PostgreSQL,
  MySQL, and other databases


C. pd.to_sql and pd.read_sql

pd.to_sql:
- Converts a Pandas DataFrame
  into a database table
- Maps Pandas data types
  to SQL data types

pd.read_sql:
- Executes SQL queries
- Returns query results
  as a Pandas DataFrame


D. Schema Validation & Evolution

Schema validation checks:

- Column names
- Data types
- Nullability
- Table existence
- Data consistency

Schema evolution handles changes
to database structure over time.

Production systems commonly use
migration tools such as Alembic
to manage schema changes safely.
"""

    # Create output directory
    report_directory = os.path.dirname(
        report_path
    )

    if report_directory:
        os.makedirs(
            report_directory,
            exist_ok=True,
        )

    # Write report
    with open(
        report_path,
        "w",
        encoding="utf-8",
    ) as file:

        file.write(report_content)

    print(
        f"✓ Database report written to: "
        f"{report_path}"
    )

    print("=" * 60)


def main():

    # -----------------------------------------
    # FILE PATHS
    # -----------------------------------------

    raw_path = os.path.join(
        "data",
        "raw",
        "customer_behavior.csv",
    )

    db_path = os.path.join(
        "data",
        "analytics.db",
    )

    table_name = "customers_cleaned"

    report_path = os.path.join(
        "output",
        "db_integration_report.txt",
    )

    # -----------------------------------------
    # 1. LOAD AND ENRICH DATA
    # -----------------------------------------

    df = load_and_enrich_customer_data(
        raw_path
    )

    # -----------------------------------------
    # 2. LOAD DATA INTO DATABASE
    # -----------------------------------------

    engine = load_cleaned_data_to_database(
        df,
        table_name,
        db_path,
    )

    # -----------------------------------------
    # 3. VALIDATE DATABASE SCHEMA
    # -----------------------------------------

    schema_details = inspect_database_schema(
        engine,
        table_name,
    )

    # -----------------------------------------
    # 4. RUN SQL QUERIES
    # -----------------------------------------

    ent_df, group_df = run_database_queries(
        engine,
        table_name,
    )

    # -----------------------------------------
    # 5. GENERATE REPORT
    # -----------------------------------------

    generate_architecture_report(
        schema_details,
        group_df,
        report_path,
    )

    # -----------------------------------------
    # SUCCESS
    # -----------------------------------------

    print(
        "\n✓ SUCCESS: SQL environment "
        "database integration pipeline complete."
    )


if __name__ == "__main__":
    main()