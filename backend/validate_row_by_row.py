"""
Row-by-Row Validation (Positional Comparison)
Compares row 0 to row 0, row 1 to row 1, etc. (not by ID matching)
Usage: python validate_row_by_row.py <source_file> <target_file> <output_name>
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# Color definitions
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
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
    """Convert value to Excel-safe format, escaping formula characters"""
    if pd.isna(val):
        return ""
    elif isinstance(val, (int, float)):
        if np.isnan(val) or np.isinf(val):
            return ""
        return val
    elif isinstance(val, (pd.Timestamp, datetime)):
        return val.strftime("%Y-%m-%d %H:%M:%S")
    else:
        str_val = str(val)
        # Escape formula characters to prevent Excel formula injection
        if str_val and str_val[0] in ('=', '+', '-', '@'):
            return "'" + str_val
        return str_val


def compare_row_by_row(source_df, target_df):
    """
    Compare DataFrames row-by-row (positionally)

    Returns:
        dict with comparison results
    """
    # Get common columns (only compare columns that exist in both)
    # Exclude internal tracking columns
    internal_cols = {'_original_row_number'}
    common_cols = list((set(source_df.columns) & set(target_df.columns)) - internal_cols)
    common_cols.sort()  # Keep consistent order

    # Get row counts
    min_rows = min(len(source_df), len(target_df))
    max_rows = max(len(source_df), len(target_df))

    identical_rows = 0
    different_rows = 0
    difference_details = []

    # Compare common rows
    for i in range(min_rows):
        src_row = source_df.iloc[i]
        tgt_row = target_df.iloc[i]

        differences = {}

        for col in common_cols:
            src_val = src_row[col]
            tgt_val = tgt_row[col]

            # Handle NaN comparison
            src_is_null = pd.isna(src_val)
            tgt_is_null = pd.isna(tgt_val)

            if src_is_null and tgt_is_null:
                continue

            if src_is_null or tgt_is_null:
                differences[col] = {
                    "source": None if src_is_null else src_val,
                    "target": None if tgt_is_null else tgt_val
                }
                continue

            # Compare values with robust type handling
            # Normalize both values for comparison
            def normalize_value(val):
                """Normalize value for comparison"""
                if pd.isna(val):
                    return None
                # Try as number first
                if isinstance(val, (int, float)):
                    return val
                # Try converting string to number
                val_str = str(val).strip()
                try:
                    # Try int first
                    if '.' not in val_str:
                        return int(val_str)
                    # Then float
                    return float(val_str)
                except (ValueError, TypeError):
                    # Return normalized string (lowercase, stripped)
                    return val_str.lower()

            src_normalized = normalize_value(src_val)
            tgt_normalized = normalize_value(tgt_val)

            # Compare normalized values
            if isinstance(src_normalized, (int, float)) and isinstance(tgt_normalized, (int, float)):
                # Numeric comparison
                if not np.isclose(src_normalized, tgt_normalized, rtol=1e-9, atol=1e-9, equal_nan=True):
                    differences[col] = {"source": src_val, "target": tgt_val}
            elif src_normalized != tgt_normalized:
                # String comparison (already normalized)
                differences[col] = {"source": src_val, "target": tgt_val}

        if differences:
            different_rows += 1
            # Use original Excel row number if available, otherwise use index
            original_row = src_row.get('_original_row_number', i + 2)
            difference_details.append({
                "row_index": i,
                "original_excel_row": int(original_row) if pd.notna(original_row) else i + 2,
                "differences": differences
            })
        else:
            identical_rows += 1

    # Handle row count mismatches
    missing_rows = len(source_df) - min_rows  # Extra rows in source
    extra_rows = len(target_df) - min_rows    # Extra rows in target

    return {
        "common_columns": common_cols,
        "source_only_columns": list(set(source_df.columns) - set(target_df.columns)),
        "target_only_columns": list(set(target_df.columns) - set(source_df.columns)),
        "total_source_rows": len(source_df),
        "total_target_rows": len(target_df),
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
    safe_headers = [safe_value(h) for h in headers]
    ws.append(safe_headers)
    header_row = ws.max_row

    for col_idx, cell in enumerate(ws[header_row], 1):
        cell.fill = header_fill
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = THIN_BORDER

    for _, row in df.iterrows():
        safe_row = [safe_value(v) for v in row]
        ws.append(safe_row)

    for col_idx, col_name in enumerate(headers, 1):
        col_letter = get_column_letter(col_idx)
        max_length = len(str(col_name))
        for cell in ws[col_letter]:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        ws.column_dimensions[col_letter].width = min(max_length + 2, 40)


def validate_row_by_row(source_file: str, target_file: str, output_name: str):
    """
    Create row-by-row validation report
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    print("\n" + "="*100)
    print("ROW-BY-ROW VALIDATION REPORT (Positional Comparison)")
    print("="*100)

    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"Report: {report_name}")

    # Get sheets
    xl_source = pd.ExcelFile(source_file)
    xl_target = pd.ExcelFile(target_file)

    common_sheets = set(xl_source.sheet_names) & set(xl_target.sheet_names)
    print(f"\nValidating: {len(common_sheets)} common sheets")

    # Create Excel workbook
    wb = Workbook()
    wb.remove(wb.active)

    # Create overview sheet
    ws_overview = wb.create_sheet("OVERVIEW")
    ws_overview.append(["ROW-BY-ROW VALIDATION REPORT"])
    ws_overview.merge_cells('A1:D1')
    ws_overview['A1'].font = Font(bold=True, size=16)
    ws_overview['A1'].alignment = Alignment(horizontal="center")
    ws_overview.append([])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append(["Source File", Path(source_file).name])
    ws_overview.append(["Target File", Path(target_file).name])
    ws_overview.append(["Comparison Mode", "Row-by-Row (Position-based)"])
    ws_overview.append(["Total Sheets", len(common_sheets)])
    ws_overview.append([])
    ws_overview.append(["Sheet Name", "Source Rows", "Target Rows", "Compared", "Identical", "Different Data", "Missing", "Extra"])

    # Header row
    for cell in ws_overview[9]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    ws_overview.column_dimensions['A'].width = 30
    ws_overview.column_dimensions['B'].width = 12
    ws_overview.column_dimensions['C'].width = 12
    ws_overview.column_dimensions['D'].width = 12
    ws_overview.column_dimensions['E'].width = 12
    ws_overview.column_dimensions['F'].width = 14
    ws_overview.column_dimensions['G'].width = 12
    ws_overview.column_dimensions['H'].width = 12

    overview_results = []

    for i, sheet_name in enumerate(sorted(common_sheets), 1):
        print(f"\n[{i}/{len(common_sheets)}] Processing: \"{sheet_name}\"...")

        try:
            # Load sheets
            source_df = pd.read_excel(source_file, sheet_name=sheet_name)
            target_df = pd.read_excel(target_file, sheet_name=sheet_name)

            # Handle header issues - check BOTH source and target
            source_has_unnamed = 'Unnamed' in str(source_df.columns[0])
            target_has_unnamed = 'Unnamed' in str(target_df.columns[0])

            # If either has unnamed headers, re-read with header=1
            if source_has_unnamed or target_has_unnamed:
                source_df = pd.read_excel(source_file, sheet_name=sheet_name, header=1)
                target_df = pd.read_excel(target_file, sheet_name=sheet_name, header=1)

                # Drop Unnamed: 0 column if present in either
                if 'Unnamed: 0' in source_df.columns:
                    source_df = source_df.drop(columns=['Unnamed: 0'])
                if 'Unnamed: 0' in target_df.columns:
                    target_df = target_df.drop(columns=['Unnamed: 0'])

            # Preserve original Excel row numbers BEFORE dropping blank rows
            # Excel rows are 1-indexed, and we have header row, so original row = index + 2
            source_df['_original_row_number'] = source_df.index + 2
            target_df['_original_row_number'] = target_df.index + 2

            # Remove completely blank rows from both dataframes
            source_df = source_df.dropna(how='all')
            target_df = target_df.dropna(how='all')

            # Reset index after dropping rows (but keep original row numbers in column)
            source_df = source_df.reset_index(drop=True)
            target_df = target_df.reset_index(drop=True)

            print(f"  Source: {len(source_df)} rows, {len(source_df.columns)} columns (after removing blank rows)")
            print(f"  Target: {len(target_df)} rows, {len(target_df.columns)} columns (after removing blank rows)")

            # Compare row-by-row
            result = compare_row_by_row(source_df, target_df)

            # Store overview results
            overview_results.append({
                "name": sheet_name,
                "source_rows": result['total_source_rows'],
                "target_rows": result['total_target_rows'],
                "compared": result['compared_rows'],
                "identical": result['identical_rows'],
                "different_data": result['different_rows'],
                "missing": result['missing_rows'],
                "extra": result['extra_rows']
            })

            # Create sheets for this data
            base_name = safe_sheet_name(sheet_name, "", 20)

            # 1. SOURCE SHEET
            ws_source = wb.create_sheet(f"{base_name}_Src")
            add_dataframe_to_sheet(ws_source, source_df, f"SOURCE: {sheet_name}", BLUE_FILL)
            print(f"  Created: {base_name}_Src")

            # 2. TARGET SHEET
            ws_target = wb.create_sheet(f"{base_name}_Tgt")
            add_dataframe_to_sheet(ws_target, target_df, f"TARGET: {sheet_name}", BLUE_FILL)
            print(f"  Created: {base_name}_Tgt")

            # 3. COMPARISON SHEET
            ws_comp = wb.create_sheet(f"{base_name}_Cmp")
            ws_comp.append([f"COMPARISON: {sheet_name}"])
            ws_comp.merge_cells(start_row=1, start_column=1, end_row=1, end_column=5)
            ws_comp['A1'].font = Font(bold=True, size=14)
            ws_comp['A1'].alignment = Alignment(horizontal="center")
            ws_comp.append([])

            # Clear metrics summary
            ws_comp.append(["Metric", "Count", "Explanation"])
            ws_comp.cell(3, 1).fill = HEADER_FILL
            ws_comp.cell(3, 1).font = HEADER_FONT
            ws_comp.cell(3, 2).fill = HEADER_FILL
            ws_comp.cell(3, 2).font = HEADER_FONT
            ws_comp.cell(3, 3).fill = HEADER_FILL
            ws_comp.cell(3, 3).font = HEADER_FONT

            ws_comp.append(["Source Rows", result['total_source_rows'], "Total rows in source file"])
            ws_comp.append(["Target Rows", result['total_target_rows'], "Total rows in target file"])
            ws_comp.append(["Compared Rows", result['compared_rows'], "Rows compared position-by-position"])
            ws_comp.append(["Identical", result['identical_rows'], "Rows with ALL data exactly the same"])
            ws_comp.append(["Different Data", result['different_rows'], "Rows with SOME columns different (YELLOW)"])
            ws_comp.cell(7, 2).font = Font(bold=True, color="FF0000")
            ws_comp.append(["Missing", result['missing_rows'], "Extra rows in source (not in target)"])
            ws_comp.append(["Extra", result['extra_rows'], "Extra rows in target (not in source)"])

            ws_comp.column_dimensions['A'].width = 20
            ws_comp.column_dimensions['B'].width = 12
            ws_comp.column_dimensions['C'].width = 50

            ws_comp.append([])

            # Column differences
            if result['source_only_columns'] or result['target_only_columns']:
                ws_comp.append(["COLUMN DIFFERENCES"])
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12)
                ws_comp.append([])

                if result['source_only_columns']:
                    ws_comp.append([f"Columns ONLY in Source ({len(result['source_only_columns'])}):", ", ".join(result['source_only_columns'][:10])])

                if result['target_only_columns']:
                    ws_comp.append([f"Columns ONLY in Target ({len(result['target_only_columns'])}):", ", ".join(result['target_only_columns'][:10])])

                ws_comp.append([])

            # DATA MISMATCHES - HIGHLIGHTED IN YELLOW
            if result['difference_details']:
                ws_comp.append(["ROW-BY-ROW DATA MISMATCHES (Yellow = Different Value)"])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
                ws_comp.append([])

                # Headers - use common columns only
                headers = ["Row #", "Type"] + result['common_columns']
                safe_headers = [safe_value(h) for h in headers]
                ws_comp.append(safe_headers)
                header_row = ws_comp.max_row
                for cell in ws_comp[header_row]:
                    cell.fill = HEADER_FILL
                    cell.font = HEADER_FONT
                    cell.border = THIN_BORDER

                # Add all mismatches (no limit)
                for diff in result['difference_details']:
                    row_idx = diff['row_index']
                    differences = diff['differences']

                    # SOURCE row
                    src_data = source_df.iloc[row_idx]
                    src_values = [row_idx, "SOURCE"]
                    for col in result['common_columns']:
                        src_values.append(safe_value(src_data[col]))
                    ws_comp.append(src_values)
                    src_row = ws_comp.max_row

                    # Highlight differences in SOURCE
                    for col_name in differences.keys():
                        if col_name in result['common_columns']:
                            col_idx = result['common_columns'].index(col_name) + 3  # +2 for Row#/Type, +1 for 1-based
                            cell = ws_comp.cell(src_row, col_idx)
                            cell.fill = YELLOW_FILL
                            cell.font = Font(bold=True)

                    # TARGET row
                    tgt_data = target_df.iloc[row_idx]
                    tgt_values = [row_idx, "TARGET"]
                    for col in result['common_columns']:
                        tgt_values.append(safe_value(tgt_data[col]))
                    ws_comp.append(tgt_values)
                    tgt_row = ws_comp.max_row

                    # Highlight differences in TARGET
                    for col_name in differences.keys():
                        if col_name in result['common_columns']:
                            col_idx = result['common_columns'].index(col_name) + 3
                            cell = ws_comp.cell(tgt_row, col_idx)
                            cell.fill = YELLOW_FILL
                            cell.font = Font(bold=True)

                ws_comp.append([])

            # Set column widths for comparison
            for col_idx in range(1, ws_comp.max_column + 1):
                ws_comp.column_dimensions[get_column_letter(col_idx)].width = 15

            print(f"  Created: {base_name}_Cmp (Differences: {result['different_rows']})")
            identical_pct = (result['identical_rows'] / result['compared_rows'] * 100) if result['compared_rows'] > 0 else 0
            print(f"  Result: {result['identical_rows']}/{result['compared_rows']} identical ({identical_pct:.1f}%)")

        except Exception as e:
            import traceback
            print(f"  ERROR: {str(e)[:150]}")
            print(f"  Details: {traceback.format_exc()[:200]}")
            overview_results.append({
                "name": sheet_name,
                "source_rows": len(source_df) if 'source_df' in locals() else 0,
                "target_rows": len(target_df) if 'target_df' in locals() else 0,
                "compared": 0,
                "identical": 0,
                "different_data": 0,
                "missing": 0,
                "extra": 0
            })

    # Add results to overview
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

    # Save workbook
    wb.save(report_name)

    print("\n" + "="*100)
    print("REPORT GENERATED SUCCESSFULLY")
    print("="*100)
    print(f"\nFile: {report_name}")
    print(f"Location: {Path.cwd()}")
    print("\nComparison Mode: ROW-BY-ROW (Position-based)")
    print("  - Row 0 (source) vs Row 0 (target)")
    print("  - Row 1 (source) vs Row 1 (target)")
    print("  - etc.")
    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_row_by_row.py <source_file> <target_file> <output_name>")
        print("\nExample:")
        print("  python validate_row_by_row.py source.xlsx target.xlsx report")
        print("\nNote: Compares row-by-row positionally (NOT by ID matching)")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3] if len(sys.argv) > 3 else "validation_row_by_row"

    try:
        validate_row_by_row(source_file, target_file, output_name)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
