"""
Performance test: Compare vectorized vs non-vectorized matchers
"""

import time
import pandas as pd
import numpy as np
from framework.core.matchers import ExactMatcher, FuzzyMatcher
from framework.core.normalizers import create_normalizers_from_config
from framework.config.validation_config import ValidationConfig

# Create test data
print("Creating test data...")
np.random.seed(42)

# 1000 rows, 10 columns
data = {
    f'col_{i}': np.random.choice(['A', 'B', 'C', 'D', 'E'], 1000)
    for i in range(10)
}

source_df = pd.DataFrame(data)
target_df = source_df.copy()

# Make 10% of target rows slightly different (for fuzzy matching)
for i in range(100):
    idx = np.random.randint(0, 1000)
    col = f'col_{np.random.randint(0, 10)}'
    target_df.at[idx, col] = 'X'

print(f"Source: {len(source_df)} rows, {len(source_df.columns)} columns")
print(f"Target: {len(target_df)} rows, {len(target_df.columns)} columns")
print()

# Setup
compare_columns = list(source_df.columns)
column_mapping = {col: col for col in compare_columns}

config = ValidationConfig.default()
normalizers = create_normalizers_from_config(config.normalization)

# Test 1: ExactMatcher (vectorized)
print("=" * 80)
print("TEST 1: ExactMatcher (VECTORIZED)")
print("=" * 80)

matcher = ExactMatcher(normalizers)

start = time.time()
result = matcher.match(source_df, target_df, compare_columns, column_mapping)
elapsed = time.time() - start

print(f"Time: {elapsed:.3f}s")
print(f"Matched pairs: {len(result['matched_pairs'])}")
print(f"Unmatched source: {len(result['unmatched_source'])}")
print(f"Unmatched target: {len(result['unmatched_target'])}")
print()

# Test 2: FuzzyMatcher (optimized with exact first pass)
print("=" * 80)
print("TEST 2: FuzzyMatcher (OPTIMIZED - exact first, then fuzzy)")
print("=" * 80)

matcher = FuzzyMatcher(threshold=0.70, normalizers=normalizers)

start = time.time()
result = matcher.match(source_df, target_df, compare_columns, column_mapping)
elapsed = time.time() - start

print(f"Time: {elapsed:.3f}s")
print(f"Matched pairs: {len(result['matched_pairs'])}")
print(f"Unmatched source: {len(result['unmatched_source'])}")
print(f"Unmatched target: {len(result['unmatched_target'])}")
print()

# Test 3: Larger dataset (5000 rows)
print("=" * 80)
print("TEST 3: ExactMatcher with 5000 rows")
print("=" * 80)

large_data = {
    f'col_{i}': np.random.choice(['A', 'B', 'C', 'D', 'E'], 5000)
    for i in range(10)
}

large_source = pd.DataFrame(large_data)
large_target = large_source.copy()

print(f"Source: {len(large_source)} rows, {len(large_source.columns)} columns")
print(f"Target: {len(large_target)} rows, {len(large_target.columns)} columns")

matcher = ExactMatcher(normalizers)

start = time.time()
result = matcher.match(large_source, large_target, compare_columns, column_mapping)
elapsed = time.time() - start

print(f"Time: {elapsed:.3f}s")
print(f"Matched pairs: {len(result['matched_pairs'])}")
print()

print("=" * 80)
print("PERFORMANCE TEST COMPLETE")
print("=" * 80)
print()
print("Expected results:")
print("  - ExactMatcher (1000 rows): < 0.1s")
print("  - FuzzyMatcher (1000 rows): < 1.0s (exact pass is fast, fuzzy only on unmatched)")
print("  - ExactMatcher (5000 rows): < 0.5s")
print()
print("If times are much higher, vectorization may not be working correctly.")
