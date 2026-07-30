"""
Batch Validation - Compare Multiple File Pairs in a Folder
Automatically finds matching source/target pairs and generates individual reports

Usage:
  python batch_validate_folder.py <folder_path>
  python batch_validate_folder.py <folder_path> --pattern "BOBJ,PBI"
  python batch_validate_folder.py <folder_path> --key-column "Chassis ID"

Examples:
  python batch_validate_folder.py "C:/Users/Siva/Downloads"
  python batch_validate_folder.py "C:/Reports" --pattern "Source,Target"
  python batch_validate_folder.py "C:/Data" --pattern "Src_,PBI_" --key-column "Load Number"
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import pandas as pd
import re

# Import our validation script
import validate_row_by_row_smart as validator


def find_file_pairs(folder_path, source_patterns=None, target_patterns=None):
    """
    Find matching source/target file pairs in a folder

    Args:
        folder_path: Path to folder containing Excel files
        source_patterns: List of patterns to identify source files (e.g., ['Src_', 'BOBJ_', 'Source'])
        target_patterns: List of patterns to identify target files (e.g., ['PBI_', 'Target'])

    Returns:
        List of (source_file, target_file, report_name) tuples
    """
    if source_patterns is None:
        source_patterns = ['Src_', 'BOBJ_', 'Source_', 'source_']

    if target_patterns is None:
        target_patterns = ['PBI_', 'PowerBI_', 'Target_', 'target_']

    folder = Path(folder_path)

    # Find all Excel files
    excel_files = list(folder.glob('*.xlsx')) + list(folder.glob('*.xls'))

    print(f'\nFound {len(excel_files)} Excel files in folder')

    # Separate into source and target
    source_files = []
    target_files = []
    other_files = []

    for file in excel_files:
        # Skip temporary Excel files
        if file.name.startswith('~$'):
            continue

        # Check if it's a source file
        is_source = any(pattern in file.name for pattern in source_patterns)
        is_target = any(pattern in file.name for pattern in target_patterns)

        if is_source:
            source_files.append(file)
        elif is_target:
            target_files.append(file)
        else:
            other_files.append(file)

    print(f'\nFile Classification:')
    print(f'  Source files: {len(source_files)}')
    print(f'  Target files: {len(target_files)}')
    print(f'  Other files: {len(other_files)}')

    # Try to match pairs
    pairs = []

    for source_file in source_files:
        source_name = source_file.name

        # Remove source pattern from name
        base_name = source_name
        for pattern in source_patterns:
            base_name = base_name.replace(pattern, '')

        # Remove extension
        base_name = base_name.replace('.xlsx', '').replace('.xls', '')

        # Try to find matching target
        best_match = None
        best_score = 0

        for target_file in target_files:
            target_name = target_file.name

            # Remove target pattern from name
            target_base = target_name
            for pattern in target_patterns:
                target_base = target_base.replace(pattern, '')

            target_base = target_base.replace('.xlsx', '').replace('.xls', '')

            # Calculate similarity (simple string matching)
            # Normalize for comparison
            base_norm = base_name.lower().replace('_', '').replace(' ', '')
            target_norm = target_base.lower().replace('_', '').replace(' ', '')

            # Check if they match
            if base_norm == target_norm:
                best_match = target_file
                best_score = 100
                break
            elif base_norm in target_norm or target_norm in base_norm:
                # Partial match
                score = len(set(base_norm) & set(target_norm))
                if score > best_score:
                    best_match = target_file
                    best_score = score

        if best_match and best_score > 5:  # Minimum similarity threshold
            # Create report name from base name
            report_name = base_name.replace(' ', '_').replace('-', '_')
            report_name = re.sub(r'[^a-zA-Z0-9_]', '', report_name)

            pairs.append((str(source_file), str(best_match), report_name))

            print(f'\n  [OK] Matched:')
            print(f'    Source: {source_file.name}')
            print(f'    Target: {best_match.name}')
            print(f'    Report: {report_name}')

    return pairs


def validate_pair(source_file, target_file, output_name, key_columns=None):
    """
    Validate a single file pair

    Returns:
        (success: bool, output_file: str, error: str)
    """
    try:
        print('\n' + '='*100)
        print(f'Validating: {output_name}')
        print(f'{"="*100}')
        print(f'Source: {Path(source_file).name}')
        print(f'Target: {Path(target_file).name}')

        # Run validation
        validator.validate_smart(source_file, target_file, output_name)

        # Find the generated file
        timestamp = datetime.now().strftime("%Y%m%d")
        pattern = f"{output_name}_{timestamp}*.xlsx"

        # Find the most recent file matching the pattern
        import glob
        files = glob.glob(pattern)

        if files:
            output_file = max(files, key=os.path.getctime)

            # Convert to values only (no formulas)
            from openpyxl import load_workbook
            wb = load_workbook(output_file, data_only=True)
            final_name = f"{output_name}_Report.xlsx"
            wb.save(final_name)
            wb.close()

            # Remove temp file
            if output_file != final_name:
                os.remove(output_file)

            return (True, final_name, None)
        else:
            return (False, None, "Output file not found")

    except Exception as e:
        error_msg = str(e)[:200]
        print(f'\n[ERROR] {error_msg}')
        return (False, None, error_msg)


def generate_index_report(results, output_folder):
    """
    Generate an index Excel file summarizing all reports
    """
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    index_file = os.path.join(output_folder, f"Validation_Index_{timestamp}.xlsx")

    wb = Workbook()
    ws = wb.active
    ws.title = "Validation Index"

    # Colors
    HEADER_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    HEADER_FONT = Font(color='FFFFFF', bold=True)
    GREEN_FILL = PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')
    RED_FILL = PatternFill(start_color='FFB6C1', end_color='FFB6C1', fill_type='solid')
    BORDER = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    # Title
    ws.append(["BATCH VALIDATION INDEX"])
    ws.merge_cells('A1:F1')
    ws['A1'].font = Font(bold=True, size=16)
    ws['A1'].alignment = Alignment(horizontal='center')

    ws.append([])
    ws.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws.append(["Total Pairs", len(results)])
    ws.append(["Successful", sum(1 for r in results if r['success'])])
    ws.append(["Failed", sum(1 for r in results if not r['success'])])

    ws.append([])
    ws.append([])

    # Headers
    headers = ["#", "Report Name", "Source File", "Target File", "Status", "Output File"]
    ws.append(headers)

    header_row = ws.max_row
    for cell in ws[header_row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal='center')
        cell.border = BORDER

    # Data
    for i, result in enumerate(results, 1):
        status = "SUCCESS" if result['success'] else "FAILED"
        output = result.get('output_file', result.get('error', 'N/A'))

        ws.append([
            i,
            result['report_name'],
            Path(result['source_file']).name,
            Path(result['target_file']).name,
            status,
            output
        ])

        row_num = ws.max_row

        # Color status
        if result['success']:
            ws.cell(row_num, 5).fill = GREEN_FILL
        else:
            ws.cell(row_num, 5).fill = RED_FILL

        # Borders
        for col in range(1, 7):
            ws.cell(row_num, col).border = BORDER

    # Column widths
    ws.column_dimensions['A'].width = 5
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 40
    ws.column_dimensions['D'].width = 40
    ws.column_dimensions['E'].width = 12
    ws.column_dimensions['F'].width = 40

    wb.save(index_file)
    return index_file


def main():
    print("="*100)
    print("BATCH VALIDATION - COMPARE MULTIPLE FILE PAIRS")
    print("="*100)

    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python batch_validate_folder.py <folder_path>")
        print("  python batch_validate_folder.py <folder_path> --pattern \"Source,Target\"")
        print("  python batch_validate_folder.py <folder_path> --key-column \"ID Column\"")
        print("\nExamples:")
        print("  python batch_validate_folder.py \"C:/Users/Siva/Downloads\"")
        print("  python batch_validate_folder.py \"C:/Data\" --pattern \"Src_,PBI_\"")
        print("  python batch_validate_folder.py \"C:/Reports\" --key-column \"Chassis ID\"")
        sys.exit(1)

    folder_path = sys.argv[1]

    # Parse optional arguments
    source_patterns = None
    target_patterns = None
    key_columns = None

    for i in range(2, len(sys.argv)):
        if sys.argv[i] == '--pattern' and i + 1 < len(sys.argv):
            patterns = sys.argv[i + 1].split(',')
            if len(patterns) >= 2:
                source_patterns = [p.strip() for p in patterns[0].split('|')]
                target_patterns = [p.strip() for p in patterns[1].split('|')]

        if sys.argv[i] == '--key-column' and i + 1 < len(sys.argv):
            key_columns = [sys.argv[i + 1].strip()]

    # Validate folder
    if not os.path.isdir(folder_path):
        print(f"\n[ERROR] Folder not found: {folder_path}")
        sys.exit(1)

    print(f"\nScanning folder: {folder_path}")

    # Find file pairs
    pairs = find_file_pairs(folder_path, source_patterns, target_patterns)

    if not pairs:
        print("\n[WARNING] No matching file pairs found!")
        print("\nTips:")
        print("  - Source files should contain: Src_, BOBJ_, or Source_")
        print("  - Target files should contain: PBI_, PowerBI_, or Target_")
        print("  - Use --pattern to specify custom patterns")
        sys.exit(1)

    sep = "="*100
    print(f"\n{sep}")
    print(f"Found {len(pairs)} file pairs to validate")
    print("="*100)

    # Ask for confirmation
    response = input(f"\nProceed with validation of {len(pairs)} pairs? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Cancelled by user")
        sys.exit(0)

    # Process each pair
    results = []

    for i, (source_file, target_file, report_name) in enumerate(pairs, 1):
        print(f"\n\n{'='*100}")
        print(f"PROCESSING PAIR {i}/{len(pairs)}")
        print(f"{'='*100}")

        success, output_file, error = validate_pair(
            source_file,
            target_file,
            report_name,
            key_columns
        )

        results.append({
            'report_name': report_name,
            'source_file': source_file,
            'target_file': target_file,
            'success': success,
            'output_file': output_file,
            'error': error
        })

        if success:
            print(f"\n[OK] SUCCESS: {output_file}")
        else:
            print(f"\n[ERROR] FAILED: {error}")

    # Generate index report
    print(f"\n\n{'='*100}")
    print("GENERATING INDEX REPORT")
    print(f"{'='*100}")

    index_file = generate_index_report(results, os.getcwd())

    # Print summary
    print(f"\n\n{'='*100}")
    print("BATCH VALIDATION COMPLETE")
    print(f"{'='*100}")

    success_count = sum(1 for r in results if r['success'])
    failed_count = sum(1 for r in results if not r['success'])

    print(f"\nTotal pairs processed: {len(results)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {failed_count}")

    print(f"\n\nGenerated Reports:")
    for result in results:
        if result['success']:
            print(f"  [OK] {result['output_file']}")

    if failed_count > 0:
        print(f"\n\nFailed Reports:")
        for result in results:
            if not result['success']:
                print(f"  [FAIL] {result['report_name']}: {result['error']}")

    print(f"\n\nIndex Report: {index_file}")
    print(f"Location: {os.getcwd()}")
    print()


if __name__ == "__main__":
    main()
