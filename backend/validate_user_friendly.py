"""
User-Friendly Excel Validation Report
For each sheet: Source | Target | Comparison (with yellow highlights)
Usage: python validate_user_friendly.py <source_file> <target_file> <output_name> [key_columns]
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from app.validators.validation_orchestrator import ValidationOrchestrator
from app.validators.row_matcher import RowMatcher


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


def add_dataframe_to_sheet(ws, df, title, header_fill):
    """Add a DataFrame to a worksheet with formatting"""
    # Add title
    ws.append([title])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(df.columns), 1))
    title_cell = ws.cell(1, 1)
    title_cell.font = Font(bold=True, size=14)
    title_cell.alignment = Alignment(horizontal="center")
    ws.append([])

    # Add headers
    headers = list(df.columns)
    safe_headers = [safe_value(h) for h in headers]
    ws.append(safe_headers)
    header_row = ws.max_row

    for col_idx, cell in enumerate(ws[header_row], 1):
        cell.fill = header_fill
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = THIN_BORDER

    # Add data
    for _, row in df.iterrows():
        safe_row = [safe_value(v) for v in row]
        ws.append(safe_row)

    # Set column widths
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


def validate_user_friendly(source_file: str, target_file: str, output_name: str, key_columns: list = None):
    """
    Create user-friendly validation report with Source | Target | Comparison sheets
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    print("\n" + "="*100)
    print("USER-FRIENDLY EXCEL VALIDATION REPORT")
    print("="*100)

    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"Report: {report_name}")
    if key_columns:
        print(f"Key Columns: {', '.join(key_columns)}")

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
    ws_overview.append(["VALIDATION REPORT OVERVIEW"])
    ws_overview.merge_cells('A1:D1')
    ws_overview['A1'].font = Font(bold=True, size=16)
    ws_overview['A1'].alignment = Alignment(horizontal="center")
    ws_overview.append([])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append(["Source File", Path(source_file).name])
    ws_overview.append(["Target File", Path(target_file).name])
    ws_overview.append(["Total Sheets", len(common_sheets)])
    ws_overview.append([])
    ws_overview.append(["Sheet Name", "Source Rows", "Target Rows", "Matched", "Identical", "Different Data", "Missing", "Extra", "Status"])

    # Header row
    for cell in ws_overview[8]:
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
    ws_overview.column_dimensions['I'].width = 12

    orchestrator = ValidationOrchestrator()
    matcher = RowMatcher()

    overview_results = []

    for i, sheet_name in enumerate(sorted(common_sheets), 1):
        print(f"\n[{i}/{len(common_sheets)}] Processing: \"{sheet_name}\"...")

        try:
            # Load sheets
            source_df = pd.read_excel(source_file, sheet_name=sheet_name)
            target_df = pd.read_excel(target_file, sheet_name=sheet_name)

            # Handle header issues
            if 'Unnamed' in str(target_df.columns[0]):
                target_df = pd.read_excel(target_file, sheet_name=sheet_name, header=1)
                if 'Unnamed: 0' in target_df.columns:
                    target_df = target_df.drop(columns=['Unnamed: 0'])

            # Remove completely blank rows from both dataframes
            source_df = source_df.dropna(how='all')
            target_df = target_df.dropna(how='all')

            # Reset index after dropping rows
            source_df = source_df.reset_index(drop=True)
            target_df = target_df.reset_index(drop=True)

            print(f"  Source: {len(source_df)} rows, {len(source_df.columns)} columns (after removing blank rows)")
            print(f"  Target: {len(target_df)} rows, {len(target_df.columns)} columns (after removing blank rows)")

            # Validate - orchestrator handles column alignment
            result = orchestrator.validate(source_df, target_df, key_columns=key_columns)

            # Get match result with column alignment
            match_result = None
            if key_columns:
                # Use the aligned DataFrames from orchestrator if column mismatches exist
                if result['column_validation'].get('column_mapping'):
                    target_df_aligned = target_df.copy()
                    reverse_mapping = {v: k for k, v in result['column_validation']['column_mapping'].items()}
                    target_df_aligned = target_df_aligned.rename(columns=reverse_mapping)
                    match_result = matcher.match_rows(source_df, target_df_aligned, key_columns=key_columns)
                else:
                    match_result = matcher.match_rows(source_df, target_df, key_columns=key_columns)

            # Store overview results
            matched_total = result['row_validation']['matched_rows']
            data_mismatches = result['row_validation'].get('matched_with_differences', 0)
            identical_matches = matched_total - data_mismatches

            overview_results.append({
                "name": sheet_name,
                "source_rows": len(source_df),
                "target_rows": len(target_df),
                "matched": matched_total,
                "identical": identical_matches,
                "different_data": data_mismatches,
                "missing": result['row_validation']['missing_rows'],
                "extra": result['row_validation']['extra_rows'],
                "status": result['status']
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
            matched_total = result['row_validation']['matched_rows']
            data_mismatches = result['row_validation'].get('matched_with_differences', 0)
            identical_matches = matched_total - data_mismatches

            ws_comp.append(["Metric", "Count", "Explanation"])
            ws_comp.cell(3, 1).fill = HEADER_FILL
            ws_comp.cell(3, 1).font = HEADER_FONT
            ws_comp.cell(3, 2).fill = HEADER_FILL
            ws_comp.cell(3, 2).font = HEADER_FONT
            ws_comp.cell(3, 3).fill = HEADER_FILL
            ws_comp.cell(3, 3).font = HEADER_FONT

            ws_comp.append(["Source Rows", len(source_df), "Total rows in source file"])
            ws_comp.append(["Target Rows", len(target_df), "Total rows in target file"])
            ws_comp.append(["Matched", matched_total, "Rows found in BOTH files (by Chassis ID)"])
            ws_comp.append(["Identical", identical_matches, "Matched rows with ALL data exactly the same"])
            ws_comp.append(["Different Data", data_mismatches, "Matched rows with SOME columns different (YELLOW)"])
            ws_comp.cell(7, 2).font = Font(bold=True, color="FF0000")  # Highlight difference count in red
            ws_comp.append(["Missing", result['row_validation']['missing_rows'], "Rows in source but NOT in target"])
            ws_comp.append(["Extra", result['row_validation']['extra_rows'], "Rows in target but NOT in source"])
            ws_comp.append(["Status", result['status'], "Overall validation result"])

            # Set column widths
            ws_comp.column_dimensions['A'].width = 20
            ws_comp.column_dimensions['B'].width = 12
            ws_comp.column_dimensions['C'].width = 50

            ws_comp.append([])

            # DATA MISMATCHES - HIGHLIGHTED IN YELLOW
            if match_result and match_result['difference_details']:
                ws_comp.append(["DATA MISMATCHES (Yellow = Different Value)"])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
                ws_comp.append([])

                # Headers
                headers = ["Src Row", "Tgt Row", "Type"] + list(source_df.columns)
                safe_headers = [safe_value(h) for h in headers]
                ws_comp.append(safe_headers)
                header_row = ws_comp.max_row
                for cell in ws_comp[header_row]:
                    cell.fill = HEADER_FILL
                    cell.font = HEADER_FONT
                    cell.border = THIN_BORDER

                # Add mismatches
                for diff in match_result['difference_details'][:50]:  # First 50
                    src_idx = diff['source_row']
                    tgt_idx = diff['target_row']
                    differences = diff['differences']

                    # SOURCE row
                    src_data = source_df.iloc[src_idx]
                    src_values = [src_idx, tgt_idx, "SOURCE"] + [safe_value(v) for v in src_data.values]
                    ws_comp.append(src_values)
                    src_row = ws_comp.max_row

                    # Highlight differences in SOURCE
                    for col_name in differences.keys():
                        if col_name in source_df.columns:
                            col_idx = list(source_df.columns).index(col_name) + 4
                            cell = ws_comp.cell(src_row, col_idx)
                            cell.fill = YELLOW_FILL
                            cell.font = Font(bold=True)

                    # TARGET row
                    tgt_data = target_df.iloc[tgt_idx]
                    tgt_values = [src_idx, tgt_idx, "TARGET"] + [safe_value(v) for v in tgt_data.values]
                    ws_comp.append(tgt_values)
                    tgt_row = ws_comp.max_row

                    # Highlight differences in TARGET
                    for col_name in differences.keys():
                        if col_name in target_df.columns:
                            col_idx = list(target_df.columns).index(col_name) + 4
                            cell = ws_comp.cell(tgt_row, col_idx)
                            cell.fill = YELLOW_FILL
                            cell.font = Font(bold=True)

                ws_comp.append([])

            # MISSING ROWS
            if result['row_validation']['missing_rows'] > 0:
                ws_comp.append(["MISSING ROWS (In Source, NOT in Target)"])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12)
                ws_comp.append([])
                ws_comp.append([f"Total: {result['row_validation']['missing_rows']} rows"])
                ws_comp.append(["(See Source sheet for full data)"])
                ws_comp.append([])

            # EXTRA ROWS
            if result['row_validation']['extra_rows'] > 0:
                ws_comp.append(["EXTRA ROWS (In Target, NOT in Source)"])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12)
                ws_comp.append([])
                ws_comp.append([f"Total: {result['row_validation']['extra_rows']} rows"])
                ws_comp.append(["(See Target sheet for full data)"])
                ws_comp.append([])

            # Set column widths for comparison
            for col_idx in range(1, ws_comp.max_column + 1):
                ws_comp.column_dimensions[get_column_letter(col_idx)].width = 15

            print(f"  Created: {base_name}_Cmp (Mismatches: {result['row_validation'].get('matched_with_differences', 0)})")
            print(f"  Status: {result['status']} ({result['row_validation']['match_rate_percent']}% match)")

        except Exception as e:
            import traceback
            print(f"  ERROR: {str(e)[:150]}")
            print(f"  Details: {traceback.format_exc()[:200]}")
            overview_results.append({
                "name": sheet_name,
                "source_rows": len(source_df) if 'source_df' in locals() else 0,
                "target_rows": len(target_df) if 'target_df' in locals() else 0,
                "matched": 0,
                "identical": 0,
                "different_data": 0,
                "missing": 0,
                "extra": 0,
                "status": "ERROR"
            })

    # Add results to overview
    for res in overview_results:
        ws_overview.append([
            res['name'],
            res['source_rows'],
            res['target_rows'],
            res['matched'],
            res['identical'],
            res['different_data'],
            res['missing'],
            res['extra'],
            res['status']
        ])

    # Save workbook
    wb.save(report_name)

    print("\n" + "="*100)
    print("REPORT GENERATED SUCCESSFULLY")
    print("="*100)
    print(f"\nFile: {report_name}")
    print(f"Location: {Path.cwd()}")
    print("\nFor each sheet you get 3 tabs:")
    print("  1. SheetName_Src  = Complete SOURCE data")
    print("  2. SheetName_Tgt  = Complete TARGET data")
    print("  3. SheetName_Cmp  = COMPARISON with YELLOW highlights on mismatches")
    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_user_friendly.py <source_file> <target_file> <output_name> [key_columns]")
        print("\nExample:")
        print("  python validate_user_friendly.py source.xlsx target.xlsx report \"Chassis ID\"")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3] if len(sys.argv) > 3 else "validation_report"

    key_columns = None
    if len(sys.argv) > 4:
        key_columns = [col.strip() for col in sys.argv[4].split(',')]

    try:
        validate_user_friendly(source_file, target_file, output_name, key_columns)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
