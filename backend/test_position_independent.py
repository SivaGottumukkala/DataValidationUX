"""
Test Position Independent Validation

Demonstrates unordered row comparison with various scenarios
"""

import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.validators.position_independent_validator import validate_dataframes_unordered


def test_scenario_1_perfect_match_different_order():
    """
    SCENARIO 1: Same data, different order
    Expected: PASS
    """
    print("\n" + "="*80)
    print("TEST 1: Perfect Match with Different Sort Order")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 2, 3],
        'Name': ['John', 'Smith', 'David'],
        'Salary': [1000, 2000, 3000]
    })

    target = pd.DataFrame({
        'ID': [3, 1, 2],
        'Name': ['David', 'John', 'Smith'],
        'Salary': [3000, 1000, 2000]
    })

    print("\nSource:")
    print(source)
    print("\nTarget:")
    print(target)

    result = validate_dataframes_unordered(source, target)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")
    print(f"Missing: {result.missing_rows}")
    print(f"Extra: {result.extra_rows}")

    assert result.status == "PASS", "Should PASS - same data, different order"
    print("\n✓ TEST PASSED")


def test_scenario_2_missing_rows():
    """
    SCENARIO 2: Target missing some rows
    Expected: FAIL with missing rows detected
    """
    print("\n" + "="*80)
    print("TEST 2: Missing Rows in Target")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 2, 3, 4],
        'Name': ['John', 'Smith', 'David', 'Emma'],
        'Salary': [1000, 2000, 3000, 4000]
    })

    target = pd.DataFrame({
        'ID': [1, 2],
        'Name': ['John', 'Smith'],
        'Salary': [1000, 2000]
    })

    print("\nSource: 4 rows")
    print(source)
    print("\nTarget: 2 rows")
    print(target)

    result = validate_dataframes_unordered(source, target)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")
    print(f"Missing: {result.missing_rows}")
    print(f"Extra: {result.extra_rows}")

    print("\nMissing row details:")
    for row in result.missing_row_details:
        print(f"  {row}")

    assert result.status == "FAIL", "Should FAIL - 2 rows missing"
    assert result.missing_rows == 2, "Should have 2 missing rows"
    print("\n✓ TEST PASSED")


def test_scenario_3_extra_rows():
    """
    SCENARIO 3: Target has extra rows
    Expected: FAIL with extra rows detected
    """
    print("\n" + "="*80)
    print("TEST 3: Extra Rows in Target")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 2],
        'Name': ['John', 'Smith'],
        'Salary': [1000, 2000]
    })

    target = pd.DataFrame({
        'ID': [1, 2, 3, 4],
        'Name': ['John', 'Smith', 'David', 'Emma'],
        'Salary': [1000, 2000, 3000, 4000]
    })

    print("\nSource: 2 rows")
    print(source)
    print("\nTarget: 4 rows")
    print(target)

    result = validate_dataframes_unordered(source, target)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")
    print(f"Missing: {result.missing_rows}")
    print(f"Extra: {result.extra_rows}")

    print("\nExtra row details:")
    for row in result.extra_row_details:
        print(f"  {row}")

    assert result.status == "FAIL", "Should FAIL - 2 extra rows"
    assert result.extra_rows == 2, "Should have 2 extra rows"
    print("\n✓ TEST PASSED")


def test_scenario_4_duplicate_count_mismatch():
    """
    SCENARIO 4: Same rows but different duplicate counts
    Expected: FAIL with duplicate mismatch detected
    """
    print("\n" + "="*80)
    print("TEST 4: Duplicate Count Mismatch")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 1, 2],
        'Name': ['John', 'John', 'Smith'],
        'Salary': [1000, 1000, 2000]
    })

    target = pd.DataFrame({
        'ID': [1, 2, 2, 2],
        'Name': ['John', 'Smith', 'Smith', 'Smith'],
        'Salary': [1000, 2000, 2000, 2000]
    })

    print("\nSource (John appears 2x, Smith 1x):")
    print(source)
    print("\nTarget (John appears 1x, Smith 3x):")
    print(target)

    result = validate_dataframes_unordered(source, target)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")
    print(f"Duplicate Mismatches: {result.duplicate_mismatches}")

    print("\nDuplicate mismatch details:")
    for detail in result.duplicate_mismatch_details:
        print(f"  Row: {detail['row_content']}")
        print(f"  Source count: {detail['source_count']}, Target count: {detail['target_count']}")

    assert result.status == "FAIL", "Should FAIL - duplicate counts differ"
    assert result.duplicate_mismatches == 2, "Should have 2 duplicate mismatches"
    print("\n✓ TEST PASSED")


