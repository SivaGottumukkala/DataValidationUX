"""
Enhanced Excel Validation - Validates ALL sheets in Excel files
Usage: python validate_excel_all_sheets.py <source_file> <target_file>
"""

import sys
import pandas as pd
from pathlib import Path
from app.validators.validation_orchestrator import ValidationOrchestrator


def list_sheets(file_path: str) -> dict:
    """
    List all sheets in an Excel file with metadata

    Returns:
        dict with sheet names as keys and metadata as values
    """
    xl = pd.ExcelFile(file_path)
    sheets_info = {}

    for sheet_name in xl.sheet_names:
        # Try reading with default header
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)

            # Check if first row looks like header (common Excel issue)
            if 'Unnamed' in str(df.columns[0]):
                # Try with header=1
                df_alt = pd.read_excel(file_path, sheet_name=sheet_name, header=1)
                if 'Unnamed: 0' in df_alt.columns:
                    df_alt = df_alt.drop(columns=['Unnamed: 0'])
                df = df_alt

            sheets_info[sheet_name] = {
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": list(df.columns)
            }
        except Exception as e:
            sheets_info[sheet_name] = {
                "error": str(e)
            }

    return sheets_info


def validate_excel_files(source_file: str, target_file: str):
    """
    Validate all sheets in two Excel files
    """
    print("\n" + "="*100)
    print("MULTI-SHEET EXCEL VALIDATION")
    print("="*100)

    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")

    # Get sheet information
    print("\n" + "-"*100)
    print("STEP 1: DISCOVERING SHEETS")
    print("-"*100)

    source_sheets = list_sheets(source_file)
    target_sheets = list_sheets(target_file)

    print(f"\nSource File Sheets: {len(source_sheets)}")
    for i, (name, info) in enumerate(source_sheets.items(), 1):
        if "error" in info:
            print(f"  {i}. \"{name}\" - ERROR: {info['error']}")
        else:
            print(f"  {i}. \"{name}\" - {info['rows']} rows, {info['columns']} columns")

    print(f"\nTarget File Sheets: {len(target_sheets)}")
    for i, (name, info) in enumerate(target_sheets.items(), 1):
        if "error" in info:
            print(f"  {i}. \"{name}\" - ERROR: {info['error']}")
        else:
            print(f"  {i}. \"{name}\" - {info['rows']} rows, {info['columns']} columns")

    # Check for sheet name differences
    source_sheet_names = set(source_sheets.keys())
    target_sheet_names = set(target_sheets.keys())

    missing_in_target = source_sheet_names - target_sheet_names
    extra_in_target = target_sheet_names - source_sheet_names
    common_sheets = source_sheet_names & target_sheet_names

    print("\n" + "-"*100)
    print("STEP 2: SHEET NAME COMPARISON")
    print("-"*100)

    if missing_in_target:
        print(f"\n[MISSING] Sheets in source but NOT in target ({len(missing_in_target)}):")
        for sheet in missing_in_target:
            print(f"  - \"{sheet}\"")

    if extra_in_target:
        print(f"\n[EXTRA] Sheets in target but NOT in source ({len(extra_in_target)}):")
        for sheet in extra_in_target:
            print(f"  - \"{sheet}\"")

    print(f"\n[COMMON] Sheets present in BOTH files ({len(common_sheets)}):")
    for sheet in sorted(common_sheets):
        print(f"  - \"{sheet}\"")

    # Validate each common sheet
    print("\n" + "="*100)
    print("STEP 3: VALIDATING EACH SHEET")
    print("="*100)

    orchestrator = ValidationOrchestrator()
    all_results = {}

    for sheet_name in sorted(common_sheets):
        print(f"\n{'='*100}")
        print(f"SHEET: \"{sheet_name}\"")
        print(f"{'='*100}")

        try:
            # Load source sheet
            source_df = pd.read_excel(source_file, sheet_name=sheet_name)

            # Load target sheet (handle header issues)
            target_df = pd.read_excel(target_file, sheet_name=sheet_name)
            if 'Unnamed' in str(target_df.columns[0]):
                target_df = pd.read_excel(target_file, sheet_name=sheet_name, header=1)
                if 'Unnamed: 0' in target_df.columns:
                    target_df = target_df.drop(columns=['Unnamed: 0'])

            print(f"\nSource: {len(source_df)} rows, {len(source_df.columns)} columns")
            print(f"Target: {len(target_df)} rows, {len(target_df.columns)} columns")

            # Run validation
            result = orchestrator.validate(source_df, target_df)
            all_results[sheet_name] = result

            # Print results
            print(f"\n[STATUS]: {result['status']}")

            print(f"\nColumn Validation: {result['column_validation']['status']}")
            if result['column_validation']['total_mismatches'] > 0:
                print(f"  [WARNING] Case Mismatches: {result['column_validation']['total_mismatches']}")
                for mismatch in result['column_validation']['mismatches']:
                    print(f"    - '{mismatch['source_column']}' vs '{mismatch['target_column']}'")

            print(f"\nRow Validation:")
            print(f"  Matched Rows: {result['row_validation']['matched_rows']}")
            print(f"  Missing Rows: {result['row_validation']['missing_rows']}")
            print(f"  Extra Rows: {result['row_validation']['extra_rows']}")
            print(f"  Match Rate: {result['row_validation']['match_rate_percent']}%")

            if result['row_validation']['matched_with_differences'] > 0:
                print(f"  [WARNING] Matched with Differences: {result['row_validation']['matched_with_differences']}")

            # Show sample missing/extra rows
            if result['row_validation']['missing_rows'] > 0:
                print(f"\n  Sample Missing Rows (first 3):")
                for detail in result['row_validation']['missing_row_details'][:3]:
                    print(f"    Row {detail['row_index']}: {detail['data']}")

            if result['row_validation']['extra_rows'] > 0:
                print(f"\n  Sample Extra Rows (first 3):")
                for detail in result['row_validation']['extra_row_details'][:3]:
                    print(f"    Row {detail['row_index']}: {detail['data']}")

        except Exception as e:
            print(f"\n[ERROR] Failed to validate sheet: {e}")
            all_results[sheet_name] = {"status": "ERROR", "error": str(e)}

    # Overall summary
    print("\n" + "="*100)
    print("OVERALL SUMMARY")
    print("="*100)

    total_sheets = len(common_sheets)
    pass_count = sum(1 for r in all_results.values() if r.get('status') == 'PASS')
    warning_count = sum(1 for r in all_results.values() if r.get('status') == 'WARNING')
    fail_count = sum(1 for r in all_results.values() if r.get('status') == 'FAIL')
    error_count = sum(1 for r in all_results.values() if r.get('status') == 'ERROR')

    print(f"\nTotal Sheets Validated: {total_sheets}")
    print(f"  [PASS]    {pass_count} sheets")
    print(f"  [WARNING] {warning_count} sheets")
    print(f"  [FAIL]    {fail_count} sheets")
    if error_count > 0:
        print(f"  [ERROR]   {error_count} sheets")

    print("\nSheet-by-Sheet Status:")
    for sheet_name in sorted(all_results.keys()):
        status = all_results[sheet_name].get('status', 'UNKNOWN')
        if status == 'PASS':
            icon = "[OK]"
        elif status == 'WARNING':
            icon = "[WARN]"
        elif status == 'FAIL':
            icon = "[FAIL]"
        else:
            icon = "[ERR]"

        print(f"  {icon} \"{sheet_name}\" - {status}")

    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_excel_all_sheets.py <source_file> <target_file>")
        print("\nExample:")
        print("  python validate_excel_all_sheets.py source.xlsx target.xlsx")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]

    try:
        validate_excel_files(source_file, target_file)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
