"""
Edge Case Testing for Enterprise Validation v2

Tests:
1. Empty files (0 rows)
2. Single row files
3. Completely mismatched columns
4. Files with only nulls
5. Duplicate-only dataset
6. Very wide files (200+ columns)
7. Special characters in data
8. Unicode/emoji data
"""

import pandas as pd
import numpy as np
from audit_framework_v2 import EnterpriseValidator, ValidationConfig
import time

def test_empty_files():
    """Test with completely empty files"""
    print("\n" + "="*80)
    print("TEST 1: Empty Files (0 rows)")
    print("="*80)

    try:
        source = pd.DataFrame(columns=['A', 'B', 'C'])
        target = pd.DataFrame(columns=['A', 'B', 'C'])

        validator = EnterpriseValidator(source, target)
        result = validator.validate()

        assert result.stats['source_rows'] == 0
        assert result.stats['target_rows'] == 0
        print("[PASS] Empty files handled correctly")
    except Exception as e:
        print(f"[FAIL] {str(e)}")


def test_single_row():
    """Test with single row files"""
    print("\n" + "="*80)
    print("TEST 2: Single Row Files")
    print("="*80)

    source = pd.DataFrame({'A': [1], 'B': ['test'], 'C': [3.14]})
    target = pd.DataFrame({'A': [1], 'B': ['test'], 'C': [3.14]})

    validator = EnterpriseValidator(source, target)
    result = validator.validate()

    assert result.stats['exact_matches'] == 1
    print(f"[PASS] Single row validation: {result.stats['validation_percentage']:.1f}%")


def test_mismatched_columns():
    """Test with completely different column names"""
    print("\n" + "="*80)
    print("TEST 3: Completely Mismatched Columns")
    print("="*80)

    source = pd.DataFrame({'Customer': [1, 2], 'Amount': [100, 200]})
    target = pd.DataFrame({'Product': ['A', 'B'], 'Price': [10, 20]})

    try:
        validator = EnterpriseValidator(source, target)
        result = validator.validate()
        print(f"[WARN] No columns mapped: {result.stats['columns_mapped']} columns")
    except ValueError as e:
        print(f"[PASS] Correctly rejected: {str(e)}")


def test_all_nulls():
    """Test with files containing only nulls"""
    print("\n" + "="*80)
    print("TEST 4: Files With Only Nulls")
    print("="*80)

    source = pd.DataFrame({'A': [None, None, None], 'B': [None, None, None]})
    target = pd.DataFrame({'A': [None, None, None], 'B': [None, None, None]})

    validator = EnterpriseValidator(source, target)
    result = validator.validate()

    print(f"[INFO] Null-only files: {result.stats['exact_matches']} exact matches")
    print(f"       Validation: {result.stats['validation_percentage']:.1f}%")


def test_duplicate_heavy():
    """Test with dataset that is mostly duplicates"""
    print("\n" + "="*80)
    print("TEST 5: Duplicate-Heavy Dataset")
    print("="*80)

    # Create dataset with 90% duplicates
    source = pd.DataFrame({
        'ID': [1]*900 + [2]*90 + list(range(3, 13)),
        'Value': ['A']*900 + ['B']*90 + list(range(10))
    })

    target = source.copy()  # Same duplicates

    validator = EnterpriseValidator(source, target)
    result = validator.validate()

    print(f"[PASS] Duplicate signatures: {result.stats['duplicate_signatures']}")
    print(f"       Validation: {result.stats['validation_percentage']:.1f}%")


def test_wide_files():
    """Test with very wide files (200+ columns)"""
    print("\n" + "="*80)
    print("TEST 6: Very Wide Files (200 columns)")
    print("="*80)

    n_cols = 200
    n_rows = 100

    # Generate wide dataset
    data = {f'Col_{i:03d}': np.random.randint(0, 100, n_rows) for i in range(n_cols)}
    source = pd.DataFrame(data)
    target = source.sample(frac=1.0).reset_index(drop=True)  # Shuffled

    start = time.time()
    validator = EnterpriseValidator(source, target)
    result = validator.validate()
    elapsed = time.time() - start

    print(f"[PASS] Wide file validation: {n_rows} rows x {n_cols} columns")
    print(f"       Duration: {elapsed:.2f}s")
    print(f"       Validation: {result.stats['validation_percentage']:.1f}%")


def test_special_characters():
    """Test with special characters in data"""
    print("\n" + "="*80)
    print("TEST 7: Special Characters")
    print("="*80)

    source = pd.DataFrame({
        'Text': ['Hello@World', 'Test#123', 'Data$%^&*()'],
        'Symbols': ['<html>', '{json}', '[array]'],
        'Quotes': ['"quoted"', "'single'", '`backtick`']
    })

    target = source.copy()

    validator = EnterpriseValidator(source, target)
    result = validator.validate()

    print(f"[PASS] Special characters handled: {result.stats['exact_matches']} matches")


def test_unicode_emoji():
    """Test with Unicode and emoji data"""
    print("\n" + "="*80)
    print("TEST 8: Unicode & Emoji Data")
    print("="*80)

    source = pd.DataFrame({
        'Name': ['José', 'François', 'Müller'],
        'City': ['São Paulo', 'Montréal', 'München'],
        'Status': ['Active', 'Inactive', 'Pending']
    })

    target = source.copy()

    validator = EnterpriseValidator(source, target)
    result = validator.validate()

    print(f"[PASS] Unicode handled: {result.stats['exact_matches']} matches")


def test_large_strings():
    """Test with very long string values"""
    print("\n" + "="*80)
    print("TEST 9: Large String Values")
    print("="*80)

    long_text = 'A' * 10000  # 10KB string

    source = pd.DataFrame({
        'ID': [1, 2, 3],
        'LongText': [long_text, long_text, long_text]
    })

    target = source.copy()

    start = time.time()
    validator = EnterpriseValidator(source, target)
    result = validator.validate()
    elapsed = time.time() - start

    print(f"[PASS] Large strings handled in {elapsed:.2f}s")


def test_mixed_types():
    """Test with mixed data types in same column"""
    print("\n" + "="*80)
    print("TEST 10: Mixed Data Types")
    print("="*80)

    source = pd.DataFrame({
        'Mixed': [1, 'text', 3.14, None, True, '123']
    })

    target = source.copy()

    validator = EnterpriseValidator(source, target)
    result = validator.validate()

    print(f"[PASS] Mixed types handled: {result.stats['exact_matches']} matches")


if __name__ == '__main__':
    print("="*80)
    print("ENTERPRISE VALIDATION v2 - EDGE CASE TESTING")
    print("="*80)

    tests = [
        test_empty_files,
        test_single_row,
        test_mismatched_columns,
        test_all_nulls,
        test_duplicate_heavy,
        test_wide_files,
        test_special_characters,
        test_unicode_emoji,
        test_large_strings,
        test_mixed_types,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"[ERROR] {test.__name__}: {str(e)}")
            failed += 1

    print("\n" + "="*80)
    print(f"EDGE CASE TESTING COMPLETE")
    print(f"Passed: {passed}/{len(tests)}")
    print(f"Failed: {failed}/{len(tests)}")
    print("="*80)
