"""
Test script to verify validation logic is working correctly
Tests the exact scenario from the screenshots
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Create test data matching the screenshots
test_data = {
    'Column1': ['Dry Van', 'Dry Van', 'Total Shipments'],
    'Column2': ['EDM', 'EDM', '>>>'],
    'Column3': ['>>>', '>>>>>>>', '>>>'],
    'Column4': ['# of Shipments:', '', 'All Shipments:'],
    'Column5': [32, np.nan, 66]
}

# Create source and target DataFrames (IDENTICAL DATA)
source_df = pd.DataFrame(test_data)
target_df = pd.DataFrame(test_data.copy())

print("=" * 80)
print("VALIDATION LOGIC TEST")
print("=" * 80)
print("\nSource DataFrame:")
print(source_df)
print("\nTarget DataFrame:")
print(target_df)
print("\n" + "=" * 80)
print("Testing comparison logic...")
print("=" * 80)

# Test the comparison logic from validate_row_by_row_smart.py
column_mapping = {col: col for col in source_df.columns}
compare_cols = list(column_mapping.keys())

min_rows = min(len(source_df), len(target_df))
source_subset = source_df.head(min_rows).reset_index(drop=True)
target_subset = target_df.head(min_rows).reset_index(drop=True)

rows_with_diffs = set()
col_differences = {}

for src_col in compare_cols:
    tgt_col = column_mapping[src_col]
    src_vals = source_subset[src_col].values
    tgt_vals = target_subset[tgt_col].values

    src_is_numeric = pd.api.types.is_numeric_dtype(source_subset[src_col])
    tgt_is_numeric = pd.api.types.is_numeric_dtype(target_subset[tgt_col])

    print(f"\nColumn: {src_col}")
    print(f"  Source type: {'numeric' if src_is_numeric else 'non-numeric'}")
    print(f"  Target type: {'numeric' if tgt_is_numeric else 'non-numeric'}")

    if src_is_numeric and tgt_is_numeric:
        # Both numeric - use numeric comparison
        diff_mask = ~np.isclose(
            np.nan_to_num(src_vals, nan=0.0),
            np.nan_to_num(tgt_vals, nan=0.0),
            rtol=1e-9, atol=1e-9
        ) | (pd.isna(src_vals) != pd.isna(tgt_vals))
    else:
        # String comparison with normalization
        src_series = source_subset[src_col].fillna('').astype(str).str.strip().str.lower()
        tgt_series = target_subset[tgt_col].fillna('').astype(str).str.strip().str.lower()

        # Try numeric comparison for string columns that contain numbers
        diff_mask = np.zeros(len(src_series), dtype=bool)
        for i in range(len(src_series)):
            src_val = src_series.iloc[i]
            tgt_val = tgt_series.iloc[i]

            # Skip if both empty
            if src_val == '' and tgt_val == '':
                continue

            # Try parsing as numbers
            try:
                src_num = float(src_val) if src_val else None
                tgt_num = float(tgt_val) if tgt_val else None
                if src_num is not None and tgt_num is not None:
                    # Both are numbers - compare numerically
                    if not np.isclose(src_num, tgt_num, rtol=1e-9, atol=1e-9):
                        diff_mask[i] = True
                        print(f"  Row {i}: MISMATCH (numeric) - {src_num} != {tgt_num}")
                elif (src_num is None) != (tgt_num is None):
                    # One is number, other is not
                    diff_mask[i] = True
                    print(f"  Row {i}: MISMATCH (type) - {src_val} vs {tgt_val}")
                else:
                    # Both are not numbers - compare as strings
                    if src_val != tgt_val:
                        diff_mask[i] = True
                        print(f"  Row {i}: MISMATCH (string) - '{src_val}' != '{tgt_val}'")
            except (ValueError, TypeError):
                # Not numeric - compare as strings
                if src_val != tgt_val:
                    diff_mask[i] = True
                    print(f"  Row {i}: MISMATCH (string) - '{src_val}' != '{tgt_val}'")

    diff_indices = np.where(diff_mask)[0]
    if len(diff_indices) > 0:
        print(f"  Found {len(diff_indices)} differences at rows: {list(diff_indices)}")
        for idx in diff_indices:
            rows_with_diffs.add(idx)
            if idx not in col_differences:
                col_differences[idx] = {}
            col_differences[idx][src_col] = (
                source_subset.at[idx, src_col],
                target_subset.at[idx, tgt_col]
            )
    else:
        print(f"  [OK] All values match")

print("\n" + "=" * 80)
print("RESULTS")
print("=" * 80)
print(f"Total rows compared: {min_rows}")
print(f"Rows with differences: {len(rows_with_diffs)}")
print(f"Identical rows: {min_rows - len(rows_with_diffs)}")

if len(rows_with_diffs) > 0:
    print("\n[FAIL] VALIDATION FAILED - Found false positives!")
    print("\nDifferences detected:")
    for idx in sorted(rows_with_diffs):
        print(f"\n  Row {idx}:")
        for col, (src_val, tgt_val) in col_differences[idx].items():
            print(f"    {col}: {src_val} != {tgt_val}")
else:
    print("\n[PASS] VALIDATION PASSED - No false positives!")
    print("All identical rows correctly identified as matching.")

print("\n" + "=" * 80)
