"""
Test script for the new validation framework.

Compares framework results against current working validator.
"""

import pandas as pd
import sys
from pathlib import Path

# Add framework to path
sys.path.insert(0, str(Path(__file__).parent))

from framework import DataValidator, ValidationConfig
from framework.config.validation_config import MatchingStrategy, NullHandlingMode


def test_basic_exact_matching():
    """Test 1: Basic exact matching with small dataset"""
    print("\n" + "="*80)
    print("TEST 1: Basic Exact Matching")
    print("="*80)

    # Create test data
    source = pd.DataFrame({
        'ID': [1, 2, 3, 4, 5],
        'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'Age': [25, 30, 35, 40, 45],
        'Score': [85.5, 90.0, 88.5, 92.0, 87.5]
    })

    target = pd.DataFrame({
        'ID': [1, 2, 3, 4, 5],
        'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
        'Age': [25, 30, 35, 40, 45],
        'Score': [85.5, 90.0, 88.5, 92.0, 87.5]
    })

    config = ValidationConfig.for_exact_comparison()
    validator = DataValidator(source, target, config=config)
    result = validator.validate()

    print(f"\nResult: {'PASS' if result.is_identical else 'FAIL'}")
    print(f"Expected: All identical")
    print(f"Got: {result.summary}")

    return result.is_identical


def test_fuzzy_matching_with_reordering():
    """Test 2: Fuzzy matching with row reordering"""
    print("\n" + "="*80)
    print("TEST 2: Fuzzy Matching with Row Reordering")
    print("="*80)

    source = pd.DataFrame({
        'Month': ['Jan', 'Feb', 'Mar'],
        'Sales': [100, 200, 300],
        'Profit': [10, 20, 30]
    })

    # Same data, different order
    target = pd.DataFrame({
        'Month': ['Mar', 'Jan', 'Feb'],
        'Sales': [300, 100, 200],
        'Profit': [30, 10, 20]
    })

    config = ValidationConfig(
        matching=ValidationConfig.default().matching
    )
    config.matching.strategy = MatchingStrategy.FUZZY

    validator = DataValidator(source, target, config=config)
    result = validator.validate()

    print(f"\nResult: {'PASS' if result.is_identical else 'FAIL'}")
    print(f"Expected: All matched despite reordering")
    print(f"Got: {result.summary}")

    return result.analysis['identical_rows'] == 3


def test_numeric_normalization():
    """Test 3: Numeric normalization (45 vs 45.0)"""
    print("\n" + "="*80)
    print("TEST 3: Numeric Normalization (45 vs 45.0)")
    print("="*80)

    source = pd.DataFrame({
        'Value': [45, 100, 200]
    })

    target = pd.DataFrame({
        'Value': [45.0, 100.0, 200.0]
    })

    config = ValidationConfig.default()
    validator = DataValidator(source, target, config=config)
    result = validator.validate()

    print(f"\nResult: {'PASS' if result.is_identical else 'FAIL'}")
    print(f"Expected: All identical (45 = 45.0)")
    print(f"Got: {result.summary}")

    return result.is_identical


def test_blank_vs_zero():
    """Test 4: Blank vs Zero handling"""
    print("\n" + "="*80)
    print("TEST 4: Blank vs Zero (STRICT mode)")
    print("="*80)

    source = pd.DataFrame({
        'Col1': ['', '', ''],
        'Col2': [1, 2, 3]
    })

    target = pd.DataFrame({
        'Col1': [0, 0, 0],
        'Col2': [1, 2, 3]
    })

    config = ValidationConfig.default()
    config.normalization.null_handling = NullHandlingMode.STRICT

    validator = DataValidator(source, target, config=config)
    result = validator.validate()

    print(f"\nResult: {'[OK] PASS' if result.analysis['rows_with_differences'] == 3 else '[FAIL] FAIL'}")
    print(f"Expected: 3 rows with differences (blank ≠ 0)")
    print(f"Got: {result.summary}")

    return result.analysis['rows_with_differences'] == 3


def test_difference_patterns():
    """Test 5: Difference pattern detection"""
    print("\n" + "="*80)
    print("TEST 5: Pattern Detection (blank→0)")
    print("="*80)

    source = pd.DataFrame({
        'A': ['', '', '', 'X'],
        'B': [1, 2, 3, 4],
        'C': ['', '', '', 'Y']
    })

    target = pd.DataFrame({
        'A': [0, 0, 0, 'X'],
        'B': [1, 2, 3, 4],
        'C': [0, 0, 0, 'Y']
    })

    config = ValidationConfig.default()
    validator = DataValidator(source, target, config=config)
    result = validator.validate()

    # Check if blank_to_zero pattern is detected
    has_blank_to_zero = any(
        p['pattern'] == 'blank_to_zero'
        for p in result.patterns
    )

    print(f"\nResult: {'[OK] PASS' if has_blank_to_zero else '[FAIL] FAIL'}")
    print(f"Expected: Detect blank→zero pattern")
    print(f"Patterns found: {[p['pattern'] for p in result.patterns]}")

    return has_blank_to_zero


def test_key_based_matching():
    """Test 6: Key-based matching"""
    print("\n" + "="*80)
    print("TEST 6: Key-Based Matching")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 2, 3],
        'Name': ['Alice', 'Bob', 'Charlie'],
        'Score': [85, 90, 88]
    })

    # Different order, but same IDs
    target = pd.DataFrame({
        'ID': [3, 1, 2],
        'Name': ['Charlie', 'Alice', 'Bob'],
        'Score': [88, 85, 90]
    })

    from framework.config.validation_config import MatchingConfig
    config = ValidationConfig(
        matching=MatchingConfig(
            strategy=MatchingStrategy.KEY_BASED,
            key_columns=['ID']
        )
    )

    validator = DataValidator(source, target, config=config)
    result = validator.validate()

    print(f"\nResult: {'PASS' if result.is_identical else 'FAIL'}")
    print(f"Expected: All matched by ID key")
    print(f"Got: {result.summary}")

    return result.is_identical


def run_all_tests():
    """Run all framework tests"""
    print("\n" + "="*80)
    print("VALIDATION FRAMEWORK TEST SUITE")
    print("="*80)

    tests = [
        ("Basic Exact Matching", test_basic_exact_matching),
        ("Fuzzy Matching with Reordering", test_fuzzy_matching_with_reordering),
        ("Numeric Normalization", test_numeric_normalization),
        ("Blank vs Zero", test_blank_vs_zero),
        ("Pattern Detection", test_difference_patterns),
        ("Key-Based Matching", test_key_based_matching)
    ]

    results = []
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed, None))
        except Exception as e:
            print(f"\n[FAIL] EXCEPTION: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False, str(e)))

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    passed_count = sum(1 for _, passed, _ in results if passed)
    total_count = len(results)

    for test_name, passed, error in results:
        status = "[OK] PASS" if passed else "[FAIL] FAIL"
        print(f"{status:8} {test_name}")
        if error:
            print(f"         Error: {error}")

    print()
    print(f"Passed: {passed_count}/{total_count}")
    print("="*80)

    return passed_count == total_count


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
