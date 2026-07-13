import os
import sys
import io
import pandas as pd

# Fix for Windows console encoding issues with unicode checkmark character (✓)
if sys.platform.startswith('win'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def ingest_data(filepath):
    """
    Load data from a file and return a Pandas DataFrame.

    Input:
        filepath (str): The path to the input CSV file.
    Output:
        pd.DataFrame: Loaded dataset.
    Assumptions & Constraints:
        - The file must be in CSV format and have a header row.
        - The file must exist at the given path or relative to the script directory.
    """
    # Check if the file exists at the given path; if not, try resolving relative to the script
    resolved_path = filepath
    if not os.path.exists(resolved_path) and not os.path.isabs(filepath):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        alt_path = os.path.abspath(os.path.join(script_dir, "..", filepath))
        if os.path.exists(alt_path):
            resolved_path = alt_path

    # Verify file existence and raise a descriptive error if not found
    if not os.path.exists(resolved_path):
        raise FileNotFoundError(
            f"Error: The input data file could not be found.\n"
            f"Attempted paths:\n"
            f"  - Local CWD: {os.path.abspath(filepath)}\n"
            f"  - Script relative: {os.path.abspath(os.path.join(os.path.dirname(__file__), '..', filepath)) if not os.path.isabs(filepath) else 'N/A'}"
        )

    # Read data from the CSV file
    df = pd.read_csv(resolved_path)
    return df

def process_data(df):
    """
    Transform raw data into analysis-ready format.

    Input:
        df (pd.DataFrame): Pandas DataFrame with raw data.
    Output:
        pd.DataFrame: Cleaned DataFrame with nulls filled and duplicates removed.
    Assumptions & Constraints:
        - The input must be a valid Pandas DataFrame.
        - Numerical columns are filled with their respective column medians.
    """
    # Remove exact duplicates (rows where all values are identical)
    df = df.drop_duplicates()

    # Fill missing values in numerical columns with their column median
    for col in df.select_dtypes(include=['number']).columns:
        median_value = df[col].median()
        # Only fill if the median is a valid number (e.g. not all values in the column are NaN)
        if pd.notna(median_value):
            df[col] = df[col].fillna(median_value)

    return df

def output_results(df, output_path):
    """
    Save processed data to a file and print execution confirmation.

    Input:
        df (pd.DataFrame): The processed Pandas DataFrame to save.
        output_path (str): The target file path for the output CSV.
    Output:
        None (saves file to disk and prints status messages).
    Assumptions & Constraints:
        - The output path parent directory must be writable.
        - Overwrites existing files at the destination.
    """
    # Resolve output path relative to script parent if the local output directory does not exist
    resolved_path = output_path
    if not os.path.isabs(output_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if not os.path.exists(os.path.dirname(output_path)):
            resolved_path = os.path.abspath(os.path.join(script_dir, "..", output_path))

    # Ensure parent directory of the output path exists
    output_dir = os.path.dirname(resolved_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    # Save the processed data to CSV format
    df.to_csv(resolved_path, index=False)

    # Print execution confirmation details exactly as requested
    print(f"✓ Data successfully processed")
    print(f"✓ Rows processed: {len(df)}")
    print(f"✓ Output saved to {output_path}")

if __name__ == "__main__":
    try:
        data = ingest_data("data/raw/sample.csv")
        processed = process_data(data)
        output_results(processed, "output/processed.csv")
    except Exception as e:
        print(f"CRITICAL ERROR: Workflow execution failed.")
        print(f"Details: {e}")
        import sys
        sys.exit(1)
