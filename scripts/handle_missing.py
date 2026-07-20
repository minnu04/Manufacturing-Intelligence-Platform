"""
Missing Value Analysis & Imputation Script
Manufacturing Intelligence Platform (MIP)

This script provides modular imputation strategies for handling missing data in manufacturing
and analytics datasets, documents imputation business logic, and validates before/after metrics.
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


def analyze_missing_values(df):
    """
    Compute null counts and percentages before treatment.
    
    Returns: DataFrame with analysis of missing data by column
    """
    total_rows = len(df)
    missing_analysis = pd.DataFrame({
        'column': df.columns,
        'null_count': df.isnull().sum().values,
        'null_percentage': (df.isnull().sum() / total_rows * 100).round(2).values if total_rows > 0 else 0.0,
        'data_type': df.dtypes.values,
        'null_meaning': ''  # To be filled based on column context
    })
    
    print("="*70)
    print("BEFORE IMPUTATION - Missing Value Analysis")
    print("="*70)
    print(missing_analysis.to_string(index=False))
    print(f"\nTotal rows: {total_rows}")
    print(f"Total cells: {total_rows * len(df.columns)}")
    print(f"Missing cells: {df.isnull().sum().sum()}")
    print("="*70)
    
    return missing_analysis


def impute_mean_median(df, numerical_cols, strategy='median'):
    """Fill numerical nulls with mean or median."""
    df_imputed = df.copy()
    for col in numerical_cols:
        if col in df_imputed.columns and df_imputed[col].isnull().sum() > 0:
            null_count = int(df_imputed[col].isnull().sum())
            fill_value = df_imputed[col].median() if strategy == 'median' else df_imputed[col].mean()
            df_imputed[col] = df_imputed[col].fillna(fill_value)
            print(f"  ✓ {col}: filled {null_count} nulls with {strategy} ({fill_value:.2f})")
    return df_imputed


def impute_mode(df, categorical_cols):
    """Fill categorical nulls with mode (most common value)."""
    df_imputed = df.copy()
    for col in categorical_cols:
        if col in df_imputed.columns and df_imputed[col].isnull().sum() > 0:
            null_count = int(df_imputed[col].isnull().sum())
            modes = df_imputed[col].mode()
            if not modes.empty:
                mode_val = modes[0]
                df_imputed[col] = df_imputed[col].fillna(mode_val)
                print(f"  ✓ {col}: filled {null_count} nulls with mode '{mode_val}'")
    return df_imputed


def impute_forward_fill(df, time_series_cols):
    """Fill with previous value (for time-series data)."""
    df_imputed = df.copy()
    for col in time_series_cols:
        if col in df_imputed.columns and df_imputed[col].isnull().sum() > 0:
            null_count = int(df_imputed[col].isnull().sum())
            df_imputed[col] = df_imputed[col].ffill()
            print(f"  ✓ {col}: forward-filled {null_count} nulls")
    return df_imputed


def drop_rows_with_nulls(df, critical_cols):
    """Drop rows where critical columns are null."""
    valid_cols = [c for c in critical_cols if c in df.columns]
    if not valid_cols:
        return df
    rows_before = len(df)
    df_imputed = df.dropna(subset=valid_cols)
    rows_dropped = rows_before - len(df_imputed)
    print(f"  ✓ Dropped {rows_dropped} rows with null in: {valid_cols}")
    return df_imputed


def document_imputation_decisions(df_original, df_imputed):
    """Document all imputation decisions with business justification."""
    
    amount_nulls = int(df_original['amount'].isnull().sum()) if 'amount' in df_original else 0
    amount_median = float(df_original['amount'].median()) if ('amount' in df_original and pd.notna(df_original['amount'].median())) else None
    
    email_nulls = int(df_original['email'].isnull().sum()) if 'email' in df_original else 0
    status_date_nulls = int(df_original['status_date'].isnull().sum()) if 'status_date' in df_original else 0

    decisions = {
        'amount': {
            'column_type': 'numerical',
            'null_count_before': amount_nulls,
            'strategy': 'median_imputation',
            'value_used': amount_median,
            'business_reasoning': 'Median purchase amount is representative of typical transaction. Mean would be skewed by high-value outliers. Maintains distribution integrity.',
            'risk_assessment': 'Low - median is stable metric resistant to outliers'
        },
        'email': {
            'column_type': 'categorical_identifier',
            'null_count_before': email_nulls,
            'strategy': 'drop_rows',
            'rows_affected': email_nulls,
            'business_reasoning': 'Email is critical for customer contact and marketing campaigns. Rows without email cannot be used for outreach. Data is incomplete.',
            'risk_assessment': 'Low - only affects small percentage of data'
        },
        'status_date': {
            'column_type': 'datetime_series',
            'null_count_before': status_date_nulls,
            'strategy': 'forward_fill',
            'interpretation': 'Assumes last known status date is still valid until changed',
            'business_reasoning': 'For time-series analysis, forward fill preserves temporal continuity. Status typically does not change frequently.',
            'risk_assessment': 'Medium - assumes no change between observations'
        }
    }
    
    output_path = 'output/imputation_decisions.json'
    if not os.path.isabs(output_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.abspath(os.path.join(script_dir, "..", "output"))
        os.makedirs(output_dir, exist_ok=True)
        resolved_output_path = os.path.join(output_dir, "imputation_decisions.json")
    else:
        resolved_output_path = output_path
        os.makedirs(os.path.dirname(resolved_output_path), exist_ok=True)

    with open(resolved_output_path, 'w', encoding='utf-8') as f:
        json.dump(decisions, f, indent=2, default=str)
    
    return decisions


def validate_imputation(df_original, df_imputed):
    """Compare metrics before and after imputation."""
    
    print("\n" + "="*70)
    print("AFTER IMPUTATION - Validation Report")
    print("="*70)
    print(f"Total rows before: {len(df_original)}")
    print(f"Total rows after:  {len(df_imputed)}")
    print(f"Rows removed: {len(df_original) - len(df_imputed)}")
    print(f"\nTotal nulls before: {df_original.isnull().sum().sum()}")
    print(f"Total nulls after:  {df_imputed.isnull().sum().sum()}")
    
    total_imputed = len(df_imputed)
    missing_after = pd.DataFrame({
        'column': df_imputed.columns,
        'null_count_after': df_imputed.isnull().sum().values,
        'null_percentage_after': (df_imputed.isnull().sum() / total_imputed * 100).round(2).values if total_imputed > 0 else 0.0
    })
    
    print("\nNull values by column after imputation:")
    print(missing_after.to_string(index=False))
    print("="*70)
    
    return missing_after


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
    target_file = 'data/raw/missing_data.csv'
    if not os.path.exists(target_file) and not os.path.exists(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", target_file))):
        if os.path.exists('data/raw/raw_data.csv'):
            target_file = 'data/raw/raw_data.csv'
        elif len(sys.argv) > 1:
            target_file = sys.argv[1]

    # Load data
    df_original = load_dataset(target_file)
    df = df_original.copy()
    
    # Step 1: Analyze missing before treatment
    print("Step 1: Analyzing missing values...")
    analyze_missing_values(df)
    
    # Step 2: Apply strategy-specific imputation
    print("\nStep 2: Applying imputation strategies...")
    
    # Drop rows with nulls in critical columns
    critical_cols = [c for c in ['customer_id', 'email'] if c in df.columns]
    if critical_cols:
        df = drop_rows_with_nulls(df, critical_cols)
    
    # Impute numerical columns
    num_cols = [c for c in ['amount', 'quantity'] if c in df.columns]
    if num_cols:
        df = impute_mean_median(df, num_cols, strategy='median')
    
    # Impute categorical columns
    cat_cols = [c for c in ['category', 'region', 'name'] if c in df.columns]
    if cat_cols:
        df = impute_mode(df, cat_cols)
    
    # Impute time-series columns
    ts_cols = [c for c in ['last_updated', 'status_date'] if c in df.columns]
    if ts_cols:
        df = impute_forward_fill(df, ts_cols)
    
    # Step 3: Document decisions
    print("\nStep 3: Documenting imputation decisions...")
    document_imputation_decisions(df_original, df)
    
    # Step 4: Validate results
    print("\nStep 4: Validating imputation...")
    validate_imputation(df_original, df)
    
    # Save cleaned data
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.abspath(os.path.join(script_dir, "..", "data", "processed"))
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "cleaned_data.csv")
    df.to_csv(output_path, index=False)
    print(f"\n✓ Cleaned data saved to data/processed/cleaned_data.csv")
