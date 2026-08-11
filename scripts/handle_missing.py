"""
Missing Value Detection & Imputation Module for the Manufacturing Intelligence Platform.

This script implements functions to analyze missing values, perform various
imputation strategies (mean/median, mode, forward fill), drop rows with nulls in
critical columns, document decisions in a JSON report, and validate the results.
"""

import json
import os
import sys
import numpy as np
import pandas as pd

# Ensure standard output supports UTF-8 encoding (e.g. for printing symbols/tables on Windows)
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def analyze_missing_values(df):
    """
    Computes missing value counts and percentages for each column.

    Args:
        df (pd.DataFrame): The DataFrame to analyze.

    Returns:
        dict: A dictionary mapping column names to their missing counts and percentages.
    """
    total_records = len(df)
    analysis = {}
    
    for col in df.columns:
        missing_count = int(df[col].isnull().sum())
        missing_percentage = (missing_count / total_records * 100) if total_records > 0 else 0.0
        analysis[col] = {
            "missing_count": missing_count,
            "missing_percentage": round(missing_percentage, 2)
        }
        
    return analysis


def impute_mean_median(df, numerical_cols, strategy='median'):
    """
    Imputes missing values in numerical columns using mean or median.

    Args:
        df (pd.DataFrame): The DataFrame to impute.
        numerical_cols (list): List of numerical column names.
        strategy (str): 'mean' or 'median'. Defaults to 'median'.

    Returns:
        pd.DataFrame: A copy of the DataFrame with imputed values.
    """
    df_copy = df.copy()
    for col in numerical_cols:
        if col not in df_copy.columns:
            continue
        
        # Calculate imputation value
        if strategy == 'mean':
            fill_value = df_copy[col].mean()
        elif strategy == 'median':
            fill_value = df_copy[col].median()
        else:
            raise ValueError(f"Unsupported strategy '{strategy}'. Use 'mean' or 'median'.")
            
        # Fallback if the entire column is null
        if pd.isnull(fill_value):
            fill_value = 0.0
            
        df_copy[col] = df_copy[col].fillna(fill_value)
        
    return df_copy


def impute_mode(df, categorical_cols):
    """
    Imputes missing values in categorical columns using the mode.

    Args:
        df (pd.DataFrame): The DataFrame to impute.
        categorical_cols (list): List of categorical column names.

    Returns:
        pd.DataFrame: A copy of the DataFrame with imputed values.
    """
    df_copy = df.copy()
    for col in categorical_cols:
        if col not in df_copy.columns:
            continue
            
        mode_series = df_copy[col].mode()
        if not mode_series.empty:
            fill_value = mode_series.iloc[0]
        else:
            fill_value = "Unknown"
            
        df_copy[col] = df_copy[col].fillna(fill_value)
        
    return df_copy


def impute_forward_fill(df, time_series_cols):
    """
    Imputes missing values in time-series columns using forward-fill.
    Sorts the DataFrame by machine_id and date to maintain correct sequence,
    and groups by machine_id to prevent cross-machine state propagation.

    Args:
        df (pd.DataFrame): The DataFrame to impute.
        time_series_cols (list): List of time-series column names.

    Returns:
        pd.DataFrame: A copy of the DataFrame with forward-filled values.
    """
    df_copy = df.copy()
    
    # Sort dataset by machine_id and date if available, to ensure correct time sequence
    if 'machine_id' in df_copy.columns and 'date' in df_copy.columns:
        df_copy = df_copy.sort_values(by=['machine_id', 'date'])
    elif 'date' in df_copy.columns:
        df_copy = df_copy.sort_values(by='date')
        
    for col in time_series_cols:
        if col not in df_copy.columns:
            continue
            
        # Perform group-wise forward fill, with a backward-fill fallback for initial NaNs
        if 'machine_id' in df_copy.columns:
            df_copy[col] = df_copy.groupby('machine_id')[col].ffill().bfill()
        else:
            df_copy[col] = df_copy[col].ffill().bfill()
            
    return df_copy


def drop_rows_with_nulls(df, critical_cols):
    """
    Drops rows where critical columns contain missing values.

    Args:
        df (pd.DataFrame): The DataFrame to clean.
        critical_cols (list): List of critical column names.

    Returns:
        pd.DataFrame: A copy of the DataFrame without nulls in critical columns.
    """
    return df.dropna(subset=critical_cols)


def document_imputation_decisions(df_original, df_imputed):
    """
    Compares the original and imputed DataFrames to document data quality
    and cleaning actions.

    Args:
        df_original (pd.DataFrame): Original DataFrame before cleaning.
        df_imputed (pd.DataFrame): Processed DataFrame after imputation and drops.

    Returns:
        dict: A structured report containing imputation decisions.
    """
    # Align the original DataFrame to the kept rows in the imputed DataFrame
    df_orig_aligned = df_original.loc[df_imputed.index]
    
    column_strategies = {
        "machine_id": "drop",
        "date": "drop",
        "uptime_hours": "median",
        "duration_hours": "mean",
        "maintenance_type": "mode",
        "technician": "mode",
        "status": "forward_fill"
    }
    
    decisions = {
        "summary": {
            "original_row_count": len(df_original),
            "imputed_row_count": len(df_imputed),
            "rows_dropped": len(df_original) - len(df_imputed)
        },
        "columns": {}
    }
    
    for col in df_original.columns:
        orig_nulls = int(df_original[col].isnull().sum())
        imputed_nulls = int(df_imputed[col].isnull().sum())
        
        orig_nulls_aligned = int(df_orig_aligned[col].isnull().sum())
        filled_count = orig_nulls_aligned - imputed_nulls
        dropped_count = orig_nulls - orig_nulls_aligned
        
        strategy = column_strategies.get(col, "none")
        imputed_value = None
        
        if filled_count > 0:
            filled_mask = df_orig_aligned[col].isnull() & df_imputed[col].notnull()
            unique_filled = df_imputed.loc[filled_mask, col].unique()
            
            if strategy == "forward_fill":
                imputed_values_list = [val.item() if hasattr(val, 'item') else val for val in unique_filled]
                imputed_value = imputed_values_list[0] if len(imputed_values_list) == 1 else imputed_values_list
            else:
                if len(unique_filled) >= 1:
                    val = unique_filled[0]
                    imputed_value = val.item() if hasattr(val, 'item') else val
        
        decisions["columns"][col] = {
            "original_null_count": orig_nulls,
            "final_null_count": imputed_nulls,
            "filled_count": filled_count,
            "dropped_due_to_null_count": dropped_count,
            "strategy_applied": strategy if (filled_count > 0 or dropped_count > 0) else "none",
            "imputed_value": imputed_value
        }
        
    return decisions


