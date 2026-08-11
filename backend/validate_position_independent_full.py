"""
Position-Independent Excel Validation with Full Report Generation

This replaces validate_row_by_row_smart.py as the default validator.
Uses content-based row matching instead of position-based comparison.

Usage: python validate_position_independent_full.py <source> <target> <output>
"""

import sys
import os
import pandas as pd
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter

# Fix Windows console encoding issues
if sys.platform == 'win32':
    # Set UTF-8 encoding for Windows console
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
    if sys.stderr.encoding != 'utf-8':
        sys.stderr.reconfigure(encoding='utf-8')
    # Set console code page to UTF-8
    os.system('chcp 65001 > nul 2>&1')

# Import the position-independent validator
sys.path.insert(0, str(Path(__file__).parent))
from app.validators.position_independent_validator import validate_dataframes_unordered


# Excel styling
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")


def safe_print(text):
    """Print text safely, handling encoding errors"""
    import builtins
    try:
        builtins.print(text)
    except (UnicodeEncodeError, LookupError):
        # Fallback: remove non-ASCII characters
        safe_text = str(text).encode('ascii', 'replace').decode('ascii')
        builtins.print(safe_text)


def generate_report(source_file: str, target_file: str, output_name: str,
                   category: str = '', dev_cycle: str = '', developer: str = '',
                   qa: str = '', business_user: str = ''):
    """Generate position-independent validation report"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    safe_print("="*100)
    safe_print("POSITION-INDEPENDENT VALIDATION (Content-Based Row Matching)")
    safe_print("="*100)
    safe_print(f"Source: {Path(source_file).name}")
    safe_print(f"Target: {Path(target_file).name}")
    safe_print(f"Report: {report_name}")
    safe_print("")

    # Load workbooks
    xl_source = pd.ExcelFile(source_file)
    xl_target = pd.ExcelFile(target_file)

    common_sheets = set(xl_source.sheet_names) & set(xl_target.sheet_names)
    safe_print(f"Validating: {len(common_sheets)} common sheets\n")

    # Create Excel report
    wb = Workbook()
    wb.remove(wb.active)

    # OVERVIEW sheet
    ws = wb.create_sheet("OVERVIEW")
    ws.append(["POSITION-INDEPENDENT VALIDATION REPORT"])
    ws.merge_cells('A1:H1')
    ws['A1'].font = Font(bold=True, size=16)
    ws['A1'].alignment = Alignment(horizontal="center")
    ws.append([])

    # Metadata
    if any([category, dev_cycle, developer, qa, business_user]):
        ws.append(["VALIDATION METADATA"])
        ws.merge_cells(f'A{ws.max_row}:D{ws.max_row}')
        ws.cell(ws.max_row, 1).font = Font(bold=True, size=12)
        ws.cell(ws.max_row, 1).fill = HEADER_FILL
        ws.cell(ws.max_row, 1).font = Font(bold=True, size=12, color="FFFFFF")
        ws.append([])

        if category:
            ws.append(["Category:", category])
        if dev_cycle:
            ws.append(["Dev Cycle:", dev_cycle])
        if developer:
            ws.append(["Developer:", developer])
        if qa:
            ws.append(["QA:", qa])
        if business_user:
            ws.append(["Business User:", business_user])
        ws.append([])

    ws.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws.append(["Source File", Path(source_file).name])
    ws.append(["Target File", Path(target_file).name])
    ws.append(["Validation Mode", "Position-Independent (Content-Based)"])
    ws.append(["Total Sheets", len(common_sheets)])
    ws.append([])

    # ROW COMPARISON SUMMARY header (for parser compatibility)
    ws.append(["ROW COMPARISON SUMMARY"])
    ws.merge_cells(f'A{ws.max_row}:H{ws.max_row}')
    ws.cell(ws.max_row, 1).font = Font(bold=True, size=12)
    ws.cell(ws.max_row, 1).fill = HEADER_FILL
    ws.cell(ws.max_row, 1).font = Font(bold=True, size=12, color="FFFFFF")

    # Summary header - matching old format for parser
    ws.append(["Sheet Name", "Source Rows", "Target Rows", "Compared", "Identical", "Different", "Missing", "Extra"])
    for cell in ws[ws.max_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    ws.column_dimensions['A'].width = 30
    for col in ['B', 'C', 'D', 'E', 'F', 'G', 'H']:
        ws.column_dimensions[col].width = 12

    # Validate each sheet
    results = []

    for i, sheet_name in enumerate(sorted(common_sheets), 1):
        safe_print(f"[{i}/{len(common_sheets)}] Validating: {sheet_name}")

        try:
            # Load sheets
            df_source = pd.read_excel(source_file, sheet_name=sheet_name)
            df_target = pd.read_excel(target_file, sheet_name=sheet_name)

            # Remove blank rows
            df_source = df_source.dropna(how='all').reset_index(drop=True)
            df_target = df_target.dropna(how='all').reset_index(drop=True)

            safe_print(f"  Source: {len(df_source)} rows")
            safe_print(f"  Target: {len(df_target)} rows")

            # Position-independent validation
            result = validate_dataframes_unordered(df_source, df_target)

            status = "PASS" if result.status == "PASS" else "FAIL"

            safe_print(f"  Status: {status}")
            safe_print(f"  Matched: {result.matched_rows}, Missing: {result.missing_rows}, Extra: {result.extra_rows}")
            if result.duplicate_mismatches > 0:
                safe_print(f"  Duplicate count mismatches: {result.duplicate_mismatches}")

            results.append({
                'sheet': sheet_name,
                'source': len(df_source),
                'target': len(df_target),
                'matched': result.matched_rows,
                'missing': result.missing_rows,
                'extra': result.extra_rows,
                'duplicates': result.duplicate_mismatches,
                'status': status
            })

            # Calculate totals for compatibility with old parser format
            total_compared = len(df_source)  # All source rows are compared
            identical = result.matched_rows
            different = result.missing_rows + result.extra_rows + result.duplicate_mismatches

            # Determine status
            status = "PASS" if result.status == "PASS" else "FAIL"

            # Add to overview (matching old format: Sheet, Source, Target, Compared, Identical, Different, Missing, Extra)
            ws.append([
                sheet_name,
                len(df_source),
                len(df_target),
                total_compared,
                identical,
                different,
                result.missing_rows,
                result.extra_rows
            ])

            # Add visual indicators for dashboard
            last_row = ws.max_row

            # Color code the "Different" column (column 6) if there are differences
            diff_cell = ws.cell(last_row, 6)
            if different > 0:
                diff_cell.fill = YELLOW_FILL
                diff_cell.font = Font(bold=True, color="9C5700")

            # Color code "Missing" column (column 7) if there are missing rows
            missing_cell = ws.cell(last_row, 7)
            if result.missing_rows > 0:
                missing_cell.fill = RED_FILL
                missing_cell.font = Font(bold=True, color="9C0006")

            # Color code "Extra" column (column 8) if there are extra rows
            extra_cell = ws.cell(last_row, 8)
            if result.extra_rows > 0:
                extra_cell.fill = YELLOW_FILL
                extra_cell.font = Font(bold=True, color="9C5700")

            # Create detail sheets if there are issues
            if result.missing_rows > 0 and result.missing_row_details:
                _create_missing_sheet(wb, sheet_name, result.missing_row_details)

            if result.extra_rows > 0 and result.extra_row_details:
                _create_extra_sheet(wb, sheet_name, result.extra_row_details)

            if result.duplicate_mismatches > 0 and result.duplicate_mismatch_details:
                _create_duplicate_sheet(wb, sheet_name, result.duplicate_mismatch_details)

            # Create side-by-side comparison sheet with highlighting for ALL rows
            _create_comparison_sheet(wb, sheet_name, df_source, df_target, result)

        except Exception as e:
            safe_print(f"  ERROR: {str(e)}")
            ws.append([sheet_name, 0, 0, 0, 0, 0, 0, "ERROR"])

    # Save report
    wb.save(report_name)

    safe_print(f"\n{'='*100}")
    safe_print("REPORT GENERATED SUCCESSFULLY")
    safe_print(f"{'='*100}")
    safe_print(f"File: {report_name}")
    safe_print(f"Location: {Path.cwd()}")

    # Print summary
    total_src = sum(r['source'] for r in results)
    total_tgt = sum(r['target'] for r in results)
    total_matched = sum(r['matched'] for r in results)
    total_missing = sum(r['missing'] for r in results)
    total_extra = sum(r['extra'] for r in results)

    safe_print(f"\nEXECUTIVE SUMMARY:")
    safe_print(f"  Total Source Rows: {total_src:,}")
    safe_print(f"  Total Target Rows: {total_tgt:,}")
    safe_print(f"  Matched Rows: {total_matched:,}")
    safe_print(f"  Missing Rows: {total_missing:,}")
    safe_print(f"  Extra Rows: {total_extra:,}")

    if total_missing == 0 and total_extra == 0:
        safe_print(f"\n  [OK] ALL DATA MATCHES (order may differ)")
    else:
        safe_print(f"\n  [FAIL] Data discrepancies found")


def _create_missing_sheet(wb, sheet_name, missing_rows):
    """Create sheet for missing rows"""
    safe_name = sheet_name[:20] + "_Missing"
    ws = wb.create_sheet(safe_name)

    ws.append([f"MISSING ROWS - {sheet_name}"])
    ws.merge_cells('A1:F1')
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].fill = RED_FILL
    ws.append([])
    ws.append([f"Rows in source but NOT in target: {len(missing_rows)}"])
    ws.append([])

    if missing_rows:
        headers = list(missing_rows[0].keys())
        ws.append(headers)
        for cell in ws[ws.max_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        for row_dict in missing_rows[:100]:  # Limit to first 100
            ws.append([row_dict.get(col, '') for col in headers])


def _create_extra_sheet(wb, sheet_name, extra_rows):
    """Create sheet for extra rows"""
    safe_name = sheet_name[:20] + "_Extra"
    ws = wb.create_sheet(safe_name)

    ws.append([f"EXTRA ROWS - {sheet_name}"])
    ws.merge_cells('A1:F1')
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].fill = YELLOW_FILL
    ws.append([])
    ws.append([f"Rows in target but NOT in source: {len(extra_rows)}"])
    ws.append([])

    if extra_rows:
        headers = list(extra_rows[0].keys())
        ws.append(headers)
        for cell in ws[ws.max_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        for row_dict in extra_rows[:100]:
            ws.append([row_dict.get(col, '') for col in headers])


def _create_duplicate_sheet(wb, sheet_name, dup_details):
    """Create sheet for duplicate count mismatches"""
    safe_name = sheet_name[:20] + "_Duplicates"
    ws = wb.create_sheet(safe_name)

    ws.append([f"DUPLICATE COUNT MISMATCHES - {sheet_name}"])
    ws.merge_cells('A1:G1')
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].fill = YELLOW_FILL
    ws.append([])
    ws.append(["Row exists in both files but appears different number of times"])
    ws.append([])

    if dup_details:
        headers = list(dup_details[0]['row_content'].keys()) + ['Source Count', 'Target Count']
        ws.append(headers)
        for cell in ws[ws.max_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        for detail in dup_details[:100]:
            row_data = list(detail['row_content'].values())
            row_data.append(detail['source_count'])
            row_data.append(detail['target_count'])
            ws.append(row_data)


def _create_comparison_sheet(wb, sheet_name, df_source, df_target, result):
    """Create side-by-side comparison sheet with highlighting"""
    safe_name = sheet_name[:20] + "_Cmp"
    ws = wb.create_sheet(safe_name)

    ws.append([f"COMPARISON - {sheet_name}"])
    ws.merge_cells('A1:K1')
    ws['A1'].font = Font(bold=True, size=14)
    ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    ws['A1'].font = Font(bold=True, size=14, color="FFFFFF")
    ws.append([])

    # Get columns
    columns = list(df_source.columns)

    # Create header
    header_row = ['Row', 'Type'] + columns
    ws.append(header_row)
    for cell in ws[ws.max_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    # Create lookup for fast matching
    import hashlib
    def get_row_sig(row):
        vals = '|'.join(str(v).lower().strip() if pd.notna(v) else '' for v in row.values)
        return hashlib.md5(vals.encode()).hexdigest()

    source_rows = {get_row_sig(row): (idx, row) for idx, row in df_source.iterrows()}
    target_rows = {get_row_sig(row): (idx, row) for idx, row in df_target.iterrows()}

    # Track which rows we've already shown
    shown_signatures = set()
    row_num = 0

    # Show missing rows (in source but NOT in target)
    if result.missing_row_details:
        for missing_row in result.missing_row_details[:20]:  # Limit to first 20
            row_num += 1
            # Source row (missing in target)
            ws.append([row_num, 'SOURCE (Missing)'] + [missing_row.get(col, '') for col in columns])
            for cell in ws[ws.max_row][2:]:  # Skip Row# and Type columns
                cell.fill = RED_FILL

    # Show extra rows (in target but NOT in source)
    if result.extra_row_details:
        for extra_row in result.extra_row_details[:20]:  # Limit to first 20
            row_num += 1
            # Target row (extra in target)
            ws.append([row_num, 'TARGET (Extra)'] + [extra_row.get(col, '') for col in columns])
            for cell in ws[ws.max_row][2:]:
                cell.fill = YELLOW_FILL

    # Show duplicate mismatches (same content, different counts)
    if result.duplicate_mismatch_details:
        for dup_detail in result.duplicate_mismatch_details[:20]:
            row_num += 1
            row_content = dup_detail['row_content']
            src_count = dup_detail['source_count']
            tgt_count = dup_detail['target_count']

            ws.append([row_num, f'SOURCE ({src_count}x)'] + [row_content.get(col, '') for col in columns])
            for cell in ws[ws.max_row][2:]:
                cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

            row_num += 1
            ws.append([row_num, f'TARGET ({tgt_count}x)'] + [row_content.get(col, '') for col in columns])
            for cell in ws[ws.max_row][2:]:
                cell.fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")

    # Auto-size columns
    for col_idx, col in enumerate(['A', 'B'] + [get_column_letter(i) for i in range(3, len(columns) + 3)], 1):
        ws.column_dimensions[col].width = 15


def validate_smart(source: str, target: str, output: str,
                   category: str = '', dev_cycle: str = '', developer: str = '',
                   qa: str = '', business_user: str = ''):
    """Main entry point matching validate_row_by_row_smart.py signature"""
    generate_report(source, target, output, category, dev_cycle, developer, qa, business_user)


if __name__ == '__main__':
    if len(sys.argv) < 4:
        safe_print("Usage: python validate_position_independent_full.py <source> <target> <output>")
        sys.exit(1)

    validate_smart(sys.argv[1], sys.argv[2], sys.argv[3])
