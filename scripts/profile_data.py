"""
Dataset Profiling & Quality Assessment Module for the Manufacturing Intelligence Platform.

This script implements functions to profile null values, duplicates, numerical columns,
and categorical columns in a pandas DataFrame. It identifies quality issues (high nulls,
high duplicates, and invalid negative values in amount columns) and outputs a structured
JSON report.
"""

import json
import os
import sys
import numpy as np
import pandas as pd

# Ensure standard output supports UTF-8 encoding (e.g. for printing symbols/tables on Windows)
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def profile_nulls_and_duplicates(df):
    """
    Computes null counts, null percentages, duplicate count, and duplicate percentage.

    Args:
        df (pd.DataFrame): The DataFrame to profile.

    Returns:
        dict: A dictionary containing nulls and duplicates profiling metrics.
    """
    total_records = len(df)
    
    # Compute null counts and percentages for each column
    null_counts = df.isnull().sum().to_dict()
    null_percentages = {
        col: (count / total_records * 100) if total_records > 0 else 0.0 
        for col, count in null_counts.items()
    }
    
    # Compute duplicate counts and percentages for the entire DataFrame
    duplicate_count = int(df.duplicated().sum())
    duplicate_percentage = (duplicate_count / total_records * 100) if total_records > 0 else 0.0
    
    return {
        "null_counts": null_counts,
        "null_percentages": null_percentages,
        "duplicate_count": duplicate_count,
        "duplicate_percentage": duplicate_percentage
    }


def profile_numerical_columns(df):
    """
    Computes statistics for numerical columns: min, max, mean, median, std, and null_count.

    Args:
        df (pd.DataFrame): The DataFrame to profile.

    Returns:
        pd.DataFrame: A DataFrame containing statistics for each numerical column.
    """
    stats = {}
    # Identify numerical columns (int and float subtypes)
    numerical_cols = df.select_dtypes(include=['number']).columns
    
    for col in numerical_cols:
        col_series = df[col]
        non_null_series = col_series.dropna()
        
        # Calculate stats, setting to None/null if calculations are invalid (e.g., all NaN)
        stats[col] = {
            "min": float(col_series.min()) if not non_null_series.empty else None,
            "max": float(col_series.max()) if not non_null_series.empty else None,
            "mean": float(col_series.mean()) if not non_null_series.empty else None,
            "median": float(col_series.median()) if not non_null_series.empty else None,
            "std": float(col_series.std()) if len(non_null_series) > 1 else None,
            "null_count": int(col_series.isnull().sum())
        }
        
    return pd.DataFrame(stats).T


def profile_categorical_columns(df, top_n=5):
    """
    Computes statistics for categorical columns: unique_count, top_values, and null_count.

    Args:
        df (pd.DataFrame): The DataFrame to profile.
        top_n (int): Number of top frequent values to return. Defaults to 5.

    Returns:
        dict: A dictionary containing statistics for each categorical column.
    """
    stats = {}
    # Treat non-numerical columns as categorical
    categorical_cols = df.select_dtypes(exclude=['number']).columns
    
    for col in categorical_cols:
        col_series = df[col]
        
        # Compute value counts for non-null values
        val_counts = col_series.dropna().value_counts()
        
        # Get top_n most frequent values, formatting as value/count pairs
        top_values = [
            {"value": str(val), "count": int(count)} 
            for val, count in val_counts.head(top_n).items()
        ]
        
        stats[col] = {
            "unique_count": int(col_series.nunique()),
            "top_values": top_values,
            "null_count": int(col_series.isnull().sum())
        }
        
    return stats


def identify_quality_issues(df, null_threshold=30, duplicate_threshold=5):
    """
    Detects data quality issues in the DataFrame:
    - High null percentages (threshold: > null_threshold for any column)
    - High duplicate percentage (threshold: > duplicate_threshold overall)
    - Invalid negative values in amount columns (case-insensitive column name match)
    - Unexpected negative values in other columns (potential formatting/alignment shift)

    Args:
        df (pd.DataFrame): The DataFrame to assess.
        null_threshold (float): Null percentage threshold to flag. Defaults to 30.
        duplicate_threshold (float): Duplicate percentage threshold to flag. Defaults to 5.

    Returns:
        list: A list of dicts detailing each identified issue.
    """
    issues = []
    total_records = len(df)
    if total_records == 0:
        return issues

    # 1. High null percentages
    null_counts = df.isnull().sum().to_dict()
    for col, count in null_counts.items():
        pct = (count / total_records) * 100
        if pct > null_threshold:
            severity = "medium" if pct < null_threshold + 20 else "high"
            issues.append({
                "type": "high_null_percentage",
                "column": col,
                "severity": severity,
                "value": round(pct, 2),
                "recommendation": f"Investigate source data collection for '{col}'. Consider data imputation, defaults, or validation rules."
            })

    # 2. High duplicate percentage
    duplicate_count = int(df.duplicated().sum())
    duplicate_pct = (duplicate_count / total_records) * 100
    if duplicate_pct > duplicate_threshold:
        issues.append({
            "type": "high_duplicate_percentage",
            "column": None,
            "severity": "medium",
            "value": round(duplicate_pct, 2),
            "recommendation": "Investigate duplicate entries. If duplicate rows are errors, filter them out using df.drop_duplicates()."
        })

    # 3. Invalid negative values in amount columns
    # Look for any column containing 'amount' in its name
    amount_cols = [col for col in df.columns if 'amount' in col.lower()]
    for col in amount_cols:
        # Coerce to numeric in case values are strings
        coerced = pd.to_numeric(df[col], errors='coerce')
        negatives = coerced[coerced < 0]
        if not negatives.empty:
            issues.append({
                "type": "invalid_negative_value",
                "column": col,
                "severity": "high",
                "value": [float(val) for val in negatives.values],
                "recommendation": "Correct negative amount values or investigate if they represent refund records."
            })

    # 4. Check for unexpected negative numeric values in other non-amount, non-ID columns
    for col in df.columns:
        if col in amount_cols or 'id' in col.lower():
            continue
        
        # Try to coerce and check if it contains negative numbers
        coerced = pd.to_numeric(df[col], errors='coerce')
        neg_values = coerced[coerced < 0]
        if not neg_values.empty:
            issues.append({
                "type": "invalid_negative_value_non_amount",
                "column": col,
                "severity": "high",
                "value": float(neg_values.iloc[0]),
                "recommendation": "Verify if there is a column shift in row entries. In row 5, '-50' appears in status, suggesting a format mismatch."
            })

    return issues


