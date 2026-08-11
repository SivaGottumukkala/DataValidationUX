"""
Position Independent Validation - Usage Examples
"""

import pandas as pd
from app.validators.position_independent_validator import validate_dataframes_unordered

# ============================================================================
# METHOD 1: Simple DataFrame Validation
# ============================================================================

# Create test data (same content, different order)
source_df = pd.DataFrame({
    'ID': [1, 2, 3],
    'Name': ['John', 'Smith', 'David'],
    'Salary': [1000, 2000, 3000]
})

target_df = pd.DataFrame({
    'ID': [3, 1, 2],
    'Name': ['David', 'John', 'Smith'],
    'Salary': [3000, 1000, 2000]
})

# Validate
result = validate_dataframes_unordered(source_df, target_df)

# Check result
print("="*80)
print("METHOD 1: Simple Validation")
print("="*80)
print(f"Status: {result.status}")
print(f"Matched: {result.matched_rows}")
print(f"Missing: {result.missing_rows}")
print(f"Extra: {result.extra_rows}")
print()

# ============================================================================
# METHOD 2: Load from Files and Validate
# ============================================================================

def validate_excel_files(source_path, target_path, sheet_name=None):
    """Validate Excel files with position-independent comparison"""

    # Load files
    if sheet_name:
        source_df = pd.read_excel(source_path, sheet_name=sheet_name)
        target_df = pd.read_excel(target_path, sheet_name=sheet_name)
    else:
        source_df = pd.read_excel(source_path)
        target_df = pd.read_excel(target_path)

    # Validate
    result = validate_dataframes_unordered(source_df, target_df)

    return result

# Example usage
# result = validate_excel_files('source.xlsx', 'target.xlsx', 'Sheet1')

print("="*80)
print("METHOD 2: File-Based Validation")
print("="*80)
print("Code:")
print("  result = validate_excel_files('source.xlsx', 'target.xlsx', 'Sheet1')")
print()

# ============================================================================
# METHOD 3: Advanced Validation with Options
# ============================================================================

from app.validators.position_independent_validator import PositionIndependentValidator

# Create validator with custom options
validator = PositionIndependentValidator(
    hash_algorithm='md5',        # 'md5' (faster) or 'sha256' (more secure)
    normalize_data=True,          # Apply data standardization
    trim_strings=True,            # Remove leading/trailing spaces
    case_sensitive=False          # Case-insensitive comparison
)

# Validate
result = validator.validate(source_df, target_df)

print("="*80)
print("METHOD 3: Advanced Validation with Options")
print("="*80)
print(f"Status: {result.status}")
print(f"Case Sensitive: False")
print(f"Trim Strings: True")
print()

# ============================================================================
# METHOD 4: Detailed Result Analysis
# ============================================================================

def analyze_validation_result(result):
    """Analyze validation result in detail"""

    print("="*80)
    print("VALIDATION ANALYSIS")
    print("="*80)

    # Overall status
    if result.status == "PASS":
        print("[SUCCESS] All rows match!")
        print(f"  - {result.matched_rows} rows validated successfully")
        return

    # Failure analysis
    print("[FAIL] Differences detected:")

    if result.missing_rows > 0:
        print(f"\n[MISSING] {result.missing_rows} rows in source but NOT in target:")
        for i, row in enumerate(result.missing_row_details[:5], 1):
            print(f"  {i}. {row}")

    if result.extra_rows > 0:
        print(f"\n[EXTRA] {result.extra_rows} rows in target but NOT in source:")
        for i, row in enumerate(result.extra_row_details[:5], 1):
            print(f"  {i}. {row}")

    if result.duplicate_mismatches > 0:
        print(f"\n[DUPLICATES] {result.duplicate_mismatches} rows with different counts:")
        for i, detail in enumerate(result.duplicate_mismatch_details[:5], 1):
            print(f"  {i}. Row: {detail['row_content']}")
            print(f"     Source Count: {detail['source_count']}")
            print(f"     Target Count: {detail['target_count']}")

# Example
analyze_validation_result(result)
print()

# ============================================================================
# METHOD 5: Batch Validation (Multiple Sheets)
# ============================================================================

def validate_all_sheets(source_path, target_path):
    """Validate all sheets in Excel files"""

    xl_source = pd.ExcelFile(source_path)
    xl_target = pd.ExcelFile(target_path)

    common_sheets = set(xl_source.sheet_names) & set(xl_target.sheet_names)

    results = {}
    for sheet_name in common_sheets:
        source_df = pd.read_excel(source_path, sheet_name=sheet_name)
        target_df = pd.read_excel(target_path, sheet_name=sheet_name)

        result = validate_dataframes_unordered(source_df, target_df)
        results[sheet_name] = result

    return results

# Example usage
# results = validate_all_sheets('source.xlsx', 'target.xlsx')
# for sheet_name, result in results.items():
#     print(f"{sheet_name}: {result.status}")

print("="*80)
print("METHOD 5: Batch Validation (All Sheets)")
print("="*80)
print("Code:")
print("  results = validate_all_sheets('source.xlsx', 'target.xlsx')")
print("  for sheet, result in results.items():")
print("      print(f'{sheet}: {result.status}')")
print()

# ============================================================================
# METHOD 6: Comparison Report Generation
# ============================================================================

def generate_comparison_report(result, output_file='report.txt'):
    """Generate text report from validation result"""

    with open(output_file, 'w') as f:
        f.write("="*80 + "\n")
        f.write("POSITION INDEPENDENT VALIDATION REPORT\n")
        f.write("="*80 + "\n\n")

        f.write(f"Validation Type: {result.validation_type}\n")
        f.write(f"Status: {result.status}\n\n")

        f.write("SUMMARY:\n")
        f.write(f"  Source Records: {result.source_records}\n")
        f.write(f"  Target Records: {result.target_records}\n")
        f.write(f"  Matched Rows: {result.matched_rows}\n")
        f.write(f"  Missing Rows: {result.missing_rows}\n")
        f.write(f"  Extra Rows: {result.extra_rows}\n")
        f.write(f"  Duplicate Mismatches: {result.duplicate_mismatches}\n")
        f.write(f"  Execution Time: {result.execution_time_seconds:.3f}s\n\n")

        if result.missing_rows > 0:
            f.write("MISSING ROWS:\n")
            for row in result.missing_row_details[:10]:
                f.write(f"  {row}\n")
            f.write("\n")

        if result.extra_rows > 0:
            f.write("EXTRA ROWS:\n")
            for row in result.extra_row_details[:10]:
                f.write(f"  {row}\n")
            f.write("\n")

    print(f"Report saved to: {output_file}")

# Example
# generate_comparison_report(result, 'validation_report.txt')

print("="*80)
print("METHOD 6: Report Generation")
print("="*80)
print("Code:")
print("  generate_comparison_report(result, 'report.txt')")
print()

print("="*80)
print("ALL USAGE METHODS DEMONSTRATED")
print("="*80)
