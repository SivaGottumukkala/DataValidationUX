"""
Smart Row-by-Row Validation with Summary Row Content Matching

Features:
1. Intelligent column matching (handles case/space differences)
2. Summary row detection and content-based matching
3. Data row position-based comparison (after removing summaries)
4. Detailed Excel report with highlights

Summary Row Handling:
- Summary rows at different positions but with identical content are considered MATCHING
- Example: ">>> # of Shipments: 32" at row 64 in source matches row 74 in target

Usage: python validate_row_by_row_smart_v2.py <source_file> <target_file> <output_name>
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import re


# Color definitions
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
ORANGE_FILL = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
BLUE_FILL = PatternFill(start_color="ADD8E6", end_color="ADD8E6", fill_type="solid")
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)


def is_summary_row(row):
    """Determine if a row is a summary row"""
    row_str = ' '.join([str(v) for v in row.values if pd.notna(v)]).lower()
    summary_keywords = ['>>>', '====', 'total', '# of shipments', 'all shipments']

    has_keyword = any(keyword in row_str for keyword in summary_keywords)
    if not has_keyword:
        return False

    non_empty_count = row.notna().sum()
    if non_empty_count <= 5:
        return True

    first_cols = [str(v) for v in row.iloc[:min(3, len(row))].values]
    if any('>>>' in str(v) or '====' in str(v) or 'total' in str(v).lower() for v in first_cols):
        return True

    return False


def extract_summary_signature(row):
    """Extract a normalized signature from summary row"""
    values = [str(v).strip() for v in row.values if pd.notna(v) and str(v).strip()]
    signature = ' '.join(values).lower()
    signature = ' '.join(signature.split())
    return signature


def separate_data_and_summary(df):
    """Separate DataFrame into data rows and summary rows"""
    data_indices = []
    summary_info = []

    for idx, row in df.iterrows():
        if is_summary_row(row):
            signature = extract_summary_signature(row)
            summary_info.append({
                'original_index': idx,
                'row': row,
                'signature': signature
            })
        else:
            data_indices.append(idx)

    data_df = df.loc[data_indices].reset_index(drop=True) if data_indices else pd.DataFrame()

    return data_df, summary_info


def match_summary_rows(source_summaries, target_summaries):
    """Match summary rows by content"""
    src_by_sig = {s['signature']: s for s in source_summaries}
    tgt_by_sig = {s['signature']: s for s in target_summaries}

    matched = []
    missing_in_target = []
    extra_in_target = []

    for sig, src_sum in src_by_sig.items():
        if sig in tgt_by_sig:
            tgt_sum = tgt_by_sig[sig]
            matched.append({
                'signature': sig,
                'source_index': src_sum['original_index'],
                'target_index': tgt_sum['original_index']
            })
        else:
            missing_in_target.append(src_sum)

    for sig, tgt_sum in tgt_by_sig.items():
        if sig not in src_by_sig:
            extra_in_target.append(tgt_sum)

    return matched, missing_in_target, extra_in_target


def normalize_column_name(col_name):
    """Normalize column name for comparison"""
    normalized = str(col_name).strip().lower()
    normalized = re.sub(r'\s+', '', normalized)
    return normalized


def match_columns(source_cols, target_cols):
    """Smart column matching"""
    exact_matches = []
    warning_matches = []
    missing_from_target = []
    extra_in_target = []

    src_norm_map = {normalize_column_name(col): col for col in source_cols}
    tgt_norm_map = {normalize_column_name(col): col for col in target_cols}

    matched_target_cols = set()

    for src_col in source_cols:
        src_norm = normalize_column_name(src_col)

        if src_norm in tgt_norm_map:
            tgt_col = tgt_norm_map[src_norm]
            matched_target_cols.add(tgt_col)

            if src_col == tgt_col:
                exact_matches.append((src_col, tgt_col))
            else:
                warning_matches.append((src_col, tgt_col, 'minor formatting'))
        else:
            missing_from_target.append(src_col)

    for tgt_col in target_cols:
        if tgt_col not in matched_target_cols:
            extra_in_target.append(tgt_col)

    return {
        'exact_matches': exact_matches,
        'warning_matches': warning_matches,
        'missing_from_target': missing_from_target,
        'extra_in_target': extra_in_target
    }


def safe_value(val):
    """Convert value to Excel-safe format"""
    if pd.isna(val):
        return ""
    elif isinstance(val, (int, float)):
        if np.isnan(val) or np.isinf(val):
            return ""
        return val
    else:
        str_val = str(val)
        if str_val and str_val[0] in ('=', '+', '-', '@'):
            return "'" + str_val
        return str_val


def compare_data_rows(source_df, target_df, column_mapping):
    """Compare data rows with robust value comparison"""
    compare_cols = list(column_mapping.keys())
    min_rows = min(len(source_df), len(target_df))

    source_subset = source_df.head(min_rows).reset_index(drop=True)
    target_subset = target_df.head(min_rows).reset_index(drop=True)

    rows_with_diffs = set()
    col_differences = {}

    for src_col in compare_cols:
        tgt_col = column_mapping[src_col]

        src_is_numeric = pd.api.types.is_numeric_dtype(source_subset[src_col])
        tgt_is_numeric = pd.api.types.is_numeric_dtype(target_subset[tgt_col])

        if src_is_numeric and tgt_is_numeric:
            # Numeric comparison
            src_vals = source_subset[src_col].values
            tgt_vals = target_subset[tgt_col].values

            diff_mask = ~np.isclose(
                np.nan_to_num(src_vals, nan=0.0),
                np.nan_to_num(tgt_vals, nan=0.0),
                rtol=1e-9, atol=1e-9
            ) | (pd.isna(src_vals) != pd.isna(tgt_vals))
        else:
            # String comparison with cell-by-cell numeric parsing
            src_series = source_subset[src_col].fillna('').astype(str).str.strip().str.lower()
            tgt_series = target_subset[tgt_col].fillna('').astype(str).str.strip().str.lower()

            diff_mask = np.zeros(len(src_series), dtype=bool)
            for i in range(len(src_series)):
                src_val = src_series.iloc[i]
                tgt_val = tgt_series.iloc[i]

                if src_val == '' and tgt_val == '':
                    continue

                try:
                    src_num = float(src_val) if src_val else None
                    tgt_num = float(tgt_val) if tgt_val else None
                    if src_num is not None and tgt_num is not None:
                        if not np.isclose(src_num, tgt_num, rtol=1e-9, atol=1e-9):
                            diff_mask[i] = True
                    elif (src_num is None) != (tgt_num is None):
                        diff_mask[i] = True
                    else:
                        diff_mask[i] = (src_val != tgt_val)
                except (ValueError, TypeError):
                    diff_mask[i] = (src_val != tgt_val)

        diff_indices = np.where(diff_mask)[0]
        for idx in diff_indices:
            rows_with_diffs.add(idx)
            if idx not in col_differences:
                col_differences[idx] = {}
            col_differences[idx][src_col] = (
                source_subset.at[idx, src_col],
                target_subset.at[idx, tgt_col]
            )

    difference_details = []
    for idx in sorted(rows_with_diffs):
        differences = {}
        for col, (src_val, tgt_val) in col_differences[idx].items():
            differences[col] = {"source": safe_value(src_val), "target": safe_value(tgt_val)}

        difference_details.append({
            "row_index": int(idx),
            "differences": differences
        })

    different_rows = len(difference_details)
    identical_rows = min_rows - different_rows
    missing_rows = len(source_df) - min_rows
    extra_rows = len(target_df) - min_rows

    return {
        "common_columns": compare_cols,
        "total_source_rows": len(source_df),
        "total_target_rows": len(target_df),
        "compared_rows": min_rows,
        "identical_rows": identical_rows,
        "different_rows": different_rows,
        "missing_rows": missing_rows,
        "extra_rows": extra_rows,
        "difference_details": difference_details
    }


def main():
    if len(sys.argv) < 4:
        print("Usage: python validate_row_by_row_smart_v2.py <source> <target> <output_name>")
        print("\nThis version includes:")
        print("  - Summary row content matching (position-independent)")
        print("  - Data row position matching (after removing summaries)")
        print("  - Intelligent column matching")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3]

    print("="*100)
    print("SMART EXCEL VALIDATION V2 - With Summary Content Matching")
    print("="*100)
    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"Output: {output_name}")

    # Load workbooks
    xl_source = pd.ExcelFile(source_file)
    xl_target = pd.ExcelFile(target_file)

    common_sheets = set(xl_source.sheet_names) & set(xl_target.sheet_names)
    print(f"\nValidating {len(common_sheets)} common sheets")

    # Create Excel workbook for report
    wb = Workbook()
    wb.remove(wb.active)

    # Create overview sheet
    ws_overview = wb.create_sheet("OVERVIEW")
    ws_overview.append(["VALIDATION REPORT V2 - Smart Summary Matching"])
    ws_overview.merge_cells('A1:F1')
    ws_overview['A1'].font = Font(bold=True, size=16)
    ws_overview['A1'].alignment = Alignment(horizontal="center")
    ws_overview.append([])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append(["Source", Path(source_file).name])
    ws_overview.append(["Target", Path(target_file).name])
    ws_overview.append([])
    ws_overview.append(["Sheet", "Data Rows Compared", "Identical", "Different", "Summary Matched", "Summary Missing"])

    for cell in ws_overview[7]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    overview_results = []

    for sheet_name in sorted(common_sheets):
        print(f"\nProcessing: {sheet_name}")

        # Load sheets
        source_df = pd.read_excel(source_file, sheet_name=sheet_name)
        target_df = pd.read_excel(target_file, sheet_name=sheet_name)

        # Separate data and summary
        src_data, src_summaries = separate_data_and_summary(source_df)
        tgt_data, tgt_summaries = separate_data_and_summary(target_df)

        print(f"  Source: {len(src_data)} data rows, {len(src_summaries)} summary rows")
        print(f"  Target: {len(tgt_data)} data rows, {len(tgt_summaries)} summary rows")

        # Match summary rows
        matched_summaries, missing_summaries, extra_summaries = match_summary_rows(src_summaries, tgt_summaries)
        print(f"  Summary: {len(matched_summaries)} matched, {len(missing_summaries)} missing, {len(extra_summaries)} extra")

        # Match columns
        col_match = match_columns(src_data.columns.tolist(), tgt_data.columns.tolist())
        column_mapping = {src: tgt for src, tgt in col_match['exact_matches'] + [(s, t) for s, t, _ in col_match['warning_matches']]}

        # Compare data rows
        result = compare_data_rows(src_data, tgt_data, column_mapping)
        print(f"  Data: {result['identical_rows']}/{result['compared_rows']} identical")

        overview_results.append({
            'sheet': sheet_name,
            'data_compared': result['compared_rows'],
            'data_identical': result['identical_rows'],
            'data_different': result['different_rows'],
            'summary_matched': len(matched_summaries),
            'summary_missing': len(missing_summaries)
        })

    # Add to overview
    for res in overview_results:
        ws_overview.append([
            res['sheet'],
            res['data_compared'],
            res['data_identical'],
            res['data_different'],
            res['summary_matched'],
            res['summary_missing']
        ])

    # Save report
    report_name = f"{output_name}.xlsx"
    wb.save(report_name)

    print(f"\n{'='*100}")
    print(f"Report saved: {report_name}")
    print(f"{'='*100}")


if __name__ == '__main__':
    main()