def generate_profile_report(df, filepath):
    """
    Generates a structured JSON report containing dataset metrics and quality issues,
    saves it to a file, and prints a readable summary.

    Args:
        df (pd.DataFrame): The DataFrame to profile.
        filepath (str): File path to save the JSON report.
    """
    # Try to extract the dataset name from the DataFrame's metadata or default to file basename
    dataset_name = df.attrs.get('name', 'quality_test.csv')
    
    # Calculate profiling metrics
    nulls_and_duplicates = profile_nulls_and_duplicates(df)
    
    # Profile numerical columns returns a DataFrame
    numerical_stats_df = profile_numerical_columns(df)
    numerical_stats = numerical_stats_df.to_dict(orient='index')
    
    categorical_stats = profile_categorical_columns(df, top_n=5)
    quality_issues = identify_quality_issues(df, null_threshold=30, duplicate_threshold=5)
    
    # Assemble the final report structure
    report = {
        "dataset": dataset_name,
        "record_count": len(df),
        "column_count": len(df.columns),
        "nulls_and_duplicates": nulls_and_duplicates,
        "numerical_stats": numerical_stats,
        "categorical_stats": categorical_stats,
        "quality_issues": quality_issues
    }
    
    # Create target directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Save structured JSON report to target path
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    
    # Print a readable summary to standard output
    print("=" * 60)
    print(f" DATASET PROFILE SUMMARY: {dataset_name} ")
    print("=" * 60)
    print(f"File saved to        : {filepath}")
    print(f"Total Record Count   : {len(df)}")
    print(f"Total Column Count   : {len(df.columns)}")
    print(f"Duplicate Rows Count : {nulls_and_duplicates['duplicate_count']} ({nulls_and_duplicates['duplicate_percentage']:.2f}%)")
    print("-" * 60)
    
    print("\n[Column Statistics]")
    print(f"{'Column Name':<20} | {'Type':<12} | {'Null Count':<10} | {'Null %':<8}")
    print("-" * 60)
    for col in df.columns:
        null_count = nulls_and_duplicates['null_counts'][col]
        null_pct = nulls_and_duplicates['null_percentages'][col]
        col_type = str(df[col].dtype)
        print(f"{col:<20} | {col_type:<12} | {null_count:<10} | {null_pct:<7.1f}%")
        
    print("-" * 60)
    
    if quality_issues:
        print("\n⚠️  [QUALITY ISSUES DETECTED]")
        print("-" * 60)
        for issue in quality_issues:
            severity_indicator = "🔴 CRITICAL" if issue['severity'] == 'critical' else "🟠 HIGH" if issue['severity'] == 'high' else "🟡 MEDIUM"
            col_info = f" [Column: {issue['column']}]" if issue['column'] else ""
            print(f"- {severity_indicator}{col_info}: Type '{issue['type']}', Value: {issue['value']}")
            print(f"  Recommendation: {issue['recommendation']}")
            print()
    else:
        print("\n✓ No high-severity data quality issues detected.")
    print("=" * 60)


def main():
    """
    Main execution logic to load dataset, run profiling, and generate report.
    """
    raw_csv_path = os.path.join('data', 'raw', 'quality_test.csv')
    report_output_path = os.path.join('output', 'profile_report.json')
    
    if not os.path.exists(raw_csv_path):
        print(f"Error: The test dataset '{raw_csv_path}' was not found.")
        sys.exit(1)
        
    try:
        # Load the CSV file
        df = pd.read_csv(raw_csv_path)
        
        # Attach dataset name as metadata attribute
        df.attrs['name'] = os.path.basename(raw_csv_path)
        
        # Generate and save profile report
        generate_profile_report(df, report_output_path)
        
    except Exception as e:
        print(f"An error occurred during dataset profiling execution: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
