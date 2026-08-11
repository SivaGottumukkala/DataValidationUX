"""
Quick test of audit framework
"""

import pandas as pd
from audit_framework import AuditValidator, AuditConfig

# Test 1: Position-independent matching
print("TEST 1: Position-Independent Row Matching")
print("="*60)

source = pd.DataFrame({
    'Name': ['John', 'Mike', 'David'],
    'Amount': [100, 200, 300],
    'Status': ['Active', 'Active', 'Inactive']
})

# Target has rows in different order + extra row
target = pd.DataFrame({
    'Name': ['Mike', 'David', 'John', 'Sarah'],
    'Amount': [200, 300, 100, 400],
    'Status': ['Active', 'Inactive', 'Active', 'Active']
})

print("Source:")
print(source)
print("\nTarget:")
print(target)

validator = AuditValidator(source, target)
result = validator.validate()

print(f"\nExact matches: {result.stats['exact_matches']}")
print(f"Missing rows: {result.stats['missing_rows']}")
print(f"Extra rows: {result.stats['extra_rows']}")

# Test 2: Case difference warning
print("\n\nTEST 2: Case Difference Warning")
print("="*60)

source2 = pd.DataFrame({
    'Name': ['John Smith'],
    'City': ['New York']
})

target2 = pd.DataFrame({
    'Name': ['john smith'],  # Case difference
    'City': ['New York']
})

print("Source:")
print(source2)
print("\nTarget:")
print(target2)

validator2 = AuditValidator(source2, target2)
result2 = validator2.validate()

print(f"\nExact matches: {result2.stats['exact_matches']}")
print(f"Warning matches: {result2.stats['warning_matches']}")

if result2.warning_matches:
    for warning in result2.warning_matches[0]['warnings']:
        print(f"  WARNING: {warning['type']} in column '{warning['column']}'")
        print(f"    Source: {warning['source_value']}")
        print(f"    Target: {warning['target_value']}")

# Test 3: Column name fuzzy matching
print("\n\nTEST 3: Fuzzy Column Name Matching")
print("="*60)

source3 = pd.DataFrame({
    'Customer_Name': ['John'],
    'Order_Amount': [100]
})

target3 = pd.DataFrame({
    'CUSTOMER NAME': ['John'],  # Different format
    'ORDER AMOUNT': [100]
})

print("Source columns:", list(source3.columns))
print("Target columns:", list(target3.columns))

validator3 = AuditValidator(source3, target3)
result3 = validator3.validate()

print(f"\nColumns mapped: {result3.stats['columns_mapped']}")
for detail in result3.column_mapping['mapping_details']:
    if detail['status'] != 'unmapped_source' and detail['status'] != 'unmapped_target':
        print(f"  '{detail['source']}' -> '{detail['target']}' (score: {detail['score']:.2f}, {detail['status']})")

print(f"\nExact matches: {result3.stats['exact_matches']}")

print("\n" + "="*60)
print("ALL TESTS COMPLETE")
print("="*60)