def test_scenario_5_case_insensitive():
    """
    SCENARIO 5: Case differences with case-insensitive matching
    Expected: PASS
    """
    print("\n" + "="*80)
    print("TEST 5: Case Insensitive Matching")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 2],
        'Name': ['JOHN', 'SMITH'],
        'City': ['New York', 'Los Angeles']
    })

    target = pd.DataFrame({
        'ID': [1, 2],
        'Name': ['john', 'smith'],
        'City': ['new york', 'los angeles']
    })

    print("\nSource (uppercase):")
    print(source)
    print("\nTarget (lowercase):")
    print(target)

    result = validate_dataframes_unordered(source, target, case_sensitive=False)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")

    assert result.status == "PASS", "Should PASS - case insensitive match"
    print("\n✓ TEST PASSED")


def test_scenario_6_whitespace_handling():
    """
    SCENARIO 6: Leading/trailing spaces
    Expected: PASS (spaces trimmed)
    """
    print("\n" + "="*80)
    print("TEST 6: Whitespace Handling")
    print("="*80)

    source = pd.DataFrame({
        'ID': [1, 2],
        'Name': ['John  ', '  Smith'],
        'City': ['New York', 'Los Angeles']
    })

    target = pd.DataFrame({
        'ID': [1, 2],
        'Name': ['John', 'Smith'],
        'City': ['New York', 'Los Angeles']
    })

    print("\nSource (with spaces):")
    print(source)
    print("\nTarget (trimmed):")
    print(target)

    result = validate_dataframes_unordered(source, target)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")

    assert result.status == "PASS", "Should PASS - spaces trimmed"
    print("\n✓ TEST PASSED")


def test_scenario_7_large_dataset():
    """
    SCENARIO 7: Large dataset performance test
    Expected: Fast execution (< 1 second for 10K rows)
    """
    print("\n" + "="*80)
    print("TEST 7: Large Dataset Performance (10,000 rows)")
    print("="*80)

    import numpy as np

    # Create 10K rows
    np.random.seed(42)
    n = 10000

    source = pd.DataFrame({
        'ID': range(n),
        'Name': [f'User_{i}' for i in range(n)],
        'Value': np.random.randint(1000, 9999, n),
        'Category': np.random.choice(['A', 'B', 'C'], n)
    })

    # Shuffle target
    target = source.sample(frac=1.0, random_state=42).reset_index(drop=True)

    print(f"\nSource: {len(source)} rows")
    print(f"Target: {len(target)} rows (shuffled)")

    result = validate_dataframes_unordered(source, target)

    print(f"\nResult: {result.status}")
    print(f"Matched: {result.matched_rows}")
    print(f"Execution time: {result.execution_time_seconds:.3f}s")

    assert result.status == "PASS", "Should PASS - same data, shuffled"
    assert result.execution_time_seconds < 2.0, "Should complete in < 2 seconds"
    print("\n✓ TEST PASSED")


def run_all_tests():
    """Run all test scenarios"""
    print("\n" + "="*80)
    print("POSITION INDEPENDENT VALIDATION - TEST SUITE")
    print("="*80)

    tests = [
        test_scenario_1_perfect_match_different_order,
        test_scenario_2_missing_rows,
        test_scenario_3_extra_rows,
        test_scenario_4_duplicate_count_mismatch,
        test_scenario_5_case_insensitive,
        test_scenario_6_whitespace_handling,
        test_scenario_7_large_dataset
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"\n✗ TEST FAILED: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"\n✗ TEST ERROR: {str(e)}")
            failed += 1

    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Passed: {passed}/{len(tests)}")
    print(f"Failed: {failed}/{len(tests)}")

    if failed == 0:
        print("\n✓✓✓ ALL TESTS PASSED ✓✓✓")
    else:
        print(f"\n✗✗✗ {failed} TESTS FAILED ✗✗✗")

    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