def validate_imputation(df_original, df_imputed):
    """
    Validates that the imputed DataFrame is clean and structured.

    Args:
        df_original (pd.DataFrame): The original DataFrame.
        df_imputed (pd.DataFrame): The imputed DataFrame.

    Returns:
        dict: Validation results.
    """
    null_counts = df_imputed.isnull().sum()
    has_remaining_nulls = null_counts.sum() > 0
    
    validation = {
        "is_valid": not has_remaining_nulls,
        "remaining_null_counts": null_counts.to_dict(),
        "shape_checks": {
            "original_shape": list(df_original.shape),
            "imputed_shape": list(df_imputed.shape)
        }
    }
    
    return validation


def main():
    # Define file paths
    raw_data_path = 'data/raw/missing_data.csv'
    decisions_path = 'output/imputation_decisions.json'
    cleaned_data_path = 'data/processed/cleaned_data.csv'
    
    # 1. Load Raw Dataset
    print(f"Loading raw dataset from {raw_data_path}...")
    if not os.path.exists(raw_data_path):
        print(f"Error: Raw file not found at {raw_data_path}")
        sys.exit(1)
        
    df_raw = pd.read_csv(raw_data_path)
    print(f"Raw DataFrame Shape: {df_raw.shape}")
    print("-" * 60)
    
    # 2. Analyze Missing Values in Raw Dataset
    print("Initial Missing Value Analysis:")
    analysis = analyze_missing_values(df_raw)
    for col, stats in analysis.items():
        print(f"  Column '{col}': {stats['missing_count']} missing ({stats['missing_percentage']}%)")
    print("-" * 60)
    
    # 3. Apply Dropping for Critical Columns
    critical_columns = ['machine_id', 'date']
    print(f"Dropping rows with missing critical columns: {critical_columns}")
    df_cleaned = drop_rows_with_nulls(df_raw, critical_columns)
    print(f"DataFrame Shape after drops: {df_cleaned.shape}")
    print("-" * 60)
    
    # 4. Perform Imputations
    # Numerical Column Imputations
    print("Imputing numerical columns:")
    # uptime_hours: strategy='median'
    print("  uptime_hours (strategy: median)")
    df_cleaned = impute_mean_median(df_cleaned, ['uptime_hours'], strategy='median')
    # duration_hours: strategy='mean' (or 'median' as fallback, let's use mean)
    print("  duration_hours (strategy: mean)")
    df_cleaned = impute_mean_median(df_cleaned, ['duration_hours'], strategy='mean')
    
    # Categorical Column Imputations
    categorical_cols = ['maintenance_type', 'technician']
    print(f"Imputing categorical columns using mode: {categorical_cols}")
    df_cleaned = impute_mode(df_cleaned, categorical_cols)
    
    # Time Series Column Imputations
    time_series_cols = ['status']
    print(f"Imputing time-series columns using forward-fill: {time_series_cols}")
    df_cleaned = impute_forward_fill(df_cleaned, time_series_cols)
    
    # 5. Document Decisions
    print("Documenting imputation decisions...")
    decisions = document_imputation_decisions(df_raw, df_cleaned)
    
    # Ensure directory exists and write decisions to JSON
    os.makedirs(os.path.dirname(decisions_path), exist_ok=True)
    with open(decisions_path, 'w', encoding='utf-8') as f:
        json.dump(decisions, f, indent=2)
    print(f"Imputation decisions saved to: {decisions_path}")
    print("-" * 60)
    
    # 6. Validate Imputation
    print("Validating cleaned dataset...")
    validation = validate_imputation(df_raw, df_cleaned)
    print(f"Validation result: {'PASSED' if validation['is_valid'] else 'FAILED'}")
    if not validation['is_valid']:
        print("Remaining null values:")
        for col, count in validation['remaining_null_counts'].items():
            if count > 0:
                print(f"  {col}: {count} nulls")
    print("-" * 60)
    
    # 7. Save Cleaned Dataset
    # Sort and reset index at the very end when saving
    df_final = df_cleaned.sort_values(by=['machine_id', 'date']).reset_index(drop=True)
    os.makedirs(os.path.dirname(cleaned_data_path), exist_ok=True)
    df_final.to_csv(cleaned_data_path, index=False)
    print(f"Cleaned dataset saved to: {cleaned_data_path}")
    print("=" * 60)
    print(" IMPUTATION WORKFLOW COMPLETED SUCCESSFULLY ")
    print("=" * 60)


if __name__ == '__main__':
    main()
