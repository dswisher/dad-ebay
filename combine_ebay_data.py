#!/usr/bin/env python3
"""
Combine eBay purchase history Excel files into a single CSV file.

This script reads all Excel files from the RAW directory that match the pattern
'Ebay_Purchase_History_*.xlsx' and combines them into a single CSV file.
"""

import pandas as pd
from pathlib import Path
import sys


def combine_ebay_files(raw_dir='RAW', output_file='ebay_combined.csv'):
    """
    Combine all eBay purchase history Excel files into a single CSV.

    Args:
        raw_dir: Directory containing the Excel files (default: 'RAW')
        output_file: Output CSV filename (default: 'ebay_combined.csv')

    Returns:
        Number of rows in the combined dataset
    """
    raw_path = Path(raw_dir)

    if not raw_path.exists():
        print(f"Error: Directory '{raw_dir}' does not exist.")
        sys.exit(1)

    # Find all Excel files matching the pattern
    excel_files = sorted(raw_path.glob('Ebay_Purchase_History_*.xlsx'))

    # Filter out temporary Excel files (starting with ~$)
    excel_files = [f for f in excel_files if not f.name.startswith('~$')]

    if not excel_files:
        print(f"Error: No Excel files found in '{raw_dir}' directory.")
        sys.exit(1)

    print(f"Found {len(excel_files)} Excel files to process:")
    for file in excel_files:
        print(f"  - {file.name}")

    # Read and combine all Excel files
    all_data = []
    for file in excel_files:
        try:
            df = pd.read_excel(file)
            year = file.stem.split('_')[-1]  # Extract year from filename
            df['SourceYear'] = year  # Add source year column
            all_data.append(df)
            print(f"  ✓ Read {file.name}: {len(df)} rows")
        except Exception as e:
            print(f"  ✗ Error reading {file.name}: {e}")
            continue

    if not all_data:
        print("Error: No data was successfully read from any files.")
        sys.exit(1)

    # Combine all dataframes
    combined_df = pd.concat(all_data, ignore_index=True)

    # Save to CSV
    combined_df.to_csv(output_file, index=False)

    print(f"\n✓ Successfully combined {len(combined_df)} rows into '{output_file}'")
    print(f"\nColumns: {', '.join(combined_df.columns.tolist())}")

    return len(combined_df)


if __name__ == '__main__':
    combine_ebay_files()
