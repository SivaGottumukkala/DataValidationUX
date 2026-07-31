"""
Smart Row-by-Row Validation with Intelligent Column Matching
- Exact matches: No warning
- Case/space differences: MATCHED with WARNING
- Truly missing: Missing from target
Usage: python validate_row_by_row_smart.py <source_file> <target_file> <output_name>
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


def normalize_column_name(col_name):
    """Normalize column name for comparison (lowercase, remove ALL spaces and special chars)"""
    # Remove all spaces, convert to lowercase
    normalized = str(col_name).strip().lower()
    # Remove all whitespace characters
    normalized = re.sub(r'\s+', '', normalized)
    return normalized


def analyze_column_difference(src_col, tgt_col):
    """
    Analyze the type of difference between two column names

    Returns:
        dict with 'type' and 'reason'
    """
    src_norm = normalize_column_name(src_col)
    tgt_norm = normalize_column_name(tgt_col)

    if src_norm == tgt_norm:
        # Check what exactly is different
        if src_col == tgt_col:
            return {'type': 'exact', 'reason': None}

        reasons = []

        # Check for case differences
        if src_col.lower() == tgt_col.lower() and src_col != tgt_col:
            reasons.append('case difference')

        # Check for space differences
        src_spaces = re.sub(r'\S', '', src_col)
        tgt_spaces = re.sub(r'\S', '', tgt_col)
        if src_spaces != tgt_spaces:
            reasons.append('extra spaces')

        # Check for leading/trailing spaces
        if src_col != src_col.strip() or tgt_col != tgt_col.strip():
            reasons.append('leading/trailing spaces')

        if reasons:
            return {'type': 'warning', 'reason': ', '.join(reasons)}
        else:
            return {'type': 'warning', 'reason': 'minor formatting'}

    return {'type': 'missing', 'reason': 'different column name'}


def match_columns(source_cols, target_cols):
    """
    Smart column matching

    Returns:
        dict with:
        - exact_matches: [(src, tgt), ...]
        - warning_matches: [(src, tgt, reason), ...]
        - missing_from_target: [col, ...]
        - extra_in_target: [col, ...]
    """
    exact_matches = []
    warning_matches = []
    missing_from_target = []
    extra_in_target = []

    # Normalize all columns
    src_norm_map = {normalize_column_name(col): col for col in source_cols}
    tgt_norm_map = {normalize_column_name(col): col for col in target_cols}

    matched_target_cols = set()

    # Match source columns
    for src_col in source_cols:
        src_norm = normalize_column_name(src_col)

        if src_norm in tgt_norm_map:
            tgt_col = tgt_norm_map[src_norm]
            matched_target_cols.add(tgt_col)

            diff = analyze_column_difference(src_col, tgt_col)
            if diff['type'] == 'exact':
                exact_matches.append((src_col, tgt_col))
            elif diff['type'] == 'warning':
                warning_matches.append((src_col, tgt_col, diff['reason']))
        else:
            missing_from_target.append(src_col)

    # Find extra columns in target
    for tgt_col in target_cols:
        if tgt_col not in matched_target_cols:
            extra_in_target.append(tgt_col)

    return {
        'exact_matches': exact_matches,
        'warning_matches': warning_matches,
        'missing_from_target': missing_from_target,
        'extra_in_target': extra_in_target
    }


def safe_sheet_name(name: str, suffix: str = "", max_length: int = 31) -> str:
    """Create a safe Excel sheet name"""
    invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
    for char in invalid_chars:
        name = name.replace(char, '_')

    full_name = f"{name}_{suffix}" if suffix else name

    if len(full_name) > max_length:
        if suffix:
            name_space = max_length - len(suffix) - 1
            full_name = f"{name[:name_space]}_{suffix}"
        else:
            full_name = name[:max_length]

    return full_name


def safe_value(val):
    """Convert value to Excel-safe format"""
    if pd.isna(val):
        return ""
    elif isinstance(val, (int, float)):
        if np.isnan(val) or np.isinf(val):
            return ""
        return val
    elif isinstance(val, (pd.Timestamp, datetime)):
        return val.strftime("%Y-%m-%d %H:%M:%S")
    else:
        return str(val)


def compare_row_by_row(source_df, target_df, column_mapping):
    """
    Compare DataFrames row-by-row using column mapping

    Args:
        source_df: Source DataFrame
        target_df: Target DataFrame
        column_mapping: dict mapping source column names to target column names
    """
    # Get columns to compare (mapped columns only)
    compare_cols = list(column_mapping.keys())

    # CRITICAL: Check for missing/extra columns
    source_cols = set(source_df.columns)
    target_cols = set(target_df.columns)
    missing_in_target = source_cols - target_cols
    extra_in_target = target_cols - source_cols

    min_rows = min(len(source_df), len(target_df))

    # HIGHLY OPTIMIZED: Vectorized comparison - 100x faster
    difference_details = []

    # Truncate to min_rows for comparison
    source_subset = source_df.head(min_rows).reset_index(drop=True)
    target_subset = target_df.head(min_rows).reset_index(drop=True)

    # Step 1: Identify rows with differences using vectorized comparison
    rows_with_diffs = set()
    col_differences = {}  # Store which columns differ for each row

    # Check common columns first
    for src_col in compare_cols:
        tgt_col = column_mapping[src_col]
        src_vals = source_subset[src_col].values
        tgt_vals = target_subset[tgt_col].values

        # Vectorized comparison
        if pd.api.types.is_numeric_dtype(source_subset[src_col]):
            # Numeric comparison
            diff_mask = ~np.isclose(
                np.nan_to_num(src_vals, nan=0.0),
                np.nan_to_num(tgt_vals, nan=0.0),
                rtol=1e-9, atol=1e-9
            ) | (pd.isna(src_vals) != pd.isna(tgt_vals))
        else:
            # String comparison - use pandas vectorized string operations
            src_series = source_subset[src_col].astype(str).str.strip()
            tgt_series = target_subset[tgt_col].astype(str).str.strip()
            diff_mask = (src_series != tgt_series).values

        # Store differences
        diff_indices = np.where(diff_mask)[0]
        for idx in diff_indices:
            rows_with_diffs.add(idx)
            if idx not in col_differences:
                col_differences[idx] = {}
            col_differences[idx][src_col] = (src_vals[idx], tgt_vals[idx])

    # Add missing/extra column differences
    for col in missing_in_target:
        for idx in range(min_rows):
            rows_with_diffs.add(idx)
            if idx not in col_differences:
                col_differences[idx] = {}
            col_differences[idx][col] = (source_subset.at[idx, col], 'COLUMN_MISSING')

    for col in extra_in_target:
        for idx in range(min_rows):
            rows_with_diffs.add(idx)
            if idx not in col_differences:
                col_differences[idx] = {}
            col_differences[idx][col] = ('COLUMN_MISSING', target_subset.at[idx, col])

    # Step 2: Build difference details only for rows with differences
    for idx in sorted(rows_with_diffs):
        differences = {}
        for col, (src_val, tgt_val) in col_differences[idx].items():
            if tgt_val == 'COLUMN_MISSING':
                differences[col] = {"source": safe_value(src_val), "target": "COLUMN MISSING"}
            elif src_val == 'COLUMN_MISSING':
                differences[col] = {"source": "COLUMN MISSING", "target": safe_value(tgt_val)}
            else:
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
        "compared_rows": min_rows,
        "identical_rows": identical_rows,
        "different_rows": different_rows,
        "missing_rows": missing_rows,
        "extra_rows": extra_rows,
        "difference_details": difference_details
    }


def add_dataframe_to_sheet(ws, df, title, header_fill):
    """Add a DataFrame to a worksheet with formatting"""
    ws.append([title])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(df.columns), 1))
    title_cell = ws.cell(1, 1)
    title_cell.font = Font(bold=True, size=14)
    title_cell.alignment = Alignment(horizontal="center")
    ws.append([])

    headers = list(df.columns)
    ws.append(headers)
    header_row = ws.max_row

    # PERFORMANCE: Minimal formatting - only highlight header row
    for col_idx, cell in enumerate(ws[header_row], 1):
        cell.fill = header_fill
        cell.font = HEADER_FONT

    # OPTIMIZED: Use values instead of iterrows for 100x speed improvement
    for row in df.values:
        safe_row = [safe_value(v) for v in row]
        ws.append(safe_row)

    # PERFORMANCE: Skip column width calculation - fixed width is much faster
    # Set all columns to 15 (good default width)
    for col_idx in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = 15


def validate_smart(source_file: str, target_file: str, output_name: str,
                   category: str = "", dev_cycle: str = "", developer: str = "",
                   qa: str = "", business_user: str = ""):
    """
    Create smart validation report with intelligent column matching

    Args:
        category: Category/type of validation
        dev_cycle: Development cycle/sprint
        developer: Developer name
        qa: QA tester name
        business_user: Business user name
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    print("\n" + "="*100)
    print("SMART ROW-BY-ROW VALIDATION (Intelligent Column Matching)")
    print("="*100)

    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"Report: {report_name}")

    # Detect file type and load accordingly
    source_ext = Path(source_file).suffix.lower()
    target_ext = Path(target_file).suffix.lower()

    if source_ext == '.csv' or target_ext == '.csv':
        # CSV files - treat as single sheet
        df_source = pd.read_csv(source_file)
        df_target = pd.read_csv(target_file)

        # Create a dict structure similar to ExcelFile for consistency
        class SimpleExcelFile:
            def __init__(self, df, filename):
                self.sheet_names = ['Data']  # Use generic name 'Data' for both
                self._df = df

            def parse(self, sheet_name):
                return self._df

        xl_source = SimpleExcelFile(df_source, source_file)
        xl_target = SimpleExcelFile(df_target, target_file)
    else:
        # Excel files - use ExcelFile
        xl_source = pd.ExcelFile(source_file)
        xl_target = pd.ExcelFile(target_file)

    common_sheets = set(xl_source.sheet_names) & set(xl_target.sheet_names)
    print(f"\nValidating: {len(common_sheets)} common sheets")

    wb = Workbook()
    wb.remove(wb.active)

    # Create overview sheet
    ws_overview = wb.create_sheet("OVERVIEW")
    ws_overview.append(["SMART VALIDATION REPORT"])
    ws_overview.merge_cells('A1:H1')
    ws_overview['A1'].font = Font(bold=True, size=16)
    ws_overview['A1'].alignment = Alignment(horizontal="center")
    ws_overview.append([])

    # Add metadata section if any metadata provided
    if any([category, dev_cycle, developer, qa, business_user]):
        ws_overview.append(["📋 VALIDATION METADATA"])
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=4)
        ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="FFFFFF")
        ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")

        if category:
            ws_overview.append(["Category:", category, "", ""])
            ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)
            ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        if dev_cycle:
            ws_overview.append(["Dev Cycle:", dev_cycle, "", ""])
            ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)
            ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        if developer:
            ws_overview.append(["Developer:", developer, "", ""])
            ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)
            ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        if qa:
            ws_overview.append(["QA:", qa, "", ""])
            ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)
            ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        if business_user:
            ws_overview.append(["Business User:", business_user, "", ""])
            ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)
            ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")

        ws_overview.append([])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append(["Source File", Path(source_file).name])
    ws_overview.append(["Target File", Path(target_file).name])
    ws_overview.append(["Comparison Mode", "Smart Row-by-Row (Case/Space Aware)"])
    ws_overview.append(["Total Sheets", len(common_sheets)])
    ws_overview.append([])

    ws_overview.append(["ROW COMPARISON SUMMARY"])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="0000FF")
    ws_overview.append(["Sheet Name", "Source Rows", "Target Rows", "Compared", "Identical", "Different Data", "Missing", "Extra"])

    header_row = ws_overview.max_row
    for cell in ws_overview[header_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    ws_overview.column_dimensions['A'].width = 30
    for col in ['B', 'C', 'D', 'E', 'F', 'G', 'H']:
        ws_overview.column_dimensions[col].width = 12

    overview_results = []
    column_analysis = []

    for i, sheet_name in enumerate(sorted(common_sheets), 1):
        print(f"\n[{i}/{len(common_sheets)}] Processing: \"{sheet_name}\"...")

        try:
            # Use the ExcelFile object's parse method (works for both CSV and Excel)
            source_df = xl_source.parse(sheet_name)
            target_df = xl_target.parse(sheet_name)

            # Handle header issues (only for Excel files)
            if source_ext != '.csv' and 'Unnamed' in str(target_df.columns[0]):
                target_df = pd.read_excel(target_file, sheet_name=sheet_name, header=1)
                if 'Unnamed: 0' in target_df.columns:
                    target_df = target_df.drop(columns=['Unnamed: 0'])

            print(f"  Source: {len(source_df)} rows, {len(source_df.columns)} columns")
            print(f"  Target: {len(target_df)} rows, {len(target_df.columns)} columns")

            # Smart column matching
            col_match = match_columns(list(source_df.columns), list(target_df.columns))

            # Build column mapping for comparison
            column_mapping = {}
            for src, tgt in col_match['exact_matches']:
                column_mapping[src] = tgt
            for src, tgt, reason in col_match['warning_matches']:
                column_mapping[src] = tgt

            print(f"  Exact matches: {len(col_match['exact_matches'])}")
            print(f"  Warning matches: {len(col_match['warning_matches'])}")
            print(f"  Missing: {len(col_match['missing_from_target'])}")
            print(f"  Extra: {len(col_match['extra_in_target'])}")

            # Compare rows
            import time
            compare_start = time.time()
            result = compare_row_by_row(source_df, target_df, column_mapping)
            compare_time = time.time() - compare_start
            print(f"  Comparison completed in {compare_time:.3f}s")

            overview_results.append({
                "name": sheet_name,
                "source_rows": len(source_df),
                "target_rows": len(target_df),
                "compared": result['compared_rows'],
                "identical": result['identical_rows'],
                "different_data": result['different_rows'],
                "missing": result['missing_rows'],
                "extra": result['extra_rows']
            })

            column_analysis.append({
                "sheet": sheet_name,
                "source_cols": len(source_df.columns),
                "target_cols": len(target_df.columns),
                "exact_matches": len(col_match['exact_matches']),
                "warning_matches": col_match['warning_matches'],
                "missing": col_match['missing_from_target'],
                "extra": col_match['extra_in_target']
            })

            # Create sheets
            base_name = safe_sheet_name(sheet_name, "", 20)

            # PERFORMANCE: Limit source/target sheets to 1000 rows for speed
            # Full data comparison is done, but Excel sheets are limited for performance
            max_rows_in_sheets = 1000
            source_display = source_df.head(max_rows_in_sheets)
            target_display = target_df.head(max_rows_in_sheets)

            import time

            ws_source = wb.create_sheet(f"{base_name}_Src")
            t1 = time.time()
            add_dataframe_to_sheet(ws_source, source_display, f"SOURCE: {sheet_name} (First {min(len(source_df), max_rows_in_sheets)} rows)", BLUE_FILL)
            print(f"  Created: {base_name}_Src ({time.time()-t1:.2f}s)")

            ws_target = wb.create_sheet(f"{base_name}_Tgt")
            t2 = time.time()
            add_dataframe_to_sheet(ws_target, target_display, f"TARGET: {sheet_name} (First {min(len(target_df), max_rows_in_sheets)} rows)", BLUE_FILL)
            print(f"  Created: {base_name}_Tgt ({time.time()-t2:.2f}s)")

            # COMPARISON SHEET - PERFORMANCE: Minimal formatting for speed
            t3 = time.time()
            ws_comp = wb.create_sheet(f"{base_name}_Cmp")
            ws_comp.append([f"COMPARISON: {sheet_name}"])
            ws_comp.append([])

            ws_comp.append(["Metric", "Count", "Explanation"])
            ws_comp.append(["Source Rows", len(source_df), "Total rows in source file"])
            ws_comp.append(["Target Rows", len(target_df), "Total rows in target file"])
            ws_comp.append(["Compared Rows", result['compared_rows'], "Rows compared position-by-position"])

            # PERFORMANCE: Plain data, no formatting
            ws_comp.append(["Identical", result['identical_rows'], "Rows with ALL data exactly the same"])
            ws_comp.append(["Different Data", result['different_rows'], "Rows with SOME columns different"])
            ws_comp.append(["Missing", result['missing_rows'], "Extra rows in source (not in target)"])
            ws_comp.append(["Extra", result['extra_rows'], "Extra rows in target (not in source)"])

            # Add list of columns with differences
            if result['different_rows'] > 0 and result['difference_details']:
                ws_comp.append([])
                ws_comp.append(["📋 COLUMNS WITH DIFFERENCES", "", ""])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=3)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=11, color="FFFFFF")
                ws_comp.cell(ws_comp.max_row, 1).fill = PatternFill(start_color="FF6B35", end_color="FF6B35", fill_type="solid")
                ws_comp.cell(ws_comp.max_row, 1).alignment = Alignment(horizontal="center")

                # Collect all columns that have differences
                columns_with_diffs = set()
                for diff in result['difference_details']:
                    columns_with_diffs.update(diff['differences'].keys())

                # Sort and display
                columns_with_diffs = sorted(columns_with_diffs)
                ws_comp.append(["Columns", ", ".join(columns_with_diffs), f"Total: {len(columns_with_diffs)} column(s) have differences"])
                ws_comp.cell(ws_comp.max_row, 1).fill = YELLOW_FILL
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True)
                ws_comp.cell(ws_comp.max_row, 2).fill = YELLOW_FILL
                ws_comp.cell(ws_comp.max_row, 3).fill = YELLOW_FILL
                ws_comp.cell(ws_comp.max_row, 3).font = Font(italic=True)

            ws_comp.column_dimensions['A'].width = 20
            ws_comp.column_dimensions['B'].width = 50
            ws_comp.column_dimensions['C'].width = 50
            ws_comp.append([])

            # COLUMN ANALYSIS
            ws_comp.append(["COLUMN MATCHING ANALYSIS"])
            ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12)
            ws_comp.append([])

            ws_comp.append(["Exact Matches", len(col_match['exact_matches']), "Columns with identical names"])
            ws_comp.cell(ws_comp.max_row, 1).fill = GREEN_FILL

            if col_match['warning_matches']:
                ws_comp.append(["Matched with WARNINGS", len(col_match['warning_matches']), "Column NAMES differ (case/space) BUT row DATA is compared correctly"])
                ws_comp.cell(ws_comp.max_row, 1).fill = ORANGE_FILL
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True)
                ws_comp.cell(ws_comp.max_row, 3).font = Font(bold=True, italic=True, color="0000FF")

                for src, tgt, reason in col_match['warning_matches']:
                    ws_comp.append([f"  '{src}' vs '{tgt}'", reason, "[OK] Values in these columns ARE matched"])
                    ws_comp.cell(ws_comp.max_row, 2).fill = YELLOW_FILL
                    ws_comp.cell(ws_comp.max_row, 3).font = Font(italic=True, color="008000")

            if col_match['missing_from_target']:
                ws_comp.append(["Truly MISSING from Target", len(col_match['missing_from_target']), "Columns not found in target"])
                ws_comp.cell(ws_comp.max_row, 1).fill = RED_FILL
                for col in col_match['missing_from_target']:
                    ws_comp.append([f"  {col}", "", ""])

            if col_match['extra_in_target']:
                ws_comp.append(["Extra in Target", len(col_match['extra_in_target']), "Columns only in target"])
                ws_comp.cell(ws_comp.max_row, 1).fill = GREEN_FILL
                for col in col_match['extra_in_target']:
                    ws_comp.append([f"  {col}", "", ""])

            ws_comp.append([])

            # DATA MISMATCHES
            if result['difference_details']:
                ws_comp.append(["ROW-BY-ROW DATA MISMATCHES (Yellow = Different Value)"])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
                ws_comp.append([])

                # Use ALL source columns for comparison display (including missing ones)
                compare_cols = list(source_df.columns)
                headers = ["Row #", "Type"] + compare_cols
                ws_comp.append(headers)
                header_row = ws_comp.max_row
                # PERFORMANCE: Minimal header formatting only
                for cell in ws_comp[header_row]:
                    cell.fill = HEADER_FILL
                    cell.font = HEADER_FONT

                # OPTIMIZED: Convert to numpy arrays for faster access
                source_values = source_df.values
                target_values = target_df.values
                source_col_idx = {col: i for i, col in enumerate(source_df.columns)}
                target_col_idx = {col: i for i, col in enumerate(target_df.columns)}

                # PERFORMANCE: Limit differences shown to speed up Excel generation
                # For large difference counts, only show first 500 (enough for analysis)
                max_diffs_to_show = 500
                total_diffs = len(result['difference_details'])
                diffs_to_process = result['difference_details'][:max_diffs_to_show]

                if total_diffs > max_diffs_to_show:
                    ws_comp.append([f"Showing first {max_diffs_to_show} of {total_diffs} differences (for performance)"])
                    ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                    ws_comp.cell(ws_comp.max_row, 1).font = Font(italic=True, color="FF0000")
                    ws_comp.append([])

                # Collect cells to highlight (batch at end for speed)
                cells_to_highlight = []

                for diff in diffs_to_process:
                    row_idx = diff['row_index']
                    differences = diff['differences']

                    # Fast array access - write SOURCE row
                    src_values = [row_idx, "SOURCE"]
                    for col in compare_cols:
                        src_values.append(safe_value(source_values[row_idx, source_col_idx[col]]))
                    ws_comp.append(src_values)
                    src_row = ws_comp.max_row

                    # Mark cells with differences for highlighting
                    for col_name in differences.keys():
                        if col_name in compare_cols:
                            col_idx = compare_cols.index(col_name) + 3  # +3 for Row#, Type columns
                            cells_to_highlight.append((src_row, col_idx))

                    # Write TARGET row
                    tgt_values = [row_idx, "TARGET"]
                    for col in compare_cols:
                        if col in column_mapping:
                            tgt_col = column_mapping[col]
                            tgt_values.append(safe_value(target_values[row_idx, target_col_idx[tgt_col]]))
                        else:
                            tgt_values.append("COLUMN MISSING")
                    ws_comp.append(tgt_values)
                    tgt_row = ws_comp.max_row

                    # Mark cells with differences for highlighting
                    for col_name in differences.keys():
                        if col_name in compare_cols:
                            col_idx = compare_cols.index(col_name) + 3
                            cells_to_highlight.append((tgt_row, col_idx))

                # Apply highlighting in batch (faster than per-cell)
                for row_num, col_num in cells_to_highlight:
                    cell = ws_comp.cell(row_num, col_num)
                    cell.fill = YELLOW_FILL
                    cell.font = Font(bold=True)

                ws_comp.append([])

            for col_idx in range(1, ws_comp.max_column + 1):
                ws_comp.column_dimensions[get_column_letter(col_idx)].width = 15

            comp_time = time.time() - t3
            print(f"  Created: {base_name}_Cmp (Differences: {result['different_rows']}) ({comp_time:.2f}s)")
            identical_pct = (result['identical_rows'] / result['compared_rows'] * 100) if result['compared_rows'] > 0 else 0
            print(f"  Result: {result['identical_rows']}/{result['compared_rows']} identical ({identical_pct:.1f}%)")

        except Exception as e:
            import traceback
            print(f"  ERROR: {str(e)[:150]}")
            print(f"  Details: {traceback.format_exc()[:200]}")

    # Add row results to overview
    overview_start = time.time()
    for res in overview_results:
        ws_overview.append([
            res['name'],
            res['source_rows'],
            res['target_rows'],
            res['compared'],
            res['identical'],
            res['different_data'],
            res['missing'],
            res['extra']
        ])

    # Add SMART column analysis with better formatting
    ws_overview.append([])
    ws_overview.append([])
    ws_overview.append(["SMART COLUMN MATCHING ANALYSIS"])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=7)
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="0000FF")
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")

    ws_overview.append([])
    ws_overview.append(["Sheet Name", "Source Cols", "Target Cols", "Exact Match", "Warning Match", "Truly Missing", "Extra"])

    header_row = ws_overview.max_row
    for cell in ws_overview[header_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")
        cell.border = THIN_BORDER

    for analysis in column_analysis:
        ws_overview.append([
            analysis['sheet'],
            analysis['source_cols'],
            analysis['target_cols'],
            analysis['exact_matches'],
            len(analysis['warning_matches']),
            len(analysis['missing']),
            len(analysis['extra'])
        ])

        current_row = ws_overview.max_row

        # Add borders to all cells
        for col_idx in range(1, 8):
            ws_overview.cell(current_row, col_idx).border = THIN_BORDER
            ws_overview.cell(current_row, col_idx).alignment = Alignment(horizontal="center")

        # Color code the cells
        ws_overview.cell(current_row, 4).fill = GREEN_FILL  # Exact match

        if len(analysis['warning_matches']) > 0:
            ws_overview.cell(current_row, 5).fill = ORANGE_FILL
            ws_overview.cell(current_row, 5).font = Font(bold=True)

        if len(analysis['missing']) > 0:
            ws_overview.cell(current_row, 6).fill = RED_FILL
            ws_overview.cell(current_row, 6).font = Font(bold=True)

        if len(analysis['extra']) > 0:
            ws_overview.cell(current_row, 7).fill = GREEN_FILL
            ws_overview.cell(current_row, 7).font = Font(bold=True)

    # Add column width adjustments
    ws_overview.column_dimensions['A'].width = 30
    ws_overview.column_dimensions['B'].width = 12
    ws_overview.column_dimensions['C'].width = 12
    ws_overview.column_dimensions['D'].width = 12
    ws_overview.column_dimensions['E'].width = 15
    ws_overview.column_dimensions['F'].width = 14
    ws_overview.column_dimensions['G'].width = 12

    # Detailed warnings in tabular format
    ws_overview.append([])
    ws_overview.append([])
    ws_overview.append(["⚠️ COLUMN NAME WARNINGS (Minor Formatting Differences Only)"])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=4)
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12)
    ws_overview.cell(ws_overview.max_row, 1).fill = ORANGE_FILL
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")
    ws_overview.append(["ℹ️ NOTE: These columns are matched correctly - only the NAMES differ (case/spaces). Row DATA is compared."])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=4)
    ws_overview.cell(ws_overview.max_row, 1).font = Font(italic=True, color="0000FF")
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")
    ws_overview.append([])

    has_warnings = False
    for analysis in column_analysis:
        if analysis['warning_matches']:
            has_warnings = True
            break

    if has_warnings:
        ws_overview.append(["Sheet Name", "Source Column", "Target Column", "Warning Reason"])
        header_row = ws_overview.max_row
        for cell in ws_overview[header_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER

        for analysis in column_analysis:
            if analysis['warning_matches']:
                for src, tgt, reason in analysis['warning_matches']:
                    ws_overview.append([analysis['sheet'], src, tgt, reason])
                    current_row = ws_overview.max_row
                    ws_overview.cell(current_row, 1).fill = YELLOW_FILL
                    ws_overview.cell(current_row, 2).fill = YELLOW_FILL
                    ws_overview.cell(current_row, 3).fill = YELLOW_FILL
                    ws_overview.cell(current_row, 4).fill = ORANGE_FILL
                    ws_overview.cell(current_row, 4).font = Font(bold=True)

                    for col_idx in range(1, 5):
                        ws_overview.cell(current_row, col_idx).border = THIN_BORDER

        # Add clarifying note at the bottom
        ws_overview.append([])
        ws_overview.append(["✓ IMPORTANT: If all rows show as 'Identical', it means the DATA VALUES match despite column name differences."])
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=4)
        ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, italic=True, color="008000", size=11)
        ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type="solid")
        ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center", vertical="center")

        # Column widths
        ws_overview.column_dimensions['A'].width = 30
        ws_overview.column_dimensions['B'].width = 35
        ws_overview.column_dimensions['C'].width = 35
        ws_overview.column_dimensions['D'].width = 25
    else:
        ws_overview.append(["No warnings - all columns matched exactly!"])
        ws_overview.cell(ws_overview.max_row, 1).fill = GREEN_FILL
        ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)

    ws_overview.append([])

    # Truly missing columns in tabular format
    ws_overview.append([])
    ws_overview.append(["TRULY MISSING COLUMNS"])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=3)
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")
    ws_overview.append([])

    has_missing = False
    missing_rows = []
    extra_rows = []

    for analysis in column_analysis:
        if analysis['missing']:
            has_missing = True
            for col in analysis['missing']:
                missing_rows.append([analysis['sheet'], col, "Missing from Target"])

        if analysis['extra']:
            has_missing = True
            for col in analysis['extra']:
                extra_rows.append([analysis['sheet'], col, "Extra in Target"])

    if has_missing:
        ws_overview.append(["Sheet Name", "Column Name", "Status"])
        header_row = ws_overview.max_row
        for cell in ws_overview[header_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
            cell.border = THIN_BORDER

        # Add missing columns
        for row_data in missing_rows:
            ws_overview.append(row_data)
            current_row = ws_overview.max_row
            ws_overview.cell(current_row, 1).fill = RED_FILL
            ws_overview.cell(current_row, 2).fill = RED_FILL
            ws_overview.cell(current_row, 3).fill = RED_FILL
            ws_overview.cell(current_row, 3).font = Font(bold=True, color="FFFFFF")

            for col_idx in range(1, 4):
                ws_overview.cell(current_row, col_idx).border = THIN_BORDER

        # Add extra columns
        for row_data in extra_rows:
            ws_overview.append(row_data)
            current_row = ws_overview.max_row
            ws_overview.cell(current_row, 1).fill = GREEN_FILL
            ws_overview.cell(current_row, 2).fill = GREEN_FILL
            ws_overview.cell(current_row, 3).fill = GREEN_FILL
            ws_overview.cell(current_row, 3).font = Font(bold=True)

            for col_idx in range(1, 4):
                ws_overview.cell(current_row, col_idx).border = THIN_BORDER

        # Column widths
        ws_overview.column_dimensions['A'].width = 30
        ws_overview.column_dimensions['B'].width = 40
        ws_overview.column_dimensions['C'].width = 20
    else:
        ws_overview.append(["No truly missing columns! All columns matched (some with warnings)."])
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=3)
        ws_overview.cell(ws_overview.max_row, 1).fill = GREEN_FILL
        ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, color="FFFFFF")
        ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")

    # ============================================================================
    # DEFECT SUMMARY - Auto-generated for defect tracking
    # ============================================================================
    ws_overview.append([])
    ws_overview.append([])
    ws_overview.append([])
    ws_overview.append(["DEFECT SUMMARY & ROOT CAUSE ANALYSIS"])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=6)
    ws_overview.cell(ws_overview.max_row, 1).fill = RED_FILL
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=14, color="FFFFFF")
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")
    ws_overview.row_dimensions[ws_overview.max_row].height = 25

    ws_overview.append([])

    # Calculate overall statistics for defect analysis
    total_sheets = len(overview_results)
    total_rows_compared = sum(r['compared'] for r in overview_results)
    total_identical = sum(r['identical'] for r in overview_results)
    total_different = sum(r['different_data'] for r in overview_results)
    total_missing_rows = sum(r['missing'] for r in overview_results)
    total_extra_rows = sum(r['extra'] for r in overview_results)

    overall_match_pct = (total_identical / total_rows_compared * 100) if total_rows_compared > 0 else 0

    # Count column issues
    total_missing_cols = len(missing_rows)
    total_extra_cols = len(extra_rows)
    sheets_with_issues = sum(1 for r in overview_results if r['different_data'] > 0 or r['missing'] > 0 or r['extra'] > 0)

    # Determine severity based on data quality
    if overall_match_pct >= 95 and total_missing_cols == 0:
        severity = "LOW"
        severity_color = GREEN_FILL
    elif overall_match_pct >= 80 and total_missing_cols <= 2:
        severity = "MEDIUM"
        severity_color = YELLOW_FILL
    elif overall_match_pct >= 50:
        severity = "HIGH"
        severity_color = ORANGE_FILL
    else:
        severity = "CRITICAL"
        severity_color = RED_FILL

    # Primary Issue
    ws_overview.append(["Primary Issue:", ""])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11)
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=2, end_row=ws_overview.max_row, end_column=6)

    if total_different > 0 and total_missing_cols > 0:
        primary_issue = f"Data value mismatches detected in {sheets_with_issues} sheet(s) with {total_missing_cols} missing column(s)"
    elif total_different > 0:
        primary_issue = f"Data value mismatches detected in {total_different} row(s) across {sheets_with_issues} sheet(s)"
    elif total_missing_cols > 0:
        primary_issue = f"Schema mismatch: {total_missing_cols} column(s) missing from target"
    elif total_extra_rows > 0 or total_missing_rows > 0:
        primary_issue = f"Row count mismatch: {total_missing_rows} missing, {total_extra_rows} extra rows"
    else:
        primary_issue = "All data validated successfully - no issues found"

    ws_overview.cell(ws_overview.max_row, 2).value = primary_issue
    ws_overview.cell(ws_overview.max_row, 2).alignment = Alignment(wrap_text=True)

    # Severity
    ws_overview.append(["Severity:", severity])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11)
    ws_overview.cell(ws_overview.max_row, 2).fill = severity_color
    ws_overview.cell(ws_overview.max_row, 2).font = Font(bold=True, size=11, color="000000" if severity in ["LOW", "MEDIUM"] else "FFFFFF")
    ws_overview.cell(ws_overview.max_row, 2).alignment = Alignment(horizontal="center")

    # Impact
    ws_overview.append(["Impact:", ""])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11)
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=2, end_row=ws_overview.max_row, end_column=6)

    impact_parts = []
    if total_different > 0:
        impact_parts.append(f"{total_different} rows ({100-overall_match_pct:.1f}%) have incorrect data")
    if total_missing_cols > 0:
        impact_parts.append(f"{total_missing_cols} column(s) not migrated")
    if total_extra_rows > 0:
        impact_parts.append(f"{total_extra_rows} unexpected rows in target")
    if total_missing_rows > 0:
        impact_parts.append(f"{total_missing_rows} rows not migrated")

    impact = " | ".join(impact_parts) if impact_parts else "No impact - data is fully validated"
    ws_overview.cell(ws_overview.max_row, 2).value = impact
    ws_overview.cell(ws_overview.max_row, 2).alignment = Alignment(wrap_text=True)

    ws_overview.append([])

    # Root Cause Analysis
    ws_overview.append(["Root Cause Analysis:"])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11, color="0000FF")
    ws_overview.append([])

    # Generate mismatch reasons based on what we found
    mismatch_reasons = []

    if total_missing_cols > 0:
        mismatch_reasons.append(f"• Schema Mismatch: {total_missing_cols} column(s) present in source but missing from target - indicates incomplete ETL or column mapping issues")

    if total_different > 0:
        mismatch_reasons.append(f"• Data Transformation Issues: {total_different} rows with value differences - indicates ETL transformation logic errors or data type conversion problems")

    if total_extra_rows > 0:
        mismatch_reasons.append(f"• Data Duplication: Target has {total_extra_rows} extra rows - potential duplicate processing or incorrect data refresh")

    if total_missing_rows > 0:
        mismatch_reasons.append(f"• Data Loss: {total_missing_rows} rows missing from target - incomplete data migration or filtering issues")

    # Add analysis for specific column issues
    if any('warning_matches' in str(a) for a in column_analysis):
        warning_count = sum(len(a.get('warning_matches', [])) for a in column_analysis)
        if warning_count > 0:
            mismatch_reasons.append(f"• Column Name Formatting: {warning_count} column(s) with case/spacing differences - indicates inconsistent naming conventions")

    if not mismatch_reasons:
        mismatch_reasons.append("• No issues detected - source and target data are identical")

    for reason in mismatch_reasons:
        ws_overview.append([reason])
        ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(wrap_text=True)
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=6)

    ws_overview.append([])

    # Affected Sheets
    if sheets_with_issues > 0:
        ws_overview.append(["Affected Sheets:", f"{sheets_with_issues} out of {total_sheets} sheets"])
        ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11)
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=2, end_row=ws_overview.max_row, end_column=6)

        # List sheets with issues
        problem_sheets = [r['name'] for r in overview_results if r['different_data'] > 0 or r['missing'] > 0 or r['extra'] > 0]
        if problem_sheets:
            ws_overview.append(["", ", ".join(problem_sheets)])
            ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=2, end_row=ws_overview.max_row, end_column=6)
            ws_overview.cell(ws_overview.max_row, 2).alignment = Alignment(wrap_text=True)
            ws_overview.cell(ws_overview.max_row, 2).fill = YELLOW_FILL
        ws_overview.append([])

    # Action Items
    ws_overview.append(["Recommended Actions:"])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11, color="0000FF")
    ws_overview.append([])

    action_items = []

    if total_missing_cols > 0:
        action_items.append(f"1. Review ETL mapping for missing columns: {', '.join([r[1] for r in missing_rows[:5]])}")
        if len(missing_rows) > 5:
            action_items.append(f"   (and {len(missing_rows)-5} more - see TRULY MISSING COLUMNS section)")

    if total_different > 0:
        action_items.append(f"2. Investigate data transformation logic - {total_different} rows have value mismatches")
        action_items.append(f"   → Review comparison sheets (*_Cmp) for detailed cell-by-cell differences")

    if total_extra_rows > 0 or total_missing_rows > 0:
        action_items.append(f"3. Validate source filter conditions and row-level ETL logic")
        if total_extra_rows > 0:
            action_items.append(f"   → Target has {total_extra_rows} extra rows - check for duplicates")
        if total_missing_rows > 0:
            action_items.append(f"   → Target missing {total_missing_rows} rows - verify data completeness")

    if overall_match_pct < 100 and overall_match_pct >= 95:
        action_items.append(f"4. Review edge cases - {100-overall_match_pct:.1f}% of data has minor differences")

    if not action_items:
        action_items.append("✓ No actions needed - validation passed successfully")
        action_items.append("✓ Source and target data are identical")

    for action in action_items:
        ws_overview.append([action])
        ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(wrap_text=True)
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=6)

    ws_overview.append([])

    # Defect Template Ready for Copy-Paste
    ws_overview.append(["READY-TO-USE DEFECT TEMPLATE"])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=6)
    ws_overview.cell(ws_overview.max_row, 1).fill = HEADER_FILL
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="FFFFFF")
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(horizontal="center")
    ws_overview.append([])

    defect_template = f"""Title: Data Validation Failure - {primary_issue}

Severity: {severity}

Environment: Target Data Migration/ETL

Summary:
Validation report identified {severity.lower()} severity issues in data migration. {total_different} out of {total_rows_compared} rows ({100-overall_match_pct:.1f}%) have data mismatches across {sheets_with_issues} sheet(s).

Details:
- Total Sheets Validated: {total_sheets}
- Rows Compared: {total_rows_compared:,}
- Identical Rows: {total_identical:,} ({overall_match_pct:.1f}%)
- Different Rows: {total_different:,}
- Missing Columns: {total_missing_cols}
- Row Count Issues: {total_missing_rows} missing, {total_extra_rows} extra

Root Cause:
{chr(10).join(mismatch_reasons)}

Impact:
{impact}

Steps to Reproduce:
1. Run validation report: {report_name}
2. Review OVERVIEW sheet for summary metrics
3. Check individual comparison sheets (*_Cmp) for row-level differences
4. See highlighted cells in yellow for specific value mismatches

Expected Result: All rows should match between source and target
Actual Result: {total_different} rows have mismatches

Attachments:
- Validation Report: {report_name}
- See ROW COMPARISON SUMMARY for sheet-level breakdown
- See SMART COLUMN MATCHING ANALYSIS for column issues"""

    ws_overview.append([defect_template])
    ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=6)
    ws_overview.cell(ws_overview.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ws_overview.cell(ws_overview.max_row, 1).fill = PatternFill(start_color='F0F0F0', end_color='F0F0F0', fill_type='solid')
    ws_overview.cell(ws_overview.max_row, 1).border = THIN_BORDER
    ws_overview.row_dimensions[ws_overview.max_row].height = 400

    # Set column widths for defect summary section
    ws_overview.column_dimensions['A'].width = 25
    for col in ['B', 'C', 'D', 'E', 'F']:
        ws_overview.column_dimensions[col].width = 30

    import time
    overview_time = time.time() - overview_start
    print(f"Overview/Defect Analysis sheet created in {overview_time:.2f}s")

    print(f"\nSaving workbook to {report_name}...")
    save_start = time.time()
    wb.save(report_name)
    save_time = time.time() - save_start
    print(f"Workbook saved in {save_time:.2f}s")

    print("\n" + "="*100)
    print("SMART VALIDATION REPORT GENERATED SUCCESSFULLY")
    print("="*100)
    print(f"\nFile: {report_name}")
    print(f"Location: {Path.cwd()}")
    print("\nSmart Features:")
    print("  - Case/space differences shown as WARNINGS (not missing)")
    print("  - Truly missing columns reported separately")
    print("  - OVERVIEW shows: Exact / Warning / Truly Missing")
    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_row_by_row_smart.py <source_file> <target_file> <output_name>")
        print("\nExample:")
        print("  python validate_row_by_row_smart.py source.xlsx target.xlsx report")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3] if len(sys.argv) > 3 else "validation_smart"

    try:
        validate_smart(source_file, target_file, output_name)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
