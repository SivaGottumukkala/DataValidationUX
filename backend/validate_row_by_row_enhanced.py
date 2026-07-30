"""
Row-by-Row Validation with Enhanced Column Summary
Compares row 0 to row 0, row 1 to row 1, etc. (not by ID matching)
Includes detailed missing column summary in OVERVIEW
Usage: python validate_row_by_row_enhanced.py <source_file> <target_file> <output_name>
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# Import from the main validation script
import validate_row_by_row as vrb

def validate_row_by_row_enhanced(source_file: str, target_file: str, output_name: str):
    """
    Create row-by-row validation report with enhanced column summary
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    print("\n" + "="*100)
    print("ROW-BY-ROW VALIDATION WITH ENHANCED COLUMN SUMMARY")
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
    ws_overview.merge_cells('A1:H1')
    ws_overview['A1'].font = Font(bold=True, size=16)
    ws_overview['A1'].alignment = Alignment(horizontal="center")
    ws_overview.append([])
    ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_overview.append(["Source File", Path(source_file).name])
    ws_overview.append(["Target File", Path(target_file).name])
    ws_overview.append(["Comparison Mode", "Row-by-Row (Position-based)"])
    ws_overview.append(["Total Sheets", len(common_sheets)])
    ws_overview.append([])

    # Row comparison summary
    ws_overview.append(["ROW COMPARISON SUMMARY"])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="0000FF")
    ws_overview.append(["Sheet Name", "Source Rows", "Target Rows", "Compared", "Identical", "Different Data", "Missing", "Extra"])

    # Header row
    header_row = ws_overview.max_row
    for cell in ws_overview[header_row]:
        cell.fill = vrb.HEADER_FILL
        cell.font = vrb.HEADER_FONT

    ws_overview.column_dimensions['A'].width = 30
    for col in ['B', 'C', 'D', 'E', 'F', 'G', 'H']:
        ws_overview.column_dimensions[col].width = 12

    overview_results = []
    column_analysis = []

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

            print(f"  Source: {len(source_df)} rows, {len(source_df.columns)} columns")
            print(f"  Target: {len(target_df)} rows, {len(target_df.columns)} columns")

            # Compare row-by-row
            result = vrb.compare_row_by_row(source_df, target_df)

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

            # Store column analysis
            column_analysis.append({
                "sheet": sheet_name,
                "source_cols": len(source_df.columns),
                "target_cols": len(target_df.columns),
                "common_cols": len(result['common_columns']),
                "source_only": result['source_only_columns'],
                "target_only": result['target_only_columns']
            })

            # Create sheets for this data
            base_name = vrb.safe_sheet_name(sheet_name, "", 20)

            # 1. SOURCE SHEET
            ws_source = wb.create_sheet(f"{base_name}_Src")
            vrb.add_dataframe_to_sheet(ws_source, source_df, f"SOURCE: {sheet_name}", vrb.BLUE_FILL)
            print(f"  Created: {base_name}_Src")

            # 2. TARGET SHEET
            ws_target = wb.create_sheet(f"{base_name}_Tgt")
            vrb.add_dataframe_to_sheet(ws_target, target_df, f"TARGET: {sheet_name}", vrb.BLUE_FILL)
            print(f"  Created: {base_name}_Tgt")

            # 3. COMPARISON SHEET (same as before)
            ws_comp = wb.create_sheet(f"{base_name}_Cmp")
            ws_comp.append([f"COMPARISON: {sheet_name}"])
            ws_comp.merge_cells(start_row=1, start_column=1, end_row=1, end_column=5)
            ws_comp['A1'].font = Font(bold=True, size=14)
            ws_comp['A1'].alignment = Alignment(horizontal="center")
            ws_comp.append([])

            # Metrics
            ws_comp.append(["Metric", "Count", "Explanation"])
            ws_comp.cell(3, 1).fill = vrb.HEADER_FILL
            ws_comp.cell(3, 1).font = vrb.HEADER_FONT
            ws_comp.cell(3, 2).fill = vrb.HEADER_FILL
            ws_comp.cell(3, 2).font = vrb.HEADER_FONT
            ws_comp.cell(3, 3).fill = vrb.HEADER_FILL
            ws_comp.cell(3, 3).font = vrb.HEADER_FONT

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
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
                ws_comp.append([])

                if result['source_only_columns']:
                    ws_comp.append([f"Columns ONLY in Source ({len(result['source_only_columns'])}):", ", ".join(result['source_only_columns'])])
                    ws_comp.cell(ws_comp.max_row, 1).fill = vrb.RED_FILL

                if result['target_only_columns']:
                    ws_comp.append([f"Columns ONLY in Target ({len(result['target_only_columns'])}):", ", ".join(result['target_only_columns'])])
                    ws_comp.cell(ws_comp.max_row, 1).fill = vrb.GREEN_FILL

                ws_comp.append([])

            # DATA MISMATCHES - same as original
            if result['difference_details']:
                ws_comp.append(["ROW-BY-ROW DATA MISMATCHES (Yellow = Different Value)"])
                ws_comp.merge_cells(start_row=ws_comp.max_row, start_column=1, end_row=ws_comp.max_row, end_column=5)
                ws_comp.cell(ws_comp.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
                ws_comp.append([])

                headers = ["Row #", "Type"] + result['common_columns']
                ws_comp.append(headers)
                header_row = ws_comp.max_row
                for cell in ws_comp[header_row]:
                    cell.fill = vrb.HEADER_FILL
                    cell.font = vrb.HEADER_FONT
                    cell.border = vrb.THIN_BORDER

                for diff in result['difference_details'][:100]:
                    row_idx = diff['row_index']
                    differences = diff['differences']

                    src_data = source_df.iloc[row_idx]
                    src_values = [row_idx, "SOURCE"]
                    for col in result['common_columns']:
                        src_values.append(vrb.safe_value(src_data[col]))
                    ws_comp.append(src_values)
                    src_row = ws_comp.max_row

                    for col_name in differences.keys():
                        if col_name in result['common_columns']:
                            col_idx = result['common_columns'].index(col_name) + 3
                            cell = ws_comp.cell(src_row, col_idx)
                            cell.fill = vrb.YELLOW_FILL
                            cell.font = Font(bold=True)

                    tgt_data = target_df.iloc[row_idx]
                    tgt_values = [row_idx, "TARGET"]
                    for col in result['common_columns']:
                        tgt_values.append(vrb.safe_value(tgt_data[col]))
                    ws_comp.append(tgt_values)
                    tgt_row = ws_comp.max_row

                    for col_name in differences.keys():
                        if col_name in result['common_columns']:
                            col_idx = result['common_columns'].index(col_name) + 3
                            cell = ws_comp.cell(tgt_row, col_idx)
                            cell.fill = vrb.YELLOW_FILL
                            cell.font = Font(bold=True)

                ws_comp.append([])

            for col_idx in range(1, ws_comp.max_column + 1):
                ws_comp.column_dimensions[get_column_letter(col_idx)].width = 15

            print(f"  Created: {base_name}_Cmp (Differences: {result['different_rows']})")
            identical_pct = (result['identical_rows'] / result['compared_rows'] * 100) if result['compared_rows'] > 0 else 0
            print(f"  Result: {result['identical_rows']}/{result['compared_rows']} identical ({identical_pct:.1f}%)")

        except Exception as e:
            import traceback
            print(f"  ERROR: {str(e)[:150]}")
            print(f"  Details: {traceback.format_exc()[:200]}")

    # Add row results to overview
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

    # Add column analysis section
    ws_overview.append([])
    ws_overview.append([])
    ws_overview.append(["MISSING COLUMN ANALYSIS"])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
    ws_overview.append(["Sheet Name", "Source Cols", "Target Cols", "Common Cols", "Missing from Target", "Extra in Target"])

    header_row = ws_overview.max_row
    for cell in ws_overview[header_row]:
        cell.fill = vrb.HEADER_FILL
        cell.font = vrb.HEADER_FONT

    for analysis in column_analysis:
        missing_count = len(analysis['source_only'])
        extra_count = len(analysis['target_only'])

        ws_overview.append([
            analysis['sheet'],
            analysis['source_cols'],
            analysis['target_cols'],
            analysis['common_cols'],
            missing_count,
            extra_count
        ])

        # Highlight missing/extra counts
        current_row = ws_overview.max_row
        if missing_count > 0:
            ws_overview.cell(current_row, 5).font = Font(bold=True, color="FF0000")
        if extra_count > 0:
            ws_overview.cell(current_row, 6).font = Font(bold=True, color="008000")

    # Add detailed missing column lists
    ws_overview.append([])
    ws_overview.append([])
    ws_overview.append(["DETAILED MISSING COLUMNS"])
    ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
    ws_overview.append([])

    for analysis in column_analysis:
        if analysis['source_only'] or analysis['target_only']:
            ws_overview.append([analysis['sheet']])
            ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True)

            if analysis['source_only']:
                cols_str = ", ".join(analysis['source_only'])
                ws_overview.append([f"  Missing from Target ({len(analysis['source_only'])}):", cols_str])
                ws_overview.cell(ws_overview.max_row, 1).fill = vrb.RED_FILL

            if analysis['target_only']:
                cols_str = ", ".join(analysis['target_only'])
                ws_overview.append([f"  Extra in Target ({len(analysis['target_only'])}):", cols_str])
                ws_overview.cell(ws_overview.max_row, 1).fill = vrb.GREEN_FILL

            ws_overview.append([])

    # Save workbook
    wb.save(report_name)

    print("\n" + "="*100)
    print("ENHANCED REPORT GENERATED SUCCESSFULLY")
    print("="*100)
    print(f"\nFile: {report_name}")
    print(f"Location: {Path.cwd()}")
    print("\nOVERVIEW sheet now includes:")
    print("  1. Row comparison summary")
    print("  2. Missing column analysis (counts)")
    print("  3. Detailed missing column lists")
    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_row_by_row_enhanced.py <source_file> <target_file> <output_name>")
        print("\nExample:")
        print("  python validate_row_by_row_enhanced.py source.xlsx target.xlsx report")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3] if len(sys.argv) > 3 else "validation_row_by_row_enhanced"

    try:
        validate_row_by_row_enhanced(source_file, target_file, output_name)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
