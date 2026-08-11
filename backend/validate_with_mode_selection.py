"""
Unified Validation Script with Mode Selection

Supports:
1. Position-Based Comparison (row 1 vs row 1)
2. Position-Independent Comparison (content-based, order-agnostic)

Usage:
    python validate_with_mode_selection.py <source> <target> <output> --mode <position|unordered>
"""

import sys
import argparse
import pandas as pd
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.validators.position_independent_validator import PositionIndependentValidator, RowValidationResult


# Excel styling
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")


def create_report(result: RowValidationResult,
                  source_file: str,
                  target_file: str,
                  output_name: str,
                  mode: str):
    """Generate Excel report for validation results"""

    wb = Workbook()
    wb.remove(wb.active)

    # =========================================================================
    # SUMMARY SHEET
    # =========================================================================
    ws = wb.create_sheet("SUMMARY")

    # Title
    ws.append(["DATA VALIDATION REPORT"])
    ws.merge_cells('A1:D1')
    ws['A1'].font = Font(bold=True, size=16)
    ws['A1'].alignment = Alignment(horizontal="center")
    ws.append([])

    # Metadata
    ws.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws.append(["Source File", Path(source_file).name])
    ws.append(["Target File", Path(target_file).name])
    ws.append(["Validation Mode", result.validation_type])
    ws.append([])

    # Summary Section
    ws.append(["VALIDATION SUMMARY"])
    ws.merge_cells(f'A{ws.max_row}:D{ws.max_row}')
    ws.cell(ws.max_row, 1).font = Font(bold=True, size=14, color="FFFFFF")
    ws.cell(ws.max_row, 1).fill = HEADER_FILL
    ws.cell(ws.max_row, 1).alignment = Alignment(horizontal="center")
    ws.append([])

    # Metrics
    ws.append(["Metric", "Value", "", ""])
    ws.cell(ws.max_row, 1).fill = HEADER_FILL
    ws.cell(ws.max_row, 1).font = HEADER_FONT
    ws.cell(ws.max_row, 2).fill = HEADER_FILL
    ws.cell(ws.max_row, 2).font = HEADER_FONT

    metrics = [
        ("Source Records", result.source_records),
        ("Target Records", result.target_records),
        ("Matched Rows", result.matched_rows),
        ("Missing Rows", result.missing_rows),
        ("Extra Rows", result.extra_rows),
        ("Duplicate Mismatches", result.duplicate_mismatches),
        ("Execution Time", f"{result.execution_time_seconds:.2f}s"),
        ("Status", result.status)
    ]

    for metric, value in metrics:
        ws.append([metric, value, "", ""])
        ws.cell(ws.max_row, 1).font = Font(bold=True)

        # Color code status
        if metric == "Status":
            if result.status == "PASS":
                ws.cell(ws.max_row, 2).fill = GREEN_FILL
                ws.cell(ws.max_row, 2).font = Font(bold=True, color="006100")
            else:
                ws.cell(ws.max_row, 2).fill = RED_FILL
                ws.cell(ws.max_row, 2).font = Font(bold=True, color="9C0006")

    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 20

    # =========================================================================
    # MISSING ROWS SHEET
    # =========================================================================
    if result.missing_row_details:
        ws_missing = wb.create_sheet("MISSING_IN_TARGET")

        ws_missing.append([f"MISSING ROWS (In Source but NOT in Target)"])
        ws_missing.merge_cells('A1:G1')
        ws_missing['A1'].font = Font(bold=True, size=14)
        ws_missing['A1'].alignment = Alignment(horizontal="center")
        ws_missing['A1'].fill = RED_FILL
        ws_missing.append([])

        ws_missing.append([f"Total Missing: {result.missing_rows}"])
        ws_missing.append([f"Showing: First {len(result.missing_row_details)} rows"])
        ws_missing.append([])

        # Add header
        if result.missing_row_details:
            headers = list(result.missing_row_details[0].keys())
            ws_missing.append(headers)
            for cell in ws_missing[ws_missing.max_row]:
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT

            # Add data
            for row_dict in result.missing_row_details:
                ws_missing.append([row_dict.get(col, '') for col in headers])

            # Auto-size columns
            for col_idx in range(1, len(headers) + 1):
                ws_missing.column_dimensions[get_column_letter(col_idx)].width = 15

    # =========================================================================
    # EXTRA ROWS SHEET
    # =========================================================================
    if result.extra_row_details:
        ws_extra = wb.create_sheet("EXTRA_IN_TARGET")

        ws_extra.append([f"EXTRA ROWS (In Target but NOT in Source)"])
        ws_extra.merge_cells('A1:G1')
        ws_extra['A1'].font = Font(bold=True, size=14)
        ws_extra['A1'].alignment = Alignment(horizontal="center")
        ws_extra['A1'].fill = YELLOW_FILL
        ws_extra.append([])

        ws_extra.append([f"Total Extra: {result.extra_rows}"])
        ws_extra.append([f"Showing: First {len(result.extra_row_details)} rows"])
        ws_extra.append([])

        # Add header
        if result.extra_row_details:
            headers = list(result.extra_row_details[0].keys())
            ws_extra.append(headers)
            for cell in ws_extra[ws_extra.max_row]:
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT

            # Add data
            for row_dict in result.extra_row_details:
                ws_extra.append([row_dict.get(col, '') for col in headers])

            # Auto-size columns
            for col_idx in range(1, len(headers) + 1):
                ws_extra.column_dimensions[get_column_letter(col_idx)].width = 15

    # =========================================================================
    # DUPLICATE MISMATCHES SHEET
    # =========================================================================
    if result.duplicate_mismatch_details:
        ws_dup = wb.create_sheet("DUPLICATE_MISMATCHES")

        ws_dup.append([f"DUPLICATE COUNT MISMATCHES"])
        ws_dup.merge_cells('A1:G1')
        ws_dup['A1'].font = Font(bold=True, size=14)
        ws_dup['A1'].alignment = Alignment(horizontal="center")
        ws_dup['A1'].fill = YELLOW_FILL
        ws_dup.append([])

        ws_dup.append([f"Rows exist in both files but with different occurrence counts"])
        ws_dup.append([f"Total Mismatches: {result.duplicate_mismatches}"])
        ws_dup.append([])

        # Headers
        first_row = result.duplicate_mismatch_details[0]['row_content']
        col_headers = list(first_row.keys()) + ['Source Count', 'Target Count']
        ws_dup.append(col_headers)
        for cell in ws_dup[ws_dup.max_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Data
        for detail in result.duplicate_mismatch_details:
            row_data = list(detail['row_content'].values())
            row_data.append(detail['source_count'])
            row_data.append(detail['target_count'])
            ws_dup.append(row_data)

        # Auto-size
        for col_idx in range(1, len(col_headers) + 1):
            ws_dup.column_dimensions[get_column_letter(col_idx)].width = 15

    # Save report
    report_path = f"{output_name}_validation_report.xlsx"
    wb.save(report_path)

    print(f"\n{'='*80}")
    print(f"Report saved: {report_path}")
    print(f"{'='*80}")

    return report_path


def main():
    parser = argparse.ArgumentParser(
        description='Data Validation with Mode Selection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Position-independent (unordered) comparison
  python validate_with_mode_selection.py source.xlsx target.xlsx output --mode unordered

  # Position-based (ordered) comparison
  python validate_with_mode_selection.py source.xlsx target.xlsx output --mode position

Validation Modes:
  unordered - Compare row content, ignore order (default)
  position  - Compare row-by-row at same positions
        """
    )

    parser.add_argument('source', help='Source file (Excel/CSV)')
    parser.add_argument('target', help='Target file (Excel/CSV)')
    parser.add_argument('output', help='Output report name (without extension)')
    parser.add_argument('--mode', choices=['unordered', 'position'],
                       default='unordered',
                       help='Validation mode (default: unordered)')
    parser.add_argument('--case-sensitive', action='store_true',
                       help='Case-sensitive string comparison')
    parser.add_argument('--columns', nargs='+',
                       help='Specific columns to compare (default: all common columns)')

    args = parser.parse_args()

    print("="*80)
    print("DATA VALIDATION FRAMEWORK")
    print("="*80)
    print(f"Source: {Path(args.source).name}")
    print(f"Target: {Path(args.target).name}")
    print(f"Mode: {args.mode.upper()}")
    print("="*80)

    # Load files
    print("\nLoading files...")
    if args.source.endswith('.csv'):
        source_df = pd.read_csv(args.source)
    else:
        source_df = pd.read_excel(args.source)

    if args.target.endswith('.csv'):
        target_df = pd.read_csv(args.target)
    else:
        target_df = pd.read_excel(args.target)

    print(f"Source: {len(source_df)} rows, {len(source_df.columns)} columns")
    print(f"Target: {len(target_df)} rows, {len(target_df.columns)} columns")

    # Perform validation based on mode
    if args.mode == 'unordered':
        print("\nPerforming POSITION-INDEPENDENT validation...")
        validator = PositionIndependentValidator(case_sensitive=args.case_sensitive)
        result = validator.validate(source_df, target_df, columns=args.columns)

        # Generate report
        create_report(result, args.source, args.target, args.output, args.mode)

        # Print summary
        print(f"\nVALIDATION RESULT: {result.status}")
        print(f"  Matched Rows: {result.matched_rows}")
        print(f"  Missing Rows: {result.missing_rows}")
        print(f"  Extra Rows: {result.extra_rows}")
        print(f"  Duplicate Mismatches: {result.duplicate_mismatches}")

    else:  # position mode
        print("\nPosition-based validation not implemented in this script.")
        print("Use validate_row_by_row_smart.py for position-based validation.")
        sys.exit(1)


if __name__ == '__main__':
    main()
