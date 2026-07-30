"""
Excel Validation with Highlighted Data Mismatches
Shows matched rows with differences side-by-side, highlighting mismatched values
Usage: python validate_with_highlights.py <source_file> <target_file> <output_name> [key_columns]
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from app.validators.validation_orchestrator import ValidationOrchestrator
from app.validators.row_matcher import RowMatcher


# Color definitions
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)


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

    orchestrator = ValidationOrchestrator()
    matcher = RowMatcher()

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

            # Create summary sheet
            safe_name = sheet_name[:28]  # Leave room for suffix
            ws_summary = wb.create_sheet(f"{safe_name}_Summary")

            summary_data = [
                ["VALIDATION SUMMARY", ""],
                ["Sheet Name", sheet_name],
                ["Status", result['status']],
                ["", ""],
                ["Source Rows", result['metadata']['source_row_count']],
                ["Target Rows", result['metadata']['target_row_count']],
                ["Matched Rows", result['row_validation']['matched_rows']],
                ["Missing Rows", result['row_validation']['missing_rows']],
                ["Extra Rows", result['row_validation']['extra_rows']],
                ["Match Rate %", result['row_validation']['match_rate_percent']],
                ["", ""],
                ["Column Validation", result['column_validation']['status']],
                ["Column Mismatches", result['column_validation']['total_mismatches']],
            ]

            for row in summary_data:
                ws_summary.append(row)

            # Style summary
            ws_summary.column_dimensions['A'].width = 25
            ws_summary.column_dimensions['B'].width = 40

            # Check for column structure differences
            source_cols = set(source_df.columns)
            target_cols = set(target_df.columns)
            missing_cols = source_cols - target_cols
            extra_cols = target_cols - source_cols

            # If column structures differ, all rows should be considered mismatched
            column_structure_differs = bool(missing_cols or extra_cols)

            # If we used key columns, get matched rows with differences
            if key_columns and result['row_validation'].get('matched_with_differences', 0) > 0:
                # Re-run matcher to get detailed differences
                match_result = matcher.match_rows(source_df, target_df, key_columns=key_columns)

                if match_result['difference_details'] or column_structure_differs:
                    # Create Data Mismatch sheet
                    ws_diff = wb.create_sheet(f"{safe_name}_Mismatches")

                    print(f"FAIL ({match_result['matched_with_differences']} mismatches)")

                    # Build comparison data - use ALL columns from both dataframes
                    all_columns = sorted(source_cols | target_cols)
                    headers = ["Source Row", "Target Row", "Status"] + all_columns
                    ws_diff.append(headers)

                    # Style header row
                    for cell in ws_diff[1]:
                        cell.fill = HEADER_FILL
                        cell.font = HEADER_FONT
                        cell.alignment = Alignment(horizontal="center", vertical="center")

                    row_num = 2
                    # Show ALL mismatches, not just first 100
                    for diff in match_result['difference_details']:
                        source_row_idx = diff['source_row']
                        target_row_idx = diff['target_row']
                        differences = diff['differences']

                        # Build source row with all columns (including missing ones)
                        source_data = source_df.iloc[source_row_idx]
                        source_row_data = [source_row_idx, target_row_idx, "SOURCE"]
                        for col in all_columns:
                            if col in source_data.index:
                                source_row_data.append(source_data[col])
                            else:
                                source_row_data.append("COLUMN MISSING")
                        ws_diff.append(source_row_data)

                        # Highlight differences and missing columns in source row
                        for i, col in enumerate(all_columns):
                            col_idx = i + 4  # +3 for row/target/status, +1 for 1-based
                            if col in missing_cols:
                                # Column exists in source but not target
                                ws_diff.cell(row_num, col_idx).fill = RED_FILL
                                ws_diff.cell(row_num, col_idx).font = Font(bold=True, color="8B0000")
                            elif col in differences:
                                # Value differs
                                ws_diff.cell(row_num, col_idx).fill = YELLOW_FILL
                                ws_diff.cell(row_num, col_idx).font = Font(bold=True)

                        row_num += 1

                        # Build target row with all columns (including missing ones)
                        target_data = target_df.iloc[target_row_idx]
                        target_row_data = [source_row_idx, target_row_idx, "TARGET"]
                        for col in all_columns:
                            if col in target_data.index:
                                target_row_data.append(target_data[col])
                            else:
                                target_row_data.append("COLUMN MISSING")
                        ws_diff.append(target_row_data)

                        # Highlight differences and missing columns in target row
                        for i, col in enumerate(all_columns):
                            col_idx = i + 4
                            if col in extra_cols:
                                # Column exists in target but not source
                                ws_diff.cell(row_num, col_idx).fill = RED_FILL
                                ws_diff.cell(row_num, col_idx).font = Font(bold=True, color="8B0000")
                            elif col in differences:
                                # Value differs
                                ws_diff.cell(row_num, col_idx).fill = YELLOW_FILL
                                ws_diff.cell(row_num, col_idx).font = Font(bold=True)

                        row_num += 1

                        # Add blank row for separation
                        ws_diff.append([])
                        row_num += 1

                    # Auto-size columns
                    for col in ws_diff.columns:
                        max_length = 0
                        column = col[0].column_letter
                        for cell in col:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        ws_diff.column_dimensions[column].width = adjusted_width

                    # Create Perfect Matches sheet if there are rows without differences
                    perfect_matches = match_result['matched_rows'] - match_result['matched_with_differences']
                    if perfect_matches > 0 and not column_structure_differs:
                        ws_perfect = wb.create_sheet(f"{safe_name}_PerfectMatches")

                        # Headers
                        headers = ["Source Row", "Target Row"] + all_columns
                        ws_perfect.append(headers)

                        # Style header row
                        for cell in ws_perfect[1]:
                            cell.fill = HEADER_FILL
                            cell.font = HEADER_FONT
                            cell.alignment = Alignment(horizontal="center", vertical="center")

                        perfect_row_num = 2
                        # Find perfectly matched rows (in position_mapping but not in difference_details)
                        mismatched_pairs = {(d['source_row'], d['target_row']) for d in match_result['difference_details']}

                        for src_idx, tgt_idx in match_result['position_mapping'].items():
                            if (src_idx, tgt_idx) not in mismatched_pairs:
                                # This is a perfect match
                                source_data = source_df.iloc[src_idx]
                                row_data = [src_idx, tgt_idx] + [source_data[col] for col in all_columns]
                                ws_perfect.append(row_data)

                                # Highlight entire row in green
                                for col_idx in range(1, len(headers) + 1):
                                    ws_perfect.cell(perfect_row_num, col_idx).fill = GREEN_FILL

                                perfect_row_num += 1

                        # Auto-size columns
                        for col in ws_perfect.columns:
                            max_length = 0
                            column = col[0].column_letter
                            for cell in col:
                                try:
                                    if len(str(cell.value)) > max_length:
                                        max_length = len(str(cell.value))
                                except:
                                    pass
                            adjusted_width = min(max_length + 2, 50)
                            ws_perfect.column_dimensions[column].width = adjusted_width

                else:
                    print(f"{result['status']} (Match: {result['row_validation']['match_rate_percent']}%)")
            else:
                print(f"{result['status']} (Match: {result['row_validation']['match_rate_percent']}%)")

            # Add missing rows sheet if any
            if result['row_validation']['missing_rows'] > 0:
                ws_missing = wb.create_sheet(f"{safe_name}_Missing")

                missing_details = result['row_validation']['missing_row_details'][:100]
                if missing_details:
                    # Get column names from first row
                    col_names = ["Source Row #"] + list(missing_details[0]['data'].keys())
                    ws_missing.append(col_names)

                    # Style header
                    for cell in ws_missing[1]:
                        cell.fill = RED_FILL
                        cell.font = Font(bold=True)

                    # Add data rows
                    for detail in missing_details:
                        row_data = [detail['row_index']] + list(detail['data'].values())
                        ws_missing.append(row_data)

            # Add extra rows sheet if any
            if result['row_validation']['extra_rows'] > 0:
                ws_extra = wb.create_sheet(f"{safe_name}_Extra")

                extra_details = result['row_validation']['extra_row_details'][:100]
                if extra_details:
                    col_names = ["Target Row #"] + list(extra_details[0]['data'].keys())
                    ws_extra.append(col_names)

                    # Style header
                    for cell in ws_extra[1]:
                        cell.fill = GREEN_FILL
                        cell.font = Font(bold=True)

                    for detail in extra_details:
                        row_data = [detail['row_index']] + list(detail['data'].values())
                        ws_extra.append(row_data)

        except Exception as e:
            print(f"ERROR: {str(e)[:100]}")
            ws_error = wb.create_sheet(f"{sheet_name[:28]}_Error")
            ws_error.append(["Error", str(e)])

    # Save workbook
    wb.save(report_name)

    print("\n" + "="*100)
    print("REPORT GENERATED SUCCESSFULLY")
    print("="*100)
    print(f"\nFile: {report_name}")
    print(f"Location: {Path.cwd()}")
    print("\nReport Features:")
    print("  - Summary for each sheet")
    print("  - Data Mismatches with YELLOW highlighting for different values")
    print("  - Side-by-side SOURCE vs TARGET comparison")
    print("  - Row numbers for easy reference")
    print("  - Missing rows (red header)")
    print("  - Extra rows (green header)")
    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_with_highlights.py <source_file> <target_file> <output_name> [key_columns]")
        print("\nExamples:")
        print("  python validate_with_highlights.py source.xlsx target.xlsx report")
        print("  python validate_with_highlights.py source.xlsx target.xlsx report \"Chassis ID\"")
        print("  python validate_with_highlights.py source.xlsx target.xlsx report \"id,employee_id\"")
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
