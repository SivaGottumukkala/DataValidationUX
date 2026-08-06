"""
Test Advanced Features:
- Tolerance configuration
- Multi-sheet validation
"""

import pandas as pd
from audit_framework_v2.tolerance import ToleranceConfig, ToleranceValidator, TolerancePresets
from audit_framework_v2.multi_sheet import MultiSheetValidator

def test_tolerance_absolute():
    """Test absolute tolerance"""
    print("\n" + "="*80)
    print("TEST: Absolute Tolerance (±0.01)")
    print("="*80)

    # Create tolerance config
    tolerance = ToleranceConfig(absolute_tolerance=0.01)
    validator = ToleranceValidator(tolerance)

    # Test cases
    test_cases = [
        (100.00, 100.00, True, "Exact match"),
        (100.00, 100.005, True, "Within ±0.01"),
        (100.00, 100.01, True, "At boundary"),
        (100.00, 100.02, False, "Outside ±0.01"),
        (100, 100.00, True, "Int vs float"),
    ]

    passed = 0
    for val1, val2, expected, desc in test_cases:
        matches, reason = tolerance.values_match(val1, val2, 'Amount')
        status = "PASS" if matches == expected else "FAIL"
        print(f"  {desc}: {val1} vs {val2} = {matches} [{status}]")
        if matches == expected:
            passed += 1

    print(f"\n{passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)


def test_tolerance_relative():
    """Test relative tolerance"""
    print("\n" + "="*80)
    print("TEST: Relative Tolerance (±1%)")
    print("="*80)

    # ±1% relative
    tolerance = ToleranceConfig(relative_tolerance=0.01)
    validator = ToleranceValidator(tolerance)

    test_cases = [
        (100.00, 100.50, True, "0.5% difference"),
        (100.00, 101.00, True, "1% difference"),
        (100.00, 102.00, False, "2% difference"),
        (1000.00, 1009.00, True, "0.9% on larger value"),
    ]

    passed = 0
    for val1, val2, expected, desc in test_cases:
        matches, reason = tolerance.values_match(val1, val2, 'Amount')
        status = "PASS" if matches == expected else "FAIL"
        print(f"  {desc}: {val1} vs {val2} = {matches} [{status}]")
        if matches == expected:
            passed += 1

    print(f"\n{passed}/{len(test_cases)} tests passed")
    return passed == len(test_cases)


def test_tolerance_presets():
    """Test preset configurations"""
    print("\n" + "="*80)
    print("TEST: Tolerance Presets")
    print("="*80)

    presets = [
        ("Financial", TolerancePresets.financial(), 10.005, 10.00, True),
        ("Percentage", TolerancePresets.percentage(), 50.05, 50.00, True),
        ("Integer", TolerancePresets.integer(), 100.5, 100, True),
        ("Strict", TolerancePresets.strict(), 100.01, 100.00, False),
    ]

    passed = 0
    for name, config, val1, val2, expected in presets:
        matches, reason = config.values_match(val1, val2)
        status = "PASS" if matches == expected else "FAIL"
        print(f"  {name}: {val1} vs {val2} = {matches} [{status}]")
        if matches == expected:
            passed += 1

    print(f"\n{passed}/{len(presets)} presets passed")
    return passed == len(presets)


def test_multi_sheet_basic():
    """Test multi-sheet validation"""
    print("\n" + "="*80)
    print("TEST: Multi-Sheet Validation")
    print("="*80)

    # Create multi-sheet Excel files
    with pd.ExcelWriter('test_multi_source.xlsx', engine='openpyxl') as writer:
        pd.DataFrame({'A': [1, 2, 3], 'B': [10, 20, 30]}).to_excel(writer, sheet_name='Sheet1', index=False)
        pd.DataFrame({'X': [100, 200], 'Y': [1000, 2000]}).to_excel(writer, sheet_name='Sheet2', index=False)

    with pd.ExcelWriter('test_multi_target.xlsx', engine='openpyxl') as writer:
        pd.DataFrame({'A': [1, 2, 3], 'B': [10, 20, 30]}).to_excel(writer, sheet_name='Sheet1', index=False)
        pd.DataFrame({'X': [100, 200], 'Y': [1000, 2000]}).to_excel(writer, sheet_name='Sheet2', index=False)

    # Validate
    validator = MultiSheetValidator(
        source_path='test_multi_source.xlsx',
        target_path='test_multi_target.xlsx'
    )

    results = validator.validate_all_sheets(verbose=True)

    # Check results
    assert len(results) == 2, f"Expected 2 sheets, got {len(results)}"

    all_pass = all(
        r.result and r.result.stats['validation_percentage'] == 100.0
        for r in results
    )

    print(f"\n[{'PASS' if all_pass else 'FAIL'}] All sheets validated correctly")

    # Cleanup
    import os
    os.remove('test_multi_source.xlsx')
    os.remove('test_multi_target.xlsx')

    return all_pass


def test_multi_sheet_fuzzy_names():
    """Test fuzzy sheet name matching"""
    print("\n" + "="*80)
    print("TEST: Fuzzy Sheet Name Matching")
    print("="*80)

    # Create with different sheet names
    with pd.ExcelWriter('test_fuzzy_source.xlsx', engine='openpyxl') as writer:
        pd.DataFrame({'A': [1, 2]}).to_excel(writer, sheet_name='Monthly_Report', index=False)
        pd.DataFrame({'B': [3, 4]}).to_excel(writer, sheet_name='Daily-Data', index=False)

    with pd.ExcelWriter('test_fuzzy_target.xlsx', engine='openpyxl') as writer:
        pd.DataFrame({'A': [1, 2]}).to_excel(writer, sheet_name='Monthly Report', index=False)  # Space instead of underscore
        pd.DataFrame({'B': [3, 4]}).to_excel(writer, sheet_name='Daily Data', index=False)  # Space instead of hyphen

    # Validate
    validator = MultiSheetValidator(
        source_path='test_fuzzy_source.xlsx',
        target_path='test_fuzzy_target.xlsx'
    )

    # Check sheet matching
    pairs = validator.match_sheets()
    print(f"\nMatched {len(pairs)} sheet pairs:")
    for src, tgt in pairs:
        print(f"  '{src}' <-> '{tgt}'")

    assert len(pairs) == 2, f"Expected 2 matched pairs, got {len(pairs)}"

    results = validator.validate_all_sheets(verbose=False)

    all_pass = all(
        r.result and r.result.stats['validation_percentage'] == 100.0
        for r in results
    )

    print(f"\n[{'PASS' if all_pass else 'FAIL'}] Fuzzy sheet matching works")

    # Cleanup
    import os
    os.remove('test_fuzzy_source.xlsx')
    os.remove('test_fuzzy_target.xlsx')

    return all_pass


if __name__ == '__main__':
    print("="*80)
    print("ADVANCED FEATURES TESTING")
    print("="*80)

    tests = [
        ("Absolute Tolerance", test_tolerance_absolute),
        ("Relative Tolerance", test_tolerance_relative),
        ("Tolerance Presets", test_tolerance_presets),
        ("Multi-Sheet Basic", test_multi_sheet_basic),
        ("Multi-Sheet Fuzzy Names", test_multi_sheet_fuzzy_names),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"\n[PASS] {name}")
            else:
                failed += 1
                print(f"\n[FAIL] {name}")
        except Exception as e:
            failed += 1
            print(f"\n[ERROR] {name}: {str(e)}")

    print("\n" + "="*80)
    print(f"ADVANCED FEATURES TESTING COMPLETE")
    print(f"Passed: {passed}/{len(tests)}")
    print(f"Failed: {failed}/{len(tests)}")
    print("="*80)
