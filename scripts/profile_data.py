"""
Data Profiling & Quality Assessment Script
Manufacturing Intelligence Platform (MIP)

This script contains functions for profiling datasets:
- Task 1: Compute Null and Duplicate Metrics
- Task 2: Profile Numerical Columns
- Task 3: Profile Categorical Columns
- Task 4: Identify Data Quality Issues
- Task 5: Generate Structured Quality Report
"""

import os
import sys
import io
import json
import pandas as pd
import numpy as np

# Fix for Windows console encoding issues with unicode characters
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


def profile_nulls_and_duplicates(df):
    """
    Compute null percentage and duplicate counts per column.
    
    Returns: Dictionary with null analysis by column
    """
    profile = {
        'null_counts': {},
        'null_percentages': {},
        'exact_duplicate_count': 0
    }
    
    total_len = len(df)
    for col in df.columns:
        null_count = int(df[col].isna().sum())
        null_pct = (null_count / total_len) * 100 if total_len > 0 else 0.0
        profile['null_counts'][col] = null_count
        profile['null_percentages'][col] = round(null_pct, 2)
    
    dup_count = int(df.duplicated().sum())
    profile['exact_duplicate_count'] = dup_count
    profile['duplicate_percentage'] = round((dup_count / total_len) * 100, 2) if total_len > 0 else 0.0
    
    return profile


def profile_numerical_columns(df):
    """
    Summarise numerical columns with statistical measures.
    
    Returns: DataFrame with min, max, mean, median, std
    """
    numerical_cols = df.select_dtypes(include=[np.number]).columns
    
    stats = {}
    for col in numerical_cols:
        series = df[col]
        stats[col] = {
            'min': round(series.min(), 2) if pd.notna(series.min()) else None,
            'max': round(series.max(), 2) if pd.notna(series.max()) else None,
            'mean': round(series.mean(), 2) if pd.notna(series.mean()) else None,
            'median': round(series.median(), 2) if pd.notna(series.median()) else None,
            'std': round(series.std(), 2) if pd.notna(series.std()) else None,
            'null_count': int(series.isnull().sum())
        }
    
    return pd.DataFrame(stats).T


def profile_categorical_columns(df, top_n=5):
    """
    Summarise categorical columns with value distributions.
    
    Returns: Dictionary with unique counts and top values
    """
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    profile = {}
    for col in categorical_cols:
        profile[col] = {
            'unique_count': int(df[col].nunique()),
            'top_values': {str(k): int(v) for k, v in df[col].value_counts().head(top_n).to_dict().items()},
            'null_count': int(df[col].isnull().sum())
        }
    
    return profile


def identify_quality_issues(df, null_threshold=30, duplicate_threshold=5):
    """
    Identify data quality problems based on thresholds.
    
    Returns: List of issues found with severity and recommendations
    """
    issues = []
    total_len = len(df)
    
    # Check nulls
    null_pcts = (df.isnull().sum() / total_len) * 100 if total_len > 0 else pd.Series(0, index=df.columns)
    for col, pct in null_pcts.items():
        if pct > null_threshold:
            issues.append({
                'type': 'High nulls',
                'column': col,
                'severity': 'HIGH',
                'value': f"{pct:.1f}% missing",
                'recommendation': 'Consider imputation or column exclusion'
            })
    
    # Check duplicates
    dup_count = df.duplicated().sum()
    dup_pct = (dup_count / total_len) * 100 if total_len > 0 else 0.0
    if dup_pct > duplicate_threshold:
        issues.append({
            'type': 'High duplicates',
            'column': 'Full row',
            'severity': 'HIGH',
            'value': f"{dup_pct:.1f}% duplicated",
            'recommendation': 'Deduplication required before analysis'
        })
    
    # Check for invalid ranges
    for col in df.select_dtypes(include=[np.number]).columns:
        if (df[col] < 0).any() and 'amount' in col.lower():
            issues.append({
                'type': 'Invalid range',
                'column': col,
                'severity': 'MEDIUM',
                'value': f"Contains negative values",
                'recommendation': 'Investigate negative entries'
            })
    
    return issues


def generate_profile_report(df, filepath):
    """
    Generate complete data quality report and save to JSON.
    
    Returns: Complete profile report dictionary
    """
    report = {
        'dataset': filepath,
        'record_count': len(df),
        'column_count': len(df.columns),
        'nulls_and_duplicates': profile_nulls_and_duplicates(df),
        'numerical_stats': profile_numerical_columns(df).to_dict(),
        'categorical_stats': profile_categorical_columns(df),
        'quality_issues': identify_quality_issues(df)
    }
    
    # Resolve output path and save report
    output_path = 'output/profile_report.json'
    if not os.path.isabs(output_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.abspath(os.path.join(script_dir, "..", "output"))
        os.makedirs(output_dir, exist_ok=True)
        resolved_output_path = os.path.join(output_dir, "profile_report.json")
    else:
        resolved_output_path = output_path
        os.makedirs(os.path.dirname(resolved_output_path), exist_ok=True)

    with open(resolved_output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, default=str)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"DATA QUALITY PROFILE: {filepath}")
    print(f"{'='*60}")
    print(f"Records: {report['record_count']}")
    print(f"Columns: {report['column_count']}")
    print(f"\nQuality Issues Found: {len(report['quality_issues'])}")
    for issue in report['quality_issues']:
        print(f"  [{issue['severity']}] {issue['type']} in {issue['column']}")
        print(f"    Value: {issue['value']} → {issue['recommendation']}")
    print(f"{'='*60}\n")
    
    return report


def load_dataset(filepath):
    """Helper function to load dataset with fallback path resolution."""
    resolved_path = filepath
    if not os.path.exists(resolved_path) and not os.path.isabs(filepath):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        alt_path = os.path.abspath(os.path.join(script_dir, "..", filepath))
        if os.path.exists(alt_path):
            resolved_path = alt_path

    if not os.path.exists(resolved_path):
        raise FileNotFoundError(f"Error: Dataset file not found at '{filepath}'.")

    return pd.read_csv(resolved_path)


if __name__ == "__main__":
    target_file = "data/raw/sample.csv"
    if len(sys.argv) > 1:
        target_file = sys.argv[1]
        
    try:
        data = load_dataset(target_file)
        generate_profile_report(data, target_file)
    except Exception as e:
        print(f"CRITICAL ERROR: Data profiling failed. Details: {e}")
        sys.exit(1)
