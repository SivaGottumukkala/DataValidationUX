"""
Excel Validation with Detailed Report Export
Validates all sheets and exports comprehensive results to Excel and JSON
Usage: python validate_and_export_report.py <source_file> <target_file> <output_report_name>
"""

import sys
import pandas as pd
from pathlib import Path
from datetime import datetime
import json
from app.validators.validation_orchestrator import ValidationOrchestrator


def validate_and_export(source_file: str, target_file: str, output_name: str = "validation_report"):
    """
    Validate Excel files and export detailed report
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}"

    print("\n" + "="*100)
    print("EXCEL VALIDATION WITH REPORT EXPORT")
    print("="*100)

    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"Report: {report_name}")

    # Get sheet information
    xl_source = pd.ExcelFile(source_file)
    xl_target = pd.ExcelFile(target_file)

    source_sheets = {name: None for name in xl_source.sheet_names}
    target_sheets = {name: None for name in xl_target.sheet_names}

    # Sheet comparison
    source_sheet_names = set(source_sheets.keys())
    target_sheet_names = set(target_sheets.keys())
    common_sheets = source_sheet_names & target_sheet_names
    missing_in_target = source_sheet_names - target_sheet_names
    extra_in_target = target_sheet_names - source_sheet_names

    print(f"\nDiscovered: {len(source_sheets)} source sheets, {len(target_sheets)} target sheets")
    print(f"Validating: {len(common_sheets)} common sheets")

    # Validate each sheet
    orchestrator = ValidationOrchestrator()
    all_results = {}
    detailed_data = {
        "summary": {
            "source_file": Path(source_file).name,
            "target_file": Path(target_file).name,
            "validation_date": datetime.now().isoformat(),
            "total_source_sheets": len(source_sheets),
            "total_target_sheets": len(target_sheets),
            "common_sheets": len(common_sheets),
            "missing_sheets": list(missing_in_target),
            "extra_sheets": list(extra_in_target)
        },
        "sheet_results": {}
    }

    for i, sheet_name in enumerate(sorted(common_sheets), 1):
        print(f"\n[{i}/{len(common_sheets)}] Validating: \"{sheet_name}\"...", end=" ")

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
            result = orchestrator.validate(source_df, target_df)
            all_results[sheet_name] = result

            # Store detailed results
            detailed_data["sheet_results"][sheet_name] = {
                "status": result['status'],
                "source_rows": result['metadata']['source_row_count'],
                "target_rows": result['metadata']['target_row_count'],
                "source_columns": result['metadata']['source_column_count'],
                "target_columns": result['metadata']['target_column_count'],
                "column_validation": {
                    "status": result['column_validation']['status'],
                    "total_mismatches": result['column_validation']['total_mismatches'],
                    "mismatches": result['column_validation']['mismatches']
                },
                "row_validation": {
                    "matched_rows": result['row_validation']['matched_rows'],
                    "missing_rows": result['row_validation']['missing_rows'],
                    "extra_rows": result['row_validation']['extra_rows'],
                    "match_rate_percent": result['row_validation']['match_rate_percent'],
                    "matched_with_differences": result['row_validation'].get('matched_with_differences', 0)
                },
                "missing_row_details": result['row_validation'].get('missing_row_details', [])[:50],  # First 50
                "extra_row_details": result['row_validation'].get('extra_row_details', [])[:50]  # First 50
            }

            print(f"{result['status']} (Match: {result['row_validation']['match_rate_percent']}%)")

        except Exception as e:
            print(f"ERROR: {str(e)[:50]}")
            all_results[sheet_name] = {"status": "ERROR", "error": str(e)}
            detailed_data["sheet_results"][sheet_name] = {"status": "ERROR", "error": str(e)}

    # Export to Excel
    print("\n" + "="*100)
    print("EXPORTING REPORTS...")
    print("="*100)

    excel_file = f"{report_name}.xlsx"
    json_file = f"{report_name}.json"

    with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:

        # Sheet 1: Overall Summary
        summary_data = []
        summary_data.append(["VALIDATION REPORT", ""])
        summary_data.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        summary_data.append(["", ""])
        summary_data.append(["Source File", Path(source_file).name])
        summary_data.append(["Target File", Path(target_file).name])
        summary_data.append(["", ""])
        summary_data.append(["Total Source Sheets", len(source_sheets)])
        summary_data.append(["Total Target Sheets", len(target_sheets)])
        summary_data.append(["Common Sheets", len(common_sheets)])
        summary_data.append(["", ""])

        if missing_in_target:
            summary_data.append(["Missing in Target", ", ".join(missing_in_target)])
        if extra_in_target:
            summary_data.append(["Extra in Target", ", ".join(extra_in_target)])

        df_summary = pd.DataFrame(summary_data, columns=["Metric", "Value"])
        df_summary.to_excel(writer, sheet_name="Summary", index=False)

        # Sheet 2: Sheet-by-Sheet Status
        status_data = []
        for sheet_name in sorted(all_results.keys()):
            result = all_results[sheet_name]
            if result.get('status') == 'ERROR':
                status_data.append({
                    "Sheet Name": sheet_name,
                    "Status": "ERROR",
                    "Source Rows": "N/A",
                    "Target Rows": "N/A",
                    "Matched Rows": "N/A",
                    "Missing Rows": "N/A",
                    "Extra Rows": "N/A",
                    "Match Rate %": "N/A",
                    "Column Issues": "N/A"
                })
            else:
                status_data.append({
                    "Sheet Name": sheet_name,
                    "Status": result['status'],
                    "Source Rows": result['metadata']['source_row_count'],
                    "Target Rows": result['metadata']['target_row_count'],
                    "Matched Rows": result['row_validation']['matched_rows'],
                    "Missing Rows": result['row_validation']['missing_rows'],
                    "Extra Rows": result['row_validation']['extra_rows'],
                    "Match Rate %": result['row_validation']['match_rate_percent'],
                    "Column Issues": result['column_validation']['total_mismatches']
                })

        df_status = pd.DataFrame(status_data)
        df_status.to_excel(writer, sheet_name="All Sheets Status", index=False)

        # Sheet 3+: Detailed results for each sheet
        for sheet_name in sorted(all_results.keys()):
            result = all_results[sheet_name]
            if result.get('status') == 'ERROR':
                continue

            # Create detailed sheet
            safe_sheet_name = sheet_name[:31]  # Excel sheet name limit

            details = []
            details.append(["SHEET VALIDATION DETAILS", ""])
            details.append(["Sheet Name", sheet_name])
            details.append(["Status", result['status']])
            details.append(["", ""])
            details.append(["COLUMN VALIDATION", ""])
            details.append(["Status", result['column_validation']['status']])
            details.append(["Total Mismatches", result['column_validation']['total_mismatches']])

            if result['column_validation']['mismatches']:
                details.append(["", ""])
                details.append(["Column Mismatches", ""])
                for m in result['column_validation']['mismatches']:
                    details.append([f"  {m['source_column']}", f"vs {m['target_column']}"])

            details.append(["", ""])
            details.append(["ROW VALIDATION", ""])
            details.append(["Total Source Rows", result['metadata']['source_row_count']])
            details.append(["Total Target Rows", result['metadata']['target_row_count']])
            details.append(["Matched Rows", result['row_validation']['matched_rows']])
            details.append(["Missing Rows", result['row_validation']['missing_rows']])
            details.append(["Extra Rows", result['row_validation']['extra_rows']])
            details.append(["Match Rate %", result['row_validation']['match_rate_percent']])

            df_details = pd.DataFrame(details, columns=["Metric", "Value"])
            df_details.to_excel(writer, sheet_name=f"{safe_sheet_name}_Details", index=False)

        # Missing Rows Details (all sheets combined)
        all_missing = []
        for sheet_name, result in all_results.items():
            if result.get('status') != 'ERROR' and result['row_validation']['missing_rows'] > 0:
                for detail in result['row_validation']['missing_row_details'][:20]:  # First 20 per sheet
                    row_data = {"Sheet": sheet_name, "Row Index": detail['row_index']}
                    row_data.update(detail['data'])
                    all_missing.append(row_data)

        if all_missing:
            df_missing = pd.DataFrame(all_missing)
            df_missing.to_excel(writer, sheet_name="Missing Rows", index=False)

        # Extra Rows Details (all sheets combined)
        all_extra = []
        for sheet_name, result in all_results.items():
            if result.get('status') != 'ERROR' and result['row_validation']['extra_rows'] > 0:
                for detail in result['row_validation']['extra_row_details'][:20]:  # First 20 per sheet
                    row_data = {"Sheet": sheet_name, "Row Index": detail['row_index']}
                    row_data.update(detail['data'])
                    all_extra.append(row_data)

        if all_extra:
            df_extra = pd.DataFrame(all_extra)
            df_extra.to_excel(writer, sheet_name="Extra Rows", index=False)

    print(f"\n✅ Excel Report: {excel_file}")

    # Export to JSON
    with open(json_file, 'w') as f:
        json.dump(detailed_data, f, indent=2, default=str)

    print(f"✅ JSON Report: {json_file}")

    # Print summary
    print("\n" + "="*100)
    print("VALIDATION COMPLETE")
    print("="*100)

    total_sheets = len(all_results)
    pass_count = sum(1 for r in all_results.values() if r.get('status') == 'PASS')
    warning_count = sum(1 for r in all_results.values() if r.get('status') == 'WARNING')
    fail_count = sum(1 for r in all_results.values() if r.get('status') == 'FAIL')

    print(f"\nSheets Validated: {total_sheets}")
    print(f"  PASS:    {pass_count}")
    print(f"  WARNING: {warning_count}")
    print(f"  FAIL:    {fail_count}")
    print(f"\nReports saved to:")
    print(f"  - {excel_file}")
    print(f"  - {json_file}")
    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_and_export_report.py <source_file> <target_file> [output_name]")
        print("\nExample:")
        print("  python validate_and_export_report.py source.xlsx target.xlsx my_report")
        print("\nOutput: my_report_YYYYMMDD_HHMMSS.xlsx and .json")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]
    output_name = sys.argv[3] if len(sys.argv) > 3 else "validation_report"

    try:
        validate_and_export(source_file, target_file, output_name)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
