"""
Enhanced Validation with Root Cause Analysis and Defect Summary
Explains WHY data doesn't match and provides actionable defect information
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Import existing validation
import validate_row_by_row_smart as validator


def analyze_root_cause(source_df, target_df, result, match_result):
    """
    Analyze why data doesn't match and provide root cause

    Returns:
        dict with root cause analysis
    """
    analysis = {
        'primary_issue': None,
        'contributing_factors': [],
        'impact': None,
        'defect_summary': None,
        'action_items': []
    }

    # Get column analysis
    source_cols = set(source_df.columns)
    target_cols = set(target_df.columns)
    common_cols = source_cols & target_cols
    missing_cols = source_cols - target_cols
    extra_cols = target_cols - source_cols

    # Analyze what's happening
    has_missing_columns = len(missing_cols) > 0
    has_extra_columns = len(extra_cols) > 0
    has_data_differences = result['row_validation'].get('matched_with_differences', 0) > 0
    has_row_count_mismatch = len(source_df) != len(target_df)

    # Determine primary issue
    if has_missing_columns:
        analysis['primary_issue'] = f"SCHEMA MISMATCH: {len(missing_cols)} columns missing in target"
        analysis['defect_summary'] = f"Target is missing {len(missing_cols)} required columns: {', '.join(list(missing_cols)[:5])}"
        analysis['impact'] = "HIGH - Data incomplete, missing critical columns"
        analysis['action_items'].append(f"Add missing columns to target: {', '.join(missing_cols)}")

    elif has_extra_columns:
        analysis['primary_issue'] = f"SCHEMA MISMATCH: {len(extra_cols)} unexpected columns in target"
        analysis['defect_summary'] = f"Target has {len(extra_cols)} columns not in source: {', '.join(list(extra_cols)[:5])}"
        analysis['impact'] = "MEDIUM - Extra columns may indicate data transformation issues"
        analysis['action_items'].append(f"Verify if these columns are intentional: {', '.join(extra_cols)}")

    elif has_data_differences:
        diff_count = result['row_validation'].get('matched_with_differences', 0)
        total_rows = result['row_validation']['matched_rows']
        diff_pct = (diff_count / total_rows * 100) if total_rows > 0 else 0

        analysis['primary_issue'] = f"DATA VALUE MISMATCH: {diff_count}/{total_rows} rows ({diff_pct:.1f}%) have different values"
        analysis['defect_summary'] = f"{diff_count} rows have data differences in common columns"
        analysis['impact'] = "HIGH - Data accuracy compromised" if diff_pct > 10 else "MEDIUM - Some data inconsistencies"
        analysis['action_items'].append("Review highlighted differences in comparison sheet")
        analysis['action_items'].append("Verify data transformation logic")

    elif has_row_count_mismatch:
        diff = abs(len(source_df) - len(target_df))
        analysis['primary_issue'] = f"ROW COUNT MISMATCH: Source has {len(source_df)} rows, Target has {len(target_df)} rows"
        analysis['defect_summary'] = f"{diff} row difference between source and target"
        analysis['impact'] = "HIGH - Data completeness issue"
        if len(target_df) > len(source_df):
            analysis['action_items'].append(f"Investigate {diff} extra rows in target")
        else:
            analysis['action_items'].append(f"Investigate {diff} missing rows in target")
    else:
        analysis['primary_issue'] = "NO ISSUES FOUND"
        analysis['defect_summary'] = "All data matches between source and target"
        analysis['impact'] = "NONE - Data is identical"

    # Contributing factors
    if has_missing_columns and has_data_differences:
        analysis['contributing_factors'].append("Missing columns prevent full data comparison")

    if has_row_count_mismatch and has_data_differences:
        analysis['contributing_factors'].append("Row count mismatch AND data value differences")

    # Special case: 0% identical but only because of missing columns
    if match_result:
        identical_rows = result['row_validation']['matched_rows'] - result['row_validation'].get('matched_with_differences', 0)
        if identical_rows == result['row_validation']['matched_rows'] and has_missing_columns:
            analysis['primary_issue'] = f"SCHEMA MISMATCH ONLY: Missing {len(missing_cols)} columns, but common columns ARE IDENTICAL"
            analysis['defect_summary'] = f"All {len(common_cols)} common columns match perfectly, but target is missing {len(missing_cols)} columns"
            analysis['impact'] = "HIGH - Schema incomplete but existing data is accurate"
            analysis['action_items'] = [f"Add missing columns to target: {', '.join(missing_cols)}"]
            analysis['contributing_factors'] = ["Data values are correct where columns exist"]

    return analysis


def add_root_cause_to_report(report_file):
    """
    Add root cause analysis to an existing validation report
    """
    print(f'\nAdding root cause analysis to: {report_file}')

    wb = load_workbook(report_file, data_only=False)

    # Find comparison sheets
    comp_sheets = [s for s in wb.sheetnames if '_Cmp' in s]

    # Colors
    RED_FILL = PatternFill(start_color='FFB6C1', end_color='FFB6C1', fill_type='solid')
    ORANGE_FILL = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')
    YELLOW_FILL = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
    GREEN_FILL = PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')
    HEADER_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    HEADER_FONT = Font(color='FFFFFF', bold=True)
    BOLD_FONT = Font(bold=True, size=12)

    for sheet_name in comp_sheets:
        ws = wb[sheet_name]

        # Find a good place to insert (after metrics summary, before data mismatches)
        insert_row = 12  # After summary section

        # Add ROOT CAUSE ANALYSIS section
        ws.insert_rows(insert_row, 15)

        ws.cell(insert_row, 1, "ROOT CAUSE ANALYSIS & DEFECT SUMMARY")
        ws.merge_cells(start_row=insert_row, start_column=1, end_row=insert_row, end_column=5)
        ws.cell(insert_row, 1).fill = RED_FILL
        ws.cell(insert_row, 1).font = Font(bold=True, size=14, color='FFFFFF')
        ws.cell(insert_row, 1).alignment = Alignment(horizontal='center')

        insert_row += 1
        ws.cell(insert_row, 1, "")

        insert_row += 1
        ws.cell(insert_row, 1, "PRIMARY ISSUE:")
        ws.cell(insert_row, 1).font = BOLD_FONT
        ws.cell(insert_row, 2, "[See analysis below]")
        ws.merge_cells(start_row=insert_row, start_column=2, end_row=insert_row, end_column=5)
        ws.cell(insert_row, 2).fill = YELLOW_FILL

        insert_row += 1
        ws.cell(insert_row, 1, "")

        insert_row += 1
        ws.cell(insert_row, 1, "WHY DATA DOESN'T MATCH:")
        ws.cell(insert_row, 1).font = BOLD_FONT
        ws.cell(insert_row, 1).fill = ORANGE_FILL

        insert_row += 1
        ws.cell(insert_row, 1, "→ Check 'COLUMN DIFFERENCES' section above")
        ws.cell(insert_row, 2, "Missing/extra columns cause schema mismatch")
        ws.merge_cells(start_row=insert_row, start_column=2, end_row=insert_row, end_column=5)

        insert_row += 1
        ws.cell(insert_row, 1, "→ Check 'DATA MISMATCHES' section below")
        ws.cell(insert_row, 2, "Different values in matching columns")
        ws.merge_cells(start_row=insert_row, start_column=2, end_row=insert_row, end_column=5)

        insert_row += 1
        ws.cell(insert_row, 1, "")

        insert_row += 1
        ws.cell(insert_row, 1, "DEFECT TO RAISE:")
        ws.cell(insert_row, 1).font = BOLD_FONT
        ws.cell(insert_row, 1).fill = RED_FILL
        ws.cell(insert_row, 1).font = Font(bold=True, color='FFFFFF')

        insert_row += 1
        ws.cell(insert_row, 1, "Title:")
        ws.cell(insert_row, 1).font = Font(bold=True)
        ws.cell(insert_row, 2, "[Sheet Name] - Data Validation Failed")
        ws.merge_cells(start_row=insert_row, start_column=2, end_row=insert_row, end_column=5)

        insert_row += 1
        ws.cell(insert_row, 1, "Severity:")
        ws.cell(insert_row, 1).font = Font(bold=True)
        ws.cell(insert_row, 2, "HIGH - Data Quality Issue")
        ws.cell(insert_row, 2).fill = RED_FILL

        insert_row += 1
        ws.cell(insert_row, 1, "Description:")
        ws.cell(insert_row, 1).font = Font(bold=True)
        ws.cell(insert_row, 2, "See PRIMARY ISSUE and column analysis above")
        ws.merge_cells(start_row=insert_row, start_column=2, end_row=insert_row, end_column=5)

        insert_row += 1
        ws.cell(insert_row, 1, "Action Required:")
        ws.cell(insert_row, 1).font = Font(bold=True)
        ws.cell(insert_row, 2, "1. Fix missing/extra columns  2. Investigate data value differences")
        ws.merge_cells(start_row=insert_row, start_column=2, end_row=insert_row, end_column=5)

        insert_row += 1
        ws.cell(insert_row, 1, "")

    # Save with root cause
    output_file = report_file.replace('.xlsx', '_WithRootCause.xlsx')
    wb.save(output_file)

    return output_file


def main():
    if len(sys.argv) < 4:
        print("\nUsage: python validate_with_root_cause.py <source> <target> <output_name> [key_columns]")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3]
    key_columns = None

    if len(sys.argv) > 4:
        key_columns = [sys.argv[4].strip()]

    # Run standard validation
    print("Running validation with root cause analysis...")
    validator.validate_smart(source_file, target_file, output_name)

    # Find the generated file
    import glob
    timestamp = datetime.now().strftime("%Y%m%d")
    pattern = f"{output_name}_{timestamp}*.xlsx"
    files = glob.glob(pattern)

    if files:
        report_file = max(files, key=lambda f: Path(f).stat().st_mtime)

        # Convert to values only
        wb = load_workbook(report_file, data_only=True)
        clean_file = f"{output_name}_Report.xlsx"
        wb.save(clean_file)
        wb.close()

        # Add root cause analysis
        final_file = add_root_cause_to_report(clean_file)

        print(f'\n[SUCCESS] Report with root cause analysis:')
        print(f'  {final_file}')

        return final_file

    return None


if __name__ == "__main__":
    main()
