"""
PDF Validation - Compare Source and Target PDF Reports
Extracts tables from PDFs and validates like Excel files

Requirements:
  pip install pdfplumber pandas openpyxl

Usage:
  python validate_pdf_reports.py <source.pdf> <target.pdf> <output_name>

Example:
  python validate_pdf_reports.py "BOBJ_Report.pdf" "PBI_Report.pdf" "Report_Comparison"
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def extract_tables_from_pdf(pdf_path):
    """
    Extract all tables from a PDF file

    Returns:
        dict: {page_num: [table1_df, table2_df, ...]}
    """
    print(f'\nExtracting tables from: {Path(pdf_path).name}')

    tables_by_page = {}

    with pdfplumber.open(pdf_path) as pdf:
        print(f'  Total pages: {len(pdf.pages)}')

        for page_num, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()

            if tables:
                print(f'  Page {page_num}: Found {len(tables)} table(s)')
                page_dfs = []

                for table_idx, table in enumerate(tables):
                    if table and len(table) > 0:
                        # Convert to DataFrame
                        # First row is header
                        if len(table) > 1:
                            headers = table[0]
                            data = table[1:]

                            # Clean headers
                            headers = [str(h).strip() if h else f'Column_{i}' for i, h in enumerate(headers)]

                            df = pd.DataFrame(data, columns=headers)

                            # Clean data
                            df = df.applymap(lambda x: str(x).strip() if x else '')

                            page_dfs.append(df)
                            print(f'    Table {table_idx + 1}: {len(df)} rows x {len(df.columns)} columns')

                if page_dfs:
                    tables_by_page[page_num] = page_dfs

    total_tables = sum(len(tables) for tables in tables_by_page.values())
    print(f'\n  Total tables extracted: {total_tables}')

    return tables_by_page


def compare_dataframes(source_df, target_df, table_name):
    """
    Compare two DataFrames and return comparison results

    Returns:
        dict: Comparison results with differences
    """
    result = {
        'table_name': table_name,
        'source_shape': source_df.shape,
        'target_shape': target_df.shape,
        'column_matches': [],
        'column_differences': [],
        'missing_columns': [],
        'extra_columns': [],
        'row_differences': [],
        'identical_rows': 0,
        'different_rows': 0,
        'match_percentage': 0.0
    }

    # Column comparison
    source_cols = set(source_df.columns)
    target_cols = set(target_df.columns)

    common_cols = source_cols & target_cols
    result['missing_columns'] = list(source_cols - target_cols)
    result['extra_columns'] = list(target_cols - source_cols)
    result['column_matches'] = list(common_cols)

    # Row comparison (only for common columns)
    if common_cols:
        common_cols_list = list(common_cols)
        min_rows = min(len(source_df), len(target_df))

        for idx in range(min_rows):
            source_row = source_df[common_cols_list].iloc[idx]
            target_row = target_df[common_cols_list].iloc[idx]

            # Compare values
            differences = {}
            for col in common_cols_list:
                source_val = str(source_row[col]).strip()
                target_val = str(target_row[col]).strip()

                if source_val != target_val:
                    differences[col] = {
                        'source': source_val,
                        'target': target_val
                    }

            if differences:
                result['different_rows'] += 1
                result['row_differences'].append({
                    'row_num': idx,
                    'differences': differences
                })
            else:
                result['identical_rows'] += 1

        # Calculate match percentage
        total_rows = min_rows
        if total_rows > 0:
            result['match_percentage'] = (result['identical_rows'] / total_rows) * 100

    return result


def create_comparison_report(source_tables, target_tables, output_name):
    """
    Create Excel report comparing PDF tables

    Returns:
        str: Output file path
    """
    print(f'\nCreating comparison report: {output_name}')

    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet

    # Colors
    HEADER_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    HEADER_FONT = Font(color='FFFFFF', bold=True)
    YELLOW_FILL = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
    RED_FILL = PatternFill(start_color='FFB6C1', end_color='FFB6C1', fill_type='solid')
    GREEN_FILL = PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')
    BORDER = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Create OVERVIEW sheet
    ws_overview = wb.create_sheet("OVERVIEW")

    ws_overview.append(["PDF VALIDATION REPORT"])
    ws_overview.merge_cells('A1:F1')
    ws_overview['A1'].font = Font(bold=True, size=16)
    ws_overview['A1'].alignment = Alignment(horizontal='center')

    ws_overview.append([])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append([])

    # Summary table
    ws_overview.append(["TABLE SUMMARY"])
    ws_overview['A5'].font = Font(bold=True, size=14)

    ws_overview.append([])
    headers = ["Page", "Table", "Source Rows", "Target Rows", "Common Cols", "Missing Cols", "Match %", "Status"]
    ws_overview.append(headers)

    header_row = ws_overview.max_row
    for cell in ws_overview[header_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.border = BORDER

    all_comparisons = []

    # Compare all tables
    for page_num in sorted(set(source_tables.keys()) | set(target_tables.keys())):
        source_page_tables = source_tables.get(page_num, [])
        target_page_tables = target_tables.get(page_num, [])

        max_tables = max(len(source_page_tables), len(target_page_tables))

        for table_idx in range(max_tables):
            source_df = source_page_tables[table_idx] if table_idx < len(source_page_tables) else pd.DataFrame()
            target_df = target_page_tables[table_idx] if table_idx < len(target_page_tables) else pd.DataFrame()

            table_name = f"Page{page_num}_Table{table_idx + 1}"

            comparison = compare_dataframes(source_df, target_df, table_name)
            all_comparisons.append(comparison)

            # Add to summary
            status = "MATCH" if comparison['match_percentage'] == 100.0 else "DIFFERENT"

            row_data = [
                page_num,
                table_idx + 1,
                comparison['source_shape'][0],
                comparison['target_shape'][0],
                len(comparison['column_matches']),
                len(comparison['missing_columns']),
                f"{comparison['match_percentage']:.1f}%",
                status
            ]

            ws_overview.append(row_data)
            row_num = ws_overview.max_row

            # Color status
            if status == "MATCH":
                ws_overview.cell(row_num, 8).fill = GREEN_FILL
            else:
                ws_overview.cell(row_num, 8).fill = RED_FILL

            # Borders
            for col in range(1, 9):
                ws_overview.cell(row_num, col).border = BORDER

    # Column widths
    ws_overview.column_dimensions['A'].width = 8
    ws_overview.column_dimensions['B'].width = 8
    ws_overview.column_dimensions['C'].width = 12
    ws_overview.column_dimensions['D'].width = 12
    ws_overview.column_dimensions['E'].width = 12
    ws_overview.column_dimensions['F'].width = 13
    ws_overview.column_dimensions['G'].width = 10
    ws_overview.column_dimensions['H'].width = 12

    # Create detail sheets for each comparison
    for comparison in all_comparisons:
        sheet_name = comparison['table_name'][:31]  # Excel limit
        ws = wb.create_sheet(sheet_name)

        ws.append([f"COMPARISON: {comparison['table_name']}"])
        ws.merge_cells('A1:F1')
        ws['A1'].font = Font(bold=True, size=14)

        ws.append([])
        ws.append(["Metric", "Value"])
        ws['A3'].fill = HEADER_FILL
        ws['A3'].font = HEADER_FONT
        ws['B3'].fill = HEADER_FILL
        ws['B3'].font = HEADER_FONT

        ws.append(["Source Rows", comparison['source_shape'][0]])
        ws.append(["Target Rows", comparison['target_shape'][0]])
        ws.append(["Identical Rows", comparison['identical_rows']])
        ws.append(["Different Rows", comparison['different_rows']])
        ws.append(["Match Percentage", f"{comparison['match_percentage']:.2f}%"])

        ws.append([])
        ws.append(["Column Analysis", ""])
        ws['A9'].font = Font(bold=True)

        ws.append(["Common Columns", len(comparison['column_matches'])])
        ws.append(["Missing Columns", len(comparison['missing_columns'])])
        ws.append(["Extra Columns", len(comparison['extra_columns'])])

        if comparison['missing_columns']:
            ws.append([])
            ws.append(["Missing Columns:", ', '.join(comparison['missing_columns'])])
            ws['B13'].fill = RED_FILL

        if comparison['extra_columns']:
            ws.append([])
            ws.append(["Extra Columns:", ', '.join(comparison['extra_columns'])])
            ws['B15'].fill = YELLOW_FILL

        # Row differences
        if comparison['row_differences']:
            ws.append([])
            ws.append([])
            ws.append(["ROW DIFFERENCES"])
            ws['A18'].font = Font(bold=True, size=12)

            ws.append([])
            ws.append(["Row", "Column", "Source Value", "Target Value"])
            for cell in ws[20]:
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT

            for diff in comparison['row_differences'][:100]:  # Limit to first 100
                row_num = diff['row_num']
                for col, values in diff['differences'].items():
                    ws.append([
                        row_num + 1,
                        col,
                        values['source'],
                        values['target']
                    ])
                    ws.cell(ws.max_row, 3).fill = YELLOW_FILL
                    ws.cell(ws.max_row, 4).fill = YELLOW_FILL

        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 60
        ws.column_dimensions['C'].width = 30
        ws.column_dimensions['D'].width = 30

    # Save report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"{output_name}_PDF_Validation_{timestamp}.xlsx"
    wb.save(output_file)

    print(f'\n[OK] Report saved: {output_file}')

    return output_file


def validate_pdfs(source_pdf, target_pdf, output_name):
    """
    Main validation function for PDF comparison
    """
    print("="*100)
    print("PDF VALIDATION - COMPARE SOURCE AND TARGET REPORTS")
    print("="*100)

    # Check files exist
    if not Path(source_pdf).exists():
        print(f'\n[ERROR] Source file not found: {source_pdf}')
        return None

    if not Path(target_pdf).exists():
        print(f'\n[ERROR] Target file not found: {target_pdf}')
        return None

    print(f'\nSource: {Path(source_pdf).name}')
    print(f'Target: {Path(target_pdf).name}')

    # Extract tables
    source_tables = extract_tables_from_pdf(source_pdf)
    target_tables = extract_tables_from_pdf(target_pdf)

    if not source_tables:
        print('\n[WARNING] No tables found in source PDF')

    if not target_tables:
        print('\n[WARNING] No tables found in target PDF')

    # Create comparison report
    output_file = create_comparison_report(source_tables, target_tables, output_name)

    print("\n" + "="*100)
    print("VALIDATION COMPLETE")
    print("="*100)
    print(f'\nReport: {output_file}')
    print(f'Location: {Path.cwd()}')

    return output_file


def main():
    if len(sys.argv) < 4:
        print("\nUsage:")
        print("  python validate_pdf_reports.py <source.pdf> <target.pdf> <output_name>")
        print("\nExample:")
        print("  python validate_pdf_reports.py \"BOBJ_Report.pdf\" \"PBI_Report.pdf\" \"Report_Comparison\"")
        sys.exit(1)

    source_pdf = sys.argv[1]
    target_pdf = sys.argv[2]
    output_name = sys.argv[3]

    validate_pdfs(source_pdf, target_pdf, output_name)


if __name__ == "__main__":
    main()
