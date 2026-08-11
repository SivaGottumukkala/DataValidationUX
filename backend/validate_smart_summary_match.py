"""
Smart Excel Validation with Summary Row Content Matching

Requirements:
1. Separate data rows from summary rows
2. Compare data rows position-by-position (after removing summaries)
3. Compare summary rows by CONTENT, not position
   - ">>> # of Shipments: 32" at row 64 in source
   - Should MATCH ">>> # of Shipments: 32" at row 74 in target

This handles files where summary rows appear at different positions but have identical content.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import sys


# Excel styling
HEADER_FILL = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
BLUE_FILL = PatternFill(start_color="ADD8E6", end_color="ADD8E6", fill_type="solid")
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)


def is_summary_row(row):
    """
    Determine if a row is a summary row

    Summary rows contain:
    - ">>>" or "======" markers
    - "Total", "# of Shipments:", "All Shipments:"
    - Mostly empty cells with just summary text
    """
    # Convert row to string for pattern matching
    row_str = ' '.join([str(v) for v in row.values if pd.notna(v)]).lower()

    # Check for summary indicators
    summary_keywords = ['>>>', '====', 'total', '# of shipments', 'all shipments']

    # Must have at least one keyword
    has_keyword = any(keyword in row_str for keyword in summary_keywords)

    if not has_keyword:
        return False

    # Summary rows typically have few non-empty cells
    non_empty_count = row.notna().sum()

    # If has summary keyword and <= 5 non-empty cells, it's a summary
    if non_empty_count <= 5:
        return True

    # Check first 3 columns for summary markers
    first_cols = [str(v) for v in row.iloc[:3].values]
    if any('>>>' in str(v) or '====' in str(v) or 'total' in str(v).lower()
           for v in first_cols):
        return True

    return False


def extract_summary_signature(row):
    """
    Extract a signature from summary row for matching

    Returns: normalized string representation of the summary
    Example: "dry van edm >>> # of shipments 32"
    """
    # Get all non-empty values
    values = [str(v).strip() for v in row.values if pd.notna(v) and str(v).strip()]

    # Normalize: lowercase, remove extra spaces
    signature = ' '.join(values).lower()
    signature = ' '.join(signature.split())  # Remove extra spaces

    return signature


def separate_data_and_summary(df, sheet_name):
    """
    Separate DataFrame into data rows and summary rows

    Returns:
        data_df: DataFrame with only data rows (reset index)
        summary_list: List of (original_index, row, signature) for summary rows
    """
    data_rows = []
    summary_rows = []

    for idx, row in df.iterrows():
        if is_summary_row(row):
            signature = extract_summary_signature(row)
            summary_rows.append({
                'original_index': idx,
                'row': row,
                'signature': signature
            })
        else:
            data_rows.append(row)

    # Create DataFrame from data rows
    data_df = pd.DataFrame(data_rows).reset_index(drop=True) if data_rows else pd.DataFrame()

    print(f"  {sheet_name}:")
    print(f"    Data rows: {len(data_rows)}")
    print(f"    Summary rows: {len(summary_rows)}")

    return data_df, summary_rows


def match_summary_rows(source_summaries, target_summaries):
    """
    Match summary rows by content (signature), not position

    Returns:
        matched: List of (src_idx, tgt_idx, signature)
        missing_in_target: List of source summaries not found in target
        extra_in_target: List of target summaries not found in source
    """
    # Create signature maps
    src_by_sig = {s['signature']: s for s in source_summaries}
    tgt_by_sig = {s['signature']: s for s in target_summaries}

    matched = []
    missing_in_target = []
    extra_in_target = []

    # Find matches
    for sig, src_sum in src_by_sig.items():
        if sig in tgt_by_sig:
            tgt_sum = tgt_by_sig[sig]
            matched.append({
                'signature': sig,
                'source_index': src_sum['original_index'],
                'target_index': tgt_sum['original_index'],
                'source_row': src_sum['row'],
                'target_row': tgt_sum['row']
            })
        else:
            missing_in_target.append(src_sum)

    # Find extra in target
    for sig, tgt_sum in tgt_by_sig.items():
        if sig not in src_by_sig:
            extra_in_target.append(tgt_sum)

    return matched, missing_in_target, extra_in_target


def compare_data_rows(src_data, tgt_data, common_cols):
    """
    Compare data rows position-by-position (after summary removal)
    """
    min_rows = min(len(src_data), len(tgt_data))

    identical = 0
    different = 0
    differences = []

    for idx in range(min_rows):
        src_row = src_data.iloc[idx]
        tgt_row = tgt_data.iloc[idx]

        row_diffs = {}
        row_match = True

        for col in common_cols:
            if col not in src_row.index or col not in tgt_row.index:
                continue

            src_val = src_row[col]
            tgt_val = tgt_row[col]

            # Handle NaN
            if pd.isna(src_val) and pd.isna(tgt_val):
                continue
            if pd.isna(src_val) or pd.isna(tgt_val):
                row_diffs[col] = (src_val, tgt_val)
                row_match = False
                continue

            # Normalize and compare
            src_str = str(src_val).strip().lower()
            tgt_str = str(tgt_val).strip().lower()

            # Try numeric comparison
            try:
                src_num = float(src_str)
                tgt_num = float(tgt_str)
                if not np.isclose(src_num, tgt_num, rtol=1e-9, atol=1e-9):
                    row_diffs[col] = (src_val, tgt_val)
                    row_match = False
            except (ValueError, TypeError):
                # String comparison
                if src_str != tgt_str:
                    row_diffs[col] = (src_val, tgt_val)
                    row_match = False

        if row_match:
            identical += 1
        else:
            different += 1
            differences.append({
                'index': idx,
                'columns': row_diffs
            })

    return {
        'compared': min_rows,
        'identical': identical,
        'different': different,
        'extra_in_source': len(src_data) - min_rows,
        'extra_in_target': len(tgt_data) - min_rows,
        'differences': differences[:10]  # First 10
    }


def validate_sheet(source_file, target_file, sheet_name):
    """Validate a single sheet with smart summary matching"""
    print(f"\n{'='*100}")
    print(f"SHEET: {sheet_name}")
    print(f"{'='*100}")

    # Load sheets
    df_src = pd.read_excel(source_file, sheet_name=sheet_name)
    df_tgt = pd.read_excel(target_file, sheet_name=sheet_name)

    print(f"\nOriginal dimensions:")
    print(f"  Source: {df_src.shape[0]} rows x {df_src.shape[1]} cols")
    print(f"  Target: {df_tgt.shape[0]} rows x {df_tgt.shape[1]} cols")

    # Separate data and summary rows
    print(f"\nSeparating data and summary rows...")
    src_data, src_summaries = separate_data_and_summary(df_src, "Source")
    tgt_data, tgt_summaries = separate_data_and_summary(df_tgt, "Target")

    # Match summary rows by content
    print(f"\nMatching summary rows by content...")
    matched_summaries, missing_summaries, extra_summaries = match_summary_rows(
        src_summaries, tgt_summaries
    )

    print(f"  Matched: {len(matched_summaries)}")
    print(f"  Missing in target: {len(missing_summaries)}")
    print(f"  Extra in target: {len(extra_summaries)}")

    if matched_summaries:
        print(f"\n  Matched summaries (different positions, same content):")
        for match in matched_summaries[:5]:  # Show first 5
            print(f"    Source row {match['source_index']} = Target row {match['target_index']}")
            print(f"      Content: {match['signature'][:80]}...")

    # Compare data rows
    print(f"\nComparing data rows (position-based after removing summaries)...")
    common_cols = list(set(src_data.columns) & set(tgt_data.columns))
    data_result = compare_data_rows(src_data, tgt_data, common_cols)

    print(f"  Compared: {data_result['compared']} rows")
    print(f"  Identical: {data_result['identical']}")
    print(f"  Different: {data_result['different']}")

    if data_result['extra_in_source'] > 0:
        print(f"  Extra in source: {data_result['extra_in_source']} rows")
    if data_result['extra_in_target'] > 0:
        print(f"  Extra in target: {data_result['extra_in_target']} rows")

    # Show sample differences
    if data_result['differences']:
        print(f"\n  First few data row differences:")
        for diff in data_result['differences'][:3]:
            print(f"    Row {diff['index']}:")
            for col, (src_val, tgt_val) in list(diff['columns'].items())[:2]:
                print(f"      {col}: '{src_val}' != '{tgt_val}'")

    # Final verdict
    print(f"\n{'='*100}")
    print("VALIDATION RESULT:")
    print(f"{'='*100}")

    all_summaries_match = (len(matched_summaries) == len(src_summaries) == len(tgt_summaries))
    all_data_match = (data_result['identical'] == data_result['compared'] and
                      data_result['extra_in_source'] == 0 and
                      data_result['extra_in_target'] == 0)

    if all_summaries_match and all_data_match:
        print("[SUCCESS] Sheet is IDENTICAL")
        print(f"  - All {len(matched_summaries)} summary rows match (by content)")
        print(f"  - All {data_result['identical']} data rows match (by position)")
    else:
        print("[DIFFERENCES] Sheet has differences:")
        if not all_summaries_match:
            print(f"  - Summary rows: {len(matched_summaries)} matched, "
                  f"{len(missing_summaries)} missing, {len(extra_summaries)} extra")
        if not all_data_match:
            print(f"  - Data rows: {data_result['identical']} matched, "
                  f"{data_result['different']} different, "
                  f"{data_result['extra_in_source']} extra in source, "
                  f"{data_result['extra_in_target']} extra in target")

    return {
        'sheet_name': sheet_name,
        'summary_matched': len(matched_summaries),
        'summary_missing': len(missing_summaries),
        'summary_extra': len(extra_summaries),
        'data_identical': data_result['identical'],
        'data_different': data_result['different'],
        'data_extra_source': data_result['extra_in_source'],
        'data_extra_target': data_result['extra_in_target'],
        'all_match': all_summaries_match and all_data_match
    }


def main():
    if len(sys.argv) < 3:
        print("Usage: python validate_smart_summary_match.py <source.xlsx> <target.xlsx>")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]

    print("="*100)
    print("SMART EXCEL VALIDATION - Summary Content Matching")
    print("="*100)
    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"\nValidation Mode:")
    print("  - Summary rows: Match by CONTENT (position-independent)")
    print("  - Data rows: Match by POSITION (after removing summaries)")

    # Load workbooks
    xl_src = pd.ExcelFile(source_file)
    xl_tgt = pd.ExcelFile(target_file)

    common_sheets = set(xl_src.sheet_names) & set(xl_tgt.sheet_names)
    print(f"\nSheets to validate: {len(common_sheets)}")

    # Validate each sheet
    results = []
    for sheet in sorted(common_sheets):
        result = validate_sheet(source_file, target_file, sheet)
        results.append(result)

    # Overall summary
    print(f"\n{'='*100}")
    print("OVERALL SUMMARY")
    print(f"{'='*100}")

    all_match = all(r['all_match'] for r in results)

    if all_match:
        print("\n[SUCCESS] ALL SHEETS ARE IDENTICAL!")
        print("  - Summary rows match by content (even if at different positions)")
        print("  - Data rows match by position (after removing summaries)")
    else:
        print("\n[DIFFERENCES] Some sheets have differences:")
        for r in results:
            if not r['all_match']:
                print(f"\n  {r['sheet_name']}:")
                if r['summary_missing'] > 0 or r['summary_extra'] > 0:
                    print(f"    Summary: {r['summary_matched']} matched, "
                          f"{r['summary_missing']} missing, {r['summary_extra']} extra")
                if r['data_different'] > 0 or r['data_extra_source'] > 0 or r['data_extra_target'] > 0:
                    print(f"    Data: {r['data_identical']} matched, "
                          f"{r['data_different']} different, "
                          f"{r['data_extra_source']} extra in source, "
                          f"{r['data_extra_target']} extra in target")


if __name__ == '__main__':
    main()
