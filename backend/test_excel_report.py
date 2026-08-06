"""
Test Excel Report Generation
"""

import pandas as pd
from audit_framework_v2 import EnterpriseValidator, ValidationConfig
from audit_framework_v2.reporters.excel_reporter import EnterpriseExcelReporter

print("="*80)
print("TESTING EXCEL REPORT GENERATION")
print("="*80)

# Create test data with various scenarios
source = pd.DataFrame({
    'ID': [1, 2, 3, 4, 5],
    'Name': ['John Smith', 'Mike Johnson', 'David Brown', 'Sarah White', 'Tom Black'],
    'Amount': [100, 200, 300, 400, 500],
    'Status': ['Active', 'Active', 'Inactive', 'Active', 'Active']
})

# Target: reordered + case difference + extra row + missing row
target = pd.DataFrame({
    'ID': [2, 1, 4, 5, 6],
    'Name': ['Mike Johnson', 'john smith', 'Sarah White', 'Tom Black', 'Jane Gray'],  # john smith = case diff
    'Amount': [200, 100, 400, 500, 600],
    'Status': ['Active', 'Active', 'Active', 'Active', 'Active']
})

print("\nSource: 5 rows")
print(source)
print("\nTarget: 5 rows (reordered, 1 case diff, 1 missing, 1 extra)")
print(target)

# Validate
print("\nRunning validation...")
validator = EnterpriseValidator(source, target)
result = validator.validate()

print(f"\nResults:")
print(f"  Exact matches: {result.stats['exact_matches']}")
print(f"  Warning matches: {result.stats['warning_matches']}")
print(f"  Missing rows: {result.stats['missing_rows']}")
print(f"  Extra rows: {result.stats['extra_rows']}")

# Generate Excel report
print("\nGenerating Excel report...")
reporter = EnterpriseExcelReporter()
report_path = "TEST_AUDIT_REPORT.xlsx"
reporter.generate(result, report_path)

print(f"\n[SUCCESS] Report generated: {report_path}")
print("\nOpen the Excel file to see:")
print("  1. Summary Dashboard")
print("  2. Column Mapping")
print("  3. Exact Matches")
print("  4. Warning Matches")
print("  5. Missing Rows")
print("  6. Extra Rows")
print("  7. Duplicate Analysis")
print("  8. Statistics")
print("\n" + "="*80)
