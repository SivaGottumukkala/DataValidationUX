"""
Excel Validation with Smart Summary Row Handling

Handles files where:
- Same data overall
- Different number of rows
- Summary rows in different positions

Solution: Separate data rows from summary rows before comparison
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import sys


def identify_summary_rows(df):
    """
    Identify summary/total rows in DataFrame

    Summary rows typically have:
    - "Total" or ">>>" in early columns
    - Many empty cells
    - Different formatting from data rows

    Returns:
        tuple: (data_df, summary_df, summary_indices)
    """
    summary_indices = []

    for idx, row in df.iterrows():
        # Convert row to strings for pattern matching
        row_str = ' '.join([str(v) for v in row.values if pd.notna(v)]).lower()

        # Check for summary indicators
        is_summary = False

        # Pattern 1: Contains "total", "summary", ">>>"
        if any(keyword in row_str for keyword in ['total', 'summary', '>>>', '======', 'all shipments']):
            is_summary = True

        # Pattern 2: First few columns contain summary markers
        first_cols = [str(v) for v in row.iloc[:3].values]
        if any('>>>' in str(v) or '====' in str(v) or 'total' in str(v).lower()
               for v in first_cols):
            is_summary = True

        # Pattern 3: Row is mostly empty except for a few cells
        non_empty = row.notna().sum()
        if non_empty <= 3 and non_empty > 0:  # Only 1-3 non-empty cells
            # Check if those cells look like summaries
            values_str = ' '.join([str(v) for v in row.dropna().values]).lower()
            if any(word in values_str for word in ['shipments:', '>>>', 'total']):
                is_summary = True

        if is_summary:
            summary_indices.append(idx)

    # Split into data and summary DataFrames
    data_df = df.drop(summary_indices).reset_index(drop=True)
    summary_df = df.loc[summary_indices].reset_index(drop=True) if summary_indices else pd.DataFrame()

    return data_df, summary_df, summary_indices


def compare_data_rows(src_data, tgt_data):
    """Compare only data rows (excluding summaries)"""
    print(f"\nComparing DATA rows:")
    print(f"  Source: {len(src_data)} rows")
    print(f"  Target: {len(tgt_data)} rows")

    if len(src_data) != len(tgt_data):
        print(f"  WARNING: Different number of data rows!")
        print(f"  Difference: {abs(len(src_data) - len(tgt_data))} rows")

    # Get common columns
    common_cols = list(set(src_data.columns) & set(tgt_data.columns))

    # Compare row by row
    min_rows = min(len(src_data), len(tgt_data))
    mismatches = 0
    matches = 0
    mismatch_details = []

    for idx in range(min_rows):
        src_row = src_data.iloc[idx]
        tgt_row = tgt_data.iloc[idx]

        row_match = True
        diff_cols = []

        for col in common_cols:
            src_val = src_row[col]
            tgt_val = tgt_row[col]

            # Handle NaN
            if pd.isna(src_val) and pd.isna(tgt_val):
                continue
            if pd.isna(src_val) or pd.isna(tgt_val):
                row_match = False
                diff_cols.append((col, src_val, tgt_val))
                continue

            # Normalize and compare
            src_str = str(src_val).strip().lower()
            tgt_str = str(tgt_val).strip().lower()

            if src_str != tgt_str:
                row_match = False
                diff_cols.append((col, src_val, tgt_val))

        if row_match:
            matches += 1
        else:
            mismatches += 1
            if len(mismatch_details) < 5:  # Show first 5 mismatches
                mismatch_details.append((idx, diff_cols))

    print(f"\n  DATA ROWS COMPARISON:")
    print(f"    Matches: {matches}/{min_rows} ({matches/min_rows*100:.1f}%)")
    print(f"    Mismatches: {mismatches}/{min_rows}")

    # Show first few mismatches
    if mismatch_details:
        print(f"\n  FIRST {len(mismatch_details)} MISMATCHES:")
        for idx, diff_cols in mismatch_details:
            print(f"    Row {idx}:")
            for col, src_val, tgt_val in diff_cols[:3]:  # Show first 3 columns
                print(f"      {col}: '{src_val}' != '{tgt_val}'")

    return {
        'total_compared': min_rows,
        'matches': matches,
        'mismatches': mismatches,
        'extra_in_source': len(src_data) - min_rows,
        'extra_in_target': len(tgt_data) - min_rows
    }


def compare_summary_rows(src_summary, tgt_summary):
    """Compare summary rows"""
    print(f"\nComparing SUMMARY rows:")
    print(f"  Source: {len(src_summary)} summary rows")
    print(f"  Target: {len(tgt_summary)} summary rows")

    if len(src_summary) == 0 and len(tgt_summary) == 0:
        print("  No summary rows in either file")
        return {'match': True}

    # Extract summary values (numbers like "32", "66")
    def extract_numbers(df):
        numbers = []
        for idx, row in df.iterrows():
            row_str = ' '.join([str(v) for v in row.values if pd.notna(v)])
            import re
            nums = re.findall(r'\b\d+\b', row_str)
            numbers.extend([int(n) for n in nums])
        return numbers

    src_numbers = extract_numbers(src_summary)
    tgt_numbers = extract_numbers(tgt_summary)

    print(f"  Source summary numbers: {src_numbers}")
    print(f"  Target summary numbers: {tgt_numbers}")

    if sorted(src_numbers) == sorted(tgt_numbers):
        print("  [OK] SUMMARY VALUES MATCH!")
        return {'match': True}
    else:
        print("  [FAIL] SUMMARY VALUES DIFFER")
        return {'match': False}


def main():
    if len(sys.argv) < 3:
        print("Usage: python validate_with_summary_handling.py <source.xlsx> <target.xlsx>")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]

    print("="*100)
    print("EXCEL VALIDATION WITH SMART SUMMARY HANDLING")
    print("="*100)
    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")

    # Load files
    xl_src = pd.ExcelFile(source_file)
    xl_tgt = pd.ExcelFile(target_file)

    common_sheets = set(xl_src.sheet_names) & set(xl_tgt.sheet_names)
    print(f"\nSheets to validate: {len(common_sheets)}")

    for sheet in sorted(common_sheets):
        print("\n" + "="*100)
        print(f"SHEET: {sheet}")
        print("="*100)

        # Load sheet
        df_src = pd.read_excel(source_file, sheet_name=sheet)
        df_tgt = pd.read_excel(target_file, sheet_name=sheet)

        print(f"\nOriginal dimensions:")
        print(f"  Source: {df_src.shape[0]} rows x {df_src.shape[1]} columns")
        print(f"  Target: {df_tgt.shape[0]} rows x {df_tgt.shape[1]} columns")

        # Identify and separate summary rows
        print(f"\nIdentifying summary rows...")
        src_data, src_summary, src_summary_idx = identify_summary_rows(df_src)
        tgt_data, tgt_summary, tgt_summary_idx = identify_summary_rows(df_tgt)

        print(f"  Source: {len(src_summary_idx)} summary rows at positions {src_summary_idx}")
        print(f"  Target: {len(tgt_summary_idx)} summary rows at positions {tgt_summary_idx}")

        # Compare data rows
        data_result = compare_data_rows(src_data, tgt_data)

        # Compare summary rows
        summary_result = compare_summary_rows(src_summary, tgt_summary)

        # Overall result
        print("\n" + "-"*100)
        print("FINAL VERDICT:")
        print("-"*100)

        if data_result['matches'] == data_result['total_compared'] and summary_result['match']:
            print("[SUCCESS] FILES ARE IDENTICAL")
            print(f"  - All {data_result['matches']} data rows match")
            print(f"  - Summary values match")
        else:
            print("[DIFFERENCES FOUND] FILES HAVE DIFFERENCES")
            if data_result['mismatches'] > 0:
                print(f"  - {data_result['mismatches']} data row mismatches")
            if not summary_result['match']:
                print(f"  - Summary values differ")


if __name__ == '__main__':
    main()
