"""
Create large test files for performance testing
"""

import pandas as pd
import numpy as np

print("Creating large test files...")

# Create 50,000 row dataset
np.random.seed(42)
n_rows = 50000

source = pd.DataFrame({
    'Customer_ID': range(1, n_rows + 1),
    'Customer_Name': [f'Customer {i:05d}' for i in range(1, n_rows + 1)],
    'Email': [f'customer{i:05d}@example.com' for i in range(1, n_rows + 1)],
    'Amount': np.random.randint(100, 10000, n_rows),
    'Status': np.random.choice(['Active', 'Inactive', 'Pending'], n_rows),
    'Region': np.random.choice(['North', 'South', 'East', 'West'], n_rows),
    'Product': np.random.choice(['ProductA', 'ProductB', 'ProductC', 'ProductD'], n_rows),
    'Quantity': np.random.randint(1, 100, n_rows),
    'Price': np.random.uniform(10.0, 500.0, n_rows).round(2),
})

print(f"Created source: {len(source):,} rows x {len(source.columns)} columns")

# Create target by shuffling source
target = source.sample(frac=1.0, random_state=123).reset_index(drop=True)

# Change case on 5% of customer names (warning matches)
case_count = int(len(target) * 0.05)
case_indices = np.random.choice(len(target), size=case_count, replace=False)
for idx in case_indices:
    target.at[idx, 'Customer_Name'] = target.at[idx, 'Customer_Name'].lower()

# Remove 1% of rows (missing rows)
remove_count = int(len(target) * 0.01)
remove_indices = np.random.choice(len(target), size=remove_count, replace=False)
target = target.drop(remove_indices).reset_index(drop=True)

# Add 1% extra rows
extra_count = 500
extra_rows = pd.DataFrame({
    'Customer_ID': range(n_rows + 1, n_rows + extra_count + 1),
    'Customer_Name': [f'Extra Customer {i:05d}' for i in range(1, extra_count + 1)],
    'Email': [f'extra{i:05d}@example.com' for i in range(1, extra_count + 1)],
    'Amount': np.random.randint(100, 10000, extra_count),
    'Status': np.random.choice(['Active', 'Inactive', 'Pending'], extra_count),
    'Region': np.random.choice(['North', 'South', 'East', 'West'], extra_count),
    'Product': np.random.choice(['ProductA', 'ProductB', 'ProductC', 'ProductD'], extra_count),
    'Quantity': np.random.randint(1, 100, extra_count),
    'Price': np.random.uniform(10.0, 500.0, extra_count).round(2),
})

target = pd.concat([target, extra_rows], ignore_index=True)

# Rename columns in target (fuzzy matching test)
target.rename(columns={
    'Customer_ID': 'CUSTOMER ID',
    'Customer_Name': 'CUSTOMER NAME',
    'Email': 'EMAIL ADDRESS'
}, inplace=True)

print(f"Created target: {len(target):,} rows x {len(target.columns)} columns")

# Save files
print("\nSaving files...")
source.to_csv('large_source.csv', index=False)
target.to_csv('large_target.csv', index=False)

print("\nCompleted:")
print(f"  large_source.csv - {len(source):,} rows")
print(f"  large_target.csv - {len(target):,} rows")
print("\nExpected results:")
print(f"  ~{len(source) - case_count - remove_count:,} exact matches")
print(f"  ~{case_count:,} warning matches (case differences)")
print(f"  ~{remove_count:,} missing rows")
print(f"  ~{extra_count:,} extra rows")
print("\nTest command:")
print("  python validate_v2.py large_source.csv large_target.csv --config fast")
