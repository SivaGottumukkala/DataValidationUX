"""
Batch PDF Validation - Compare Multiple PDF Pairs in a Folder
Automatically finds matching source/target PDF pairs and generates individual reports

Usage:
  python batch_validate_pdf_folder.py <folder_path>
  python batch_validate_pdf_folder.py <folder_path> --pattern "BOBJ,PBI"

Examples:
  python batch_validate_pdf_folder.py "C:/Users/Siva/Downloads/Reports"
  python batch_validate_pdf_folder.py "C:/Reports" --pattern "Source,Target"
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import re

# Import PDF validation script
import validate_pdf_reports as pdf_validator


def find_pdf_pairs(folder_path, source_patterns=None, target_patterns=None):
    """
    Find matching source/target PDF pairs in a folder

    Args:
        folder_path: Path to folder containing PDF files
        source_patterns: List of patterns to identify source files (e.g., ['Src_', 'BOBJ_'])
        target_patterns: List of patterns to identify target files (e.g., ['PBI_', 'Target_'])

    Returns:
        List of (source_file, target_file, report_name) tuples
    """
    if source_patterns is None:
        source_patterns = ['Src_', 'BOBJ_', 'Source_', 'source_']

    if target_patterns is None:
        target_patterns = ['PBI_', 'PowerBI_', 'Target_', 'target_']

    folder = Path(folder_path)

    # Find all PDF files
    pdf_files = list(folder.glob('*.pdf')) + list(folder.glob('*.PDF'))

    print(f'\nFound {len(pdf_files)} PDF files in folder')

    # Separate into source and target
    source_files = []
    target_files = []
    other_files = []

    for file in pdf_files:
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
    print(f'  Source PDFs: {len(source_files)}')
    print(f'  Target PDFs: {len(target_files)}')
    print(f'  Other PDFs: {len(other_files)}')

    # Try to match pairs
    pairs = []

    for source_file in source_files:
        source_name = source_file.name

        # Remove source pattern from name
        base_name = source_name
        for pattern in source_patterns:
            base_name = base_name.replace(pattern, '')

        # Remove extension
        base_name = base_name.replace('.pdf', '').replace('.PDF', '')

        # Try to find matching target
        best_match = None
        best_score = 0

        for target_file in target_files:
            target_name = target_file.name

            # Remove target pattern from name
            target_base = target_name
            for pattern in target_patterns:
                target_base = target_base.replace(pattern, '')

            target_base = target_base.replace('.pdf', '').replace('.PDF', '')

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


def validate_pdf_pair(source_file, target_file, output_name):
    """
    Validate a single PDF pair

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
        output_file = pdf_validator.validate_pdfs(source_file, target_file, output_name)

        if output_file and os.path.exists(output_file):
            return (True, output_file, None)
        else:
            return (False, None, "Output file not created")

    except Exception as e:
        error_msg = str(e)[:200]
        print(f'\n[ERROR] {error_msg}')
        return (False, None, error_msg)


def generate_index_report(results, output_folder):
    """
    Generate an index Excel file summarizing all PDF validations
    """
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    index_file = os.path.join(output_folder, f"PDF_Validation_Index_{timestamp}.xlsx")

    wb = Workbook()
    ws = wb.active
    ws.title = "PDF Validation Index"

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
    ws.append(["BATCH PDF VALIDATION INDEX"])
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
    headers = ["#", "Report Name", "Source PDF", "Target PDF", "Status", "Output File"]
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
    ws.column_dimensions['F'].width = 50

    wb.save(index_file)
    return index_file


def main():
    print("="*100)
    print("BATCH PDF VALIDATION - COMPARE MULTIPLE PDF PAIRS")
    print("="*100)

    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python batch_validate_pdf_folder.py <folder_path>")
        print("  python batch_validate_pdf_folder.py <folder_path> --pattern \"Source,Target\"")
        print("\nExamples:")
        print("  python batch_validate_pdf_folder.py \"C:/Users/Siva/Downloads/Reports\"")
        print("  python batch_validate_pdf_folder.py \"C:/Data\" --pattern \"Src_,PBI_\"")
        sys.exit(1)

    folder_path = sys.argv[1]

    # Parse optional arguments
    source_patterns = None
    target_patterns = None

    for i in range(2, len(sys.argv)):
        if sys.argv[i] == '--pattern' and i + 1 < len(sys.argv):
            patterns = sys.argv[i + 1].split(',')
            if len(patterns) >= 2:
                source_patterns = [p.strip() for p in patterns[0].split('|')]
                target_patterns = [p.strip() for p in patterns[1].split('|')]

    # Validate folder
    if not os.path.isdir(folder_path):
        print(f"\n[ERROR] Folder not found: {folder_path}")
        sys.exit(1)

    print(f"\nScanning folder: {folder_path}")

    # Find PDF pairs
    pairs = find_pdf_pairs(folder_path, source_patterns, target_patterns)

    if not pairs:
        print("\n[WARNING] No matching PDF pairs found!")
        print("\nTips:")
        print("  - Source PDFs should contain: Src_, BOBJ_, or Source_")
        print("  - Target PDFs should contain: PBI_, PowerBI_, or Target_")
        print("  - Use --pattern to specify custom patterns")
        sys.exit(1)

    sep = "="*100
    print(f"\n{sep}")
    print(f"Found {len(pairs)} PDF pairs to validate")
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

        success, output_file, error = validate_pdf_pair(
            source_file,
            target_file,
            report_name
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
    print("BATCH PDF VALIDATION COMPLETE")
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
