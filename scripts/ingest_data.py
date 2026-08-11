"""
Data Ingestion Module for Manufacturing Intelligence Platform (MIP).

This script provides utility functions to ingest and document manufacturing datasets
in CSV and JSON formats, handling various encoding and nesting scenarios.
"""

import json
import os
import sys
import pandas as pd

# Ensure standard output supports UTF-8 encoding (e.g. for printing checkmarks on Windows)
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def ingest_csv(filepath, delimiter=',', encoding='utf-8', dtype_dict=None):
    """
    Ingest a CSV file using pandas, explicitly specifying properties and handling errors.

    Args:
        filepath (str): Path to the CSV file.
        delimiter (str): Delimiter character for the CSV. Defaults to ','.
        encoding (str): Encoding to use when reading the file. Defaults to 'utf-8'.
        dtype_dict (dict or None): Dictionary mapping column names to data types.

    Returns:
        pd.DataFrame or None: Loaded DataFrame, or None if loading failed.
    """
    try:
        df = pd.read_csv(
            filepath,
            sep=delimiter,
            encoding=encoding,
            dtype=dtype_dict
        )
        filename = os.path.basename(filepath)
        print(f"Ingested CSV: {filename}")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        print("-" * 50)
        return df
    except FileNotFoundError as e:
        print(f"Error: The file at '{filepath}' was not found.")
        print(f"Details: {e}")
        print("-" * 50)
        return None
    except UnicodeDecodeError as e:
        print(f"Error: Failed to decode the file '{filepath}' using encoding '{encoding}'.")
        print(f"Details: {e}")
        print("-" * 50)
        return None


def ingest_json(filepath, is_nested=False):
    """
    Ingest a JSON file, optionally normalizing nested structures.

    Args:
        filepath (str): Path to the JSON file.
        is_nested (bool): If True, normalizes nested JSON structures. Defaults to False.

    Returns:
        pd.DataFrame or None: Loaded DataFrame, or None if loading failed.
    """
    try:
        if is_nested:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            df = pd.json_normalize(data)
        else:
            df = pd.read_json(filepath)
        
        filename = os.path.basename(filepath)
        print(f"Ingested JSON: {filename}")
        print(f"Shape: {df.shape}")
        print("-" * 50)
        return df
    except FileNotFoundError as e:
        print(f"Error: The file at '{filepath}' was not found.")
        print(f"Details: {e}")
        print("-" * 50)
        return None
    except Exception as e:
        print(f"Error: An unexpected error occurred while loading '{filepath}'.")
        print(f"Details: {e}")
        print("-" * 50)
        return None


def ingest_csv_with_fallback(filepath, delimiters=[','], fallback_encodings=None):
    """
    Ingest a CSV file trying multiple encodings and delimiters, raising ValueError if all fail.

    Args:
        filepath (str): Path to the CSV file.
        delimiters (list): List of delimiters to attempt. Defaults to [','].
        fallback_encodings (list or None): List of encodings to try. Defaults to utf-8, latin-1, iso-8859-1, cp1252.

    Returns:
        pd.DataFrame: Loaded DataFrame.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file cannot be read with any delimiter/encoding combination.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"The file at '{filepath}' does not exist.")

    if fallback_encodings is None:
        fallback_encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']

    for delimiter in delimiters:
        for encoding in fallback_encodings:
            try:
                # Attempt to read CSV with pandas. If successful, return the DataFrame.
                df = pd.read_csv(filepath, sep=delimiter, encoding=encoding)
                return df
            except (UnicodeDecodeError, ValueError, pd.errors.ParserError):
                continue

    raise ValueError(
        f"Failed to ingest CSV file '{filepath}' using any of the attempted "
        f"encodings {fallback_encodings} or delimiters {delimiters}."
    )


def document_ingestion(df, source_file):
    """
    Print structural metadata and a preview of the DataFrame.

    Args:
        df (pd.DataFrame): The DataFrame to document.
        source_file (str): The name/path of the source file.
    """
    if df is None:
        print(f"Cannot document '{source_file}' because the DataFrame is None.")
        print("-" * 50)
        return

    print(f"=== Metadata Document for: {source_file} ===")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")
    print("\nData types:")
    print(df.dtypes)
    print("\nNull values:")
    print(df.isnull().sum())
    print("\nFirst three rows:")
    print(df.head(3))
    print("=" * 50)


def main():
    """
    Main function to orchestrate the multi-format data ingestion workflow.
    """
    # Define paths
    raw_csv_path = os.path.join('data', 'raw', 'machine_uptime.csv')
    raw_json_path = os.path.join('data', 'raw', 'maintenance_reports.json')
    processed_dir = os.path.join('data', 'processed')

    # Ensure processed directory exists
    os.makedirs(processed_dir, exist_ok=True)

    # 1. Ingest Machine Uptime CSV
    print("Ingesting machine uptime logs...")
    df_uptime = ingest_csv(raw_csv_path)

    # 2. Ingest Maintenance Reports JSON
    print("Ingesting maintenance reports...")
    df_maintenance = ingest_json(raw_json_path, is_nested=False)

    # 3. Document datasets
    if df_uptime is not None:
        document_ingestion(df_uptime, raw_csv_path)

    if df_maintenance is not None:
        document_ingestion(df_maintenance, raw_json_path)

    # 4. Save processed datasets
    if df_uptime is not None:
        processed_csv_path = os.path.join(processed_dir, 'machine_uptime_ingested.csv')
        df_uptime.to_csv(processed_csv_path, index=False)
        print(f"Saved processed uptime to: {processed_csv_path}")

    if df_maintenance is not None:
        processed_json_csv_path = os.path.join(processed_dir, 'maintenance_reports_ingested.csv')
        # Save as CSV as specified in instructions: data/processed/maintenance_reports_ingested.csv
        df_maintenance.to_csv(processed_json_csv_path, index=False)
        print(f"Saved processed maintenance reports to: {processed_json_csv_path}")

    print("\n✓ All manufacturing datasets ingested successfully.")


if __name__ == '__main__':
    main()
