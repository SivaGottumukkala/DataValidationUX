"""
Excel Validation with Highlighted Data Mismatches - Fixed Version
Properly handles Excel limitations and data types
Usage: python validate_with_highlights_fixed.py <source_file> <target_file> <output_name> [key_columns]
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from app.validators.validation_orchestrator import ValidationOrchestrator
from app.validators.row_matcher import RowMatcher


# Color definitions
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)


def safe_sheet_name(name: str, suffix: str = "", max_length: int = 31) -> str:
    """
    Create a safe Excel sheet name (max 31 chars, no special chars)
    """
    # Remove invalid characters
    invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
    for char in invalid_chars:
        name = name.replace(char, '_')

    # Combine name and suffix
    full_name = f"{name}_{suffix}" if suffix else name

    # Truncate if needed
    if len(full_name) > max_length:
        # Reserve space for suffix
        if suffix:
            name_space = max_length - len(suffix) - 1
            full_name = f"{name[:name_space]}_{suffix}"
        else:
            full_name = name[:max_length]

    return full_name


def safe_value(val):
    """
    Convert value to Excel-safe format, escaping formula characters
    """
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


def validate_with_highlights(source_file: str, target_file: str, output_name: str, key_columns: list = None):
    """
    Validate Excel files with highlighted data mismatches
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    print("\n" + "="*100)
    print("EXCEL VALIDATION WITH DATA MISMATCH HIGHLIGHTING")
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
    wb.remove(wb.active)  # Remove default sheet

    # Create overview sheet
    ws_overview = wb.create_sheet("Overview")
    ws_overview.append(["VALIDATION REPORT"])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append([])
    ws_overview.append(["Source File", Path(source_file).name])
    ws_overview.append(["Target File", Path(target_file).name])
    ws_overview.append([])
    ws_overview.append(["Total Sheets Validated", len(common_sheets)])
    ws_overview.column_dimensions['A'].width = 25
    ws_overview.column_dimensions['B'].width = 50

    orchestrator = ValidationOrchestrator()
    matcher = RowMatcher()

    sheet_results = []

    for i, sheet_name in enumerate(sorted(common_sheets), 1):
        print(f"\n[{i}/{len(common_sheets)}] Processing: \"{sheet_name}\"...", end=" ")

        try:
            # Load sheets
            source_df = pd.read_excel(source_file, sheet_name=sheet_name)
            target_df = pd.read_excel(target_file, sheet_name=sheet_name)

            # Handle header issues
            if 'Unnamed' in str(target_df.columns[0]):
                target_df = pd.read_excel(target_file, sheet_name=sheet_name, header=1)
                if 'Unnamed: 0' in target_df.columns:
                    target_df = target_df.drop(columns=['Unnamed: 0'])

            # Validate
            result = orchestrator.validate(source_df, target_df, key_columns=key_columns)

            # Store results for overview
            sheet_results.append({
                "name": sheet_name,
                "status": result['status'],
                "match_rate": result['row_validation']['match_rate_percent'],
                "mismatches": result['row_validation'].get('matched_with_differences', 0)
            })

            # Create summary sheet
            safe_name = safe_sheet_name(sheet_name, "", 25)
            ws_summary = wb.create_sheet(safe_name)

            summary_rows = [
                ["Sheet", sheet_name],
                ["Status", result['status']],
                [],
                ["Source Rows", result['metadata']['source_row_count']],
                ["Target Rows", result['metadata']['target_row_count']],
                ["Matched", result['row_validation']['matched_rows']],
                ["Missing", result['row_validation']['missing_rows']],
                ["Extra", result['row_validation']['extra_rows']],
                ["Match Rate %", f"{result['row_validation']['match_rate_percent']}%"],
                [],
                ["Column Status", result['column_validation']['status']],
                ["Case Mismatches", result['column_validation']['total_mismatches']],
            ]

            for row_data in summary_rows:
                ws_summary.append(row_data)

            ws_summary.column_dimensions['A'].width = 20
            ws_summary.column_dimensions['B'].width = 30

            # Data Mismatches sheet
            if key_columns and result['row_validation'].get('matched_with_differences', 0) > 0:
                match_result = matcher.match_rows(source_df, target_df, key_columns=key_columns)

                if match_result['difference_details']:
                    ws_diff = wb.create_sheet(safe_sheet_name(sheet_name, "Diffs", 27))

                    print(f"Found {len(match_result['difference_details'])} mismatches")

                    # Headers
                    headers = ["SrcRow", "TgtRow", "Type"] + [str(col) for col in source_df.columns]
                    safe_headers = [safe_value(h) for h in headers]
                    ws_diff.append(safe_headers)

                    # Style header row
                    for col_idx, cell in enumerate(ws_diff[1], 1):
                        cell.fill = HEADER_FILL
                        cell.font = HEADER_FONT
                        cell.alignment = Alignment(horizontal="center", wrap_text=True)
                        cell.border = THIN_BORDER

                    row_num = 2
                    for diff in match_result['difference_details'][:50]:  # First 50
                        source_row_idx = diff['source_row']
                        target_row_idx = diff['target_row']
                        differences = diff['differences']

                        # Source row
                        source_data = source_df.iloc[source_row_idx]
                        source_values = [safe_value(source_row_idx), safe_value(target_row_idx), "SOURCE"]
                        source_values.extend([safe_value(v) for v in source_data.values])
                        ws_diff.append(source_values)

                        # Highlight differences in source row
                        for col_name in differences.keys():
                            if col_name in source_df.columns:
                                col_idx = list(source_df.columns).index(col_name) + 4  # +3 for SrcRow/TgtRow/Type, +1 for 1-based
                                cell = ws_diff.cell(row_num, col_idx)
                                cell.fill = YELLOW_FILL
                                cell.font = Font(bold=True)
                                cell.border = THIN_BORDER

                        row_num += 1

                        # Target row
                        target_data = target_df.iloc[target_row_idx]
                        target_values = [safe_value(source_row_idx), safe_value(target_row_idx), "TARGET"]
                        target_values.extend([safe_value(v) for v in target_data.values])
                        ws_diff.append(target_values)

                        # Highlight differences in target row
                        for col_name in differences.keys():
                            if col_name in target_df.columns:
                                col_idx = list(target_df.columns).index(col_name) + 4
                                cell = ws_diff.cell(row_num, col_idx)
                                cell.fill = YELLOW_FILL
                                cell.font = Font(bold=True)
                                cell.border = THIN_BORDER

                        row_num += 1

                    # Set column widths
                    for col_idx in range(1, len(headers) + 1):
                        ws_diff.column_dimensions[get_column_letter(col_idx)].width = 15

                else:
                    print(f"{result['status']} (Match: {result['row_validation']['match_rate_percent']}%)")
            else:
                print(f"{result['status']} (Match: {result['row_validation']['match_rate_percent']}%)")

        except Exception as e:
            print(f"ERROR: {str(e)[:100]}")
            sheet_results.append({
                "name": sheet_name,
                "status": "ERROR",
                "match_rate": 0,
                "mismatches": 0
            })

    # Add results to overview
    ws_overview.append([])
    ws_overview.append(["SHEET RESULTS"])
    ws_overview.append(["Sheet Name", "Status", "Match Rate %", "Data Mismatches"])

    for result in sheet_results:
        ws_overview.append([
            result['name'],
            result['status'],
            f"{result['match_rate']}%" if isinstance(result['match_rate'], (int, float)) else result['match_rate'],
            result['mismatches']
        ])

    # Save workbook
    try:
        wb.save(report_name)

        print("\n" + "="*100)
        print("REPORT GENERATED SUCCESSFULLY")
        print("="*100)
        print(f"\nFile: {report_name}")
        print(f"Location: {Path.cwd()}")
        print("\nReport Features:")
        print("  - Overview sheet with all results")
        print("  - Summary for each sheet")
        print("  - Data Mismatches with YELLOW highlighting")
        print("  - Side-by-side SOURCE vs TARGET rows")
        print("  - Row numbers (SrcRow, TgtRow)")
        print()

    except Exception as e:
        print(f"\nERROR saving workbook: {e}")
        raise


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_with_highlights_fixed.py <source_file> <target_file> <output_name> [key_columns]")
        print("\nExamples:")
        print("  python validate_with_highlights_fixed.py source.xlsx target.xlsx report")
        print("  python validate_with_highlights_fixed.py source.xlsx target.xlsx report \"Chassis ID\"")
        print("\nNote: Use key columns to see data mismatches in matched rows")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3] if len(sys.argv) > 3 else "validation_report"

    key_columns = None
    if len(sys.argv) > 4:
        key_columns = [col.strip() for col in sys.argv[4].split(',')]

    try:
        validate_with_highlights(source_file, target_file, output_name, key_columns)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
