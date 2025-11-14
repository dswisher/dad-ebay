#!/usr/bin/env python3
"""
Combine eBay purchase history Excel file into a single CSV file.

This script reads the ebay-purchase-history.xlsx file.
which contains one tab per year, and combines all tabs into a single CSV file.
"""

import pandas as pd
from pathlib import Path
import sys


def combine_ebay_files(raw_dir='.', input_file='ebay-purchase-history.xlsx', output_file='ebay_combined.csv'):
    """
    Combine all tabs from eBay purchase history Excel file into a single CSV.

    Args:
        raw_dir: Directory containing the Excel file (default: '.')
        input_file: Input Excel filename (default: 'ebay-purchase-history.xlsx')
        output_file: Output CSV filename (default: 'ebay_combined.csv')

    Returns:
        Number of rows in the combined dataset
    """
    raw_path = Path(raw_dir)

    if not raw_path.exists():
        print(f"Error: Directory '{raw_dir}' does not exist.")
        sys.exit(1)

    # Build path to the Excel file
    excel_file_path = raw_path / input_file

    if not excel_file_path.exists():
        print(f"Error: File '{excel_file_path}' does not exist.")
        sys.exit(1)

    print(f"Reading Excel file: {excel_file_path}")

    # Read all sheets from the Excel file
    try:
        excel_data = pd.read_excel(excel_file_path, sheet_name=None)
    except Exception as e:
        print(f"Error: Failed to read Excel file: {e}")
        sys.exit(1)

    # Sort sheet names chronologically (oldest to newest)
    sorted_sheet_names = sorted(excel_data.keys())

    print(f"Found {len(excel_data)} tabs to process:")
    for sheet_name in sorted_sheet_names:
        print(f"  - {sheet_name}")

    # Read and combine all tabs in chronological order
    all_data = []
    for sheet_name in sorted_sheet_names:
        df = excel_data[sheet_name]
        try:
            # Add source year column based on tab name
            df['SourceYear'] = sheet_name
            all_data.append(df)
            print(f"  ✓ Read tab '{sheet_name}': {len(df)} rows")
        except Exception as e:
            print(f"  ✗ Error processing tab '{sheet_name}': {e}")
            continue

    if not all_data:
        print("Error: No data was successfully read from any tabs.")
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
