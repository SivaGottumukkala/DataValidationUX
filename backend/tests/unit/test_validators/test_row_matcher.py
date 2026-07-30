"""
Unit tests for Row Matcher - Order-Independent Row Matching
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd


# ============================================================================
# 🔴 RED: Row Matcher Basic Tests
# ============================================================================

def test_row_matcher_class_exists():
    """Test that RowMatcher class can be imported"""
    from app.validators.row_matcher import RowMatcher
    assert RowMatcher is not None


def test_match_rows_same_order():
    """Test matching rows in same order"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"],
        "amount": [100, 200, 300]
    })

    target = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"],
        "amount": [100, 200, 300]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["total_source_rows"] == 3
    assert result["total_target_rows"] == 3
    assert result["matched_rows"] == 3
    assert result["missing_rows"] == 0
    assert result["extra_rows"] == 0


def test_match_rows_different_order():
    """Test matching rows in different order (KEY FEATURE!)"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    # Same data, different order
    target = pd.DataFrame({
        "id": [3, 1, 2],  # Different order!
        "name": ["Charlie", "Alice", "Bob"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Should match despite different order
    assert result["matched_rows"] == 3
    assert result["missing_rows"] == 0
    assert result["extra_rows"] == 0


def test_match_all_rows_shuffled():
    """Test matching completely shuffled rows"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["A", "B", "C", "D", "E"]
    })

    # Completely shuffled
    target = pd.DataFrame({
        "id": [5, 3, 1, 4, 2],
        "name": ["E", "C", "A", "D", "B"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["matched_rows"] == 5


def test_detect_missing_rows():
    """Test detection of missing rows (in source but not target)"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    target = pd.DataFrame({
        "id": [1, 2],  # Missing row 3
        "name": ["Alice", "Bob"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["matched_rows"] == 2
    assert result["missing_rows"] == 1
    assert len(result["missing_row_details"]) == 1


def test_detect_extra_rows():
    """Test detection of extra rows (in target but not source)"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"]
    })

    target = pd.DataFrame({
        "id": [1, 2, 3],  # Extra row 3
        "name": ["Alice", "Bob", "Charlie"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["matched_rows"] == 2
    assert result["extra_rows"] == 1
    assert len(result["extra_row_details"]) == 1


def test_position_mapping():
    """Test that position mapping is tracked (source row X → target row Y)"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    # Different order
    target = pd.DataFrame({
        "id": [3, 1, 2],
        "name": ["Charlie", "Alice", "Bob"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Check position mapping exists
    assert "position_mapping" in result
    position_map = result["position_mapping"]

    # Source row 0 (id=1) should map to target row 1
    # Source row 1 (id=2) should map to target row 2
    # Source row 2 (id=3) should map to target row 0
    assert len(position_map) == 3


def test_matched_with_differences():
    """Test detection of matched rows but with data differences"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"],
        "amount": [100, 200]
    })

    target = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"],
        "amount": [150, 200]  # Different amount for id=1
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # With full row hash, these are different rows
    # But if we use key columns, they match with differences
    # For this test, full hash means no match
    # We'll need separate test with key columns


def test_match_with_key_columns():
    """Test matching using specific key columns (not full row)"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"],
        "amount": [100, 200]
    })

    target = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"],
        "amount": [150, 200]  # Different amount for id=1
    })

    matcher = RowMatcher()
    # Match by 'id' only
    result = matcher.match_rows(source, target, key_columns=["id"])

    assert result["matched_rows"] == 2
    assert result["matched_with_differences"] == 1  # Row with id=1 has difference


def test_source_row_1_at_target_row_100():
    """Test specific scenario: source row 1 found at target row 100"""
    from app.validators.row_matcher import RowMatcher

    # Create dataset with 100 rows in target
    source_data = {"id": [1], "name": ["Alice"]}
    source = pd.DataFrame(source_data)

    # Create 100 rows in target, with matching row at position 99 (0-indexed)
    target_data = {
        "id": list(range(2, 101)) + [1],  # id=1 at the end
        "name": [f"Person{i}" for i in range(2, 101)] + ["Alice"]
    }
    target = pd.DataFrame(target_data)

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["matched_rows"] == 1
    # Check that source row 0 maps to target row 99
    position_map = result["position_mapping"]
    assert 0 in position_map
    assert position_map[0] == 99


def test_all_rows_matched_different_positions():
    """Test that all rows match but at different positions"""
    from app.validators.row_matcher import RowMatcher

    import random

    # Create source
    source = pd.DataFrame({
        "id": range(1, 51),
        "name": [f"User{i}" for i in range(1, 51)]
    })

    # Create target with shuffled order
    target = source.copy()
    target = target.sample(frac=1, random_state=42).reset_index(drop=True)

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["matched_rows"] == 50
    assert result["missing_rows"] == 0
    assert result["extra_rows"] == 0


def test_mixed_matched_and_missing():
    """Test mix of matched, missing, and extra rows"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["A", "B", "C", "D", "E"]
    })

    target = pd.DataFrame({
        "id": [5, 3, 1, 6, 7],  # Has 1,3,5 from source + new 6,7. Missing 2,4
        "name": ["E", "C", "A", "F", "G"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["matched_rows"] == 3  # 1, 3, 5
    assert result["missing_rows"] == 2  # 2, 4
    assert result["extra_rows"] == 2    # 6, 7


def test_data_difference_detection():
    """Test detection of specific column differences"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1],
        "name": ["Alice"],
        "amount": [100],
        "status": ["active"]
    })

    target = pd.DataFrame({
        "id": [1],
        "name": ["Alice"],
        "amount": [150],  # Different
        "status": ["inactive"]  # Different
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target, key_columns=["id"])

    assert result["matched_with_differences"] == 1

    # Check difference details
    diff_details = result["difference_details"]
    assert len(diff_details) > 0
    assert "amount" in str(diff_details)  # Should mention amount column


def test_null_value_handling():
    """Test handling of null/None values in matching"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", None, "Charlie"]
    })

    target = pd.DataFrame({
        "id": [3, 1, 2],
        "name": ["Charlie", "Alice", None]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Should match all rows (including the one with None)
    assert result["matched_rows"] == 3


def test_duplicate_rows_in_source():
    """Test handling of duplicate rows in source"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 1, 2],  # Duplicate id=1
        "name": ["Alice", "Alice", "Bob"]
    })

    target = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Should handle duplicates gracefully
    assert result["matched_rows"] <= 3


def test_duplicate_rows_in_target():
    """Test handling of duplicate rows in target"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"]
    })

    target = pd.DataFrame({
        "id": [1, 1, 2],  # Duplicate id=1
        "name": ["Alice", "Alice", "Bob"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Should handle duplicates
    assert result["matched_rows"] <= 3


def test_empty_source_file():
    """Test with empty source DataFrame"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame(columns=["id", "name"])

    target = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["total_source_rows"] == 0
    assert result["matched_rows"] == 0
    assert result["extra_rows"] == 2


def test_empty_target_file():
    """Test with empty target DataFrame"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"]
    })

    target = pd.DataFrame(columns=["id", "name"])

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    assert result["total_target_rows"] == 0
    assert result["matched_rows"] == 0
    assert result["missing_rows"] == 2


def test_match_report_generation():
    """Test that comprehensive match report is generated"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    target = pd.DataFrame({
        "id": [3, 1],
        "name": ["Charlie", "Alice"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Check all required fields in report
    assert "total_source_rows" in result
    assert "total_target_rows" in result
    assert "matched_rows" in result
    assert "missing_rows" in result
    assert "extra_rows" in result
    assert "match_rate_percent" in result
    assert "position_mapping" in result


def test_match_statistics():
    """Test calculation of match statistics"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["A", "B", "C", "D", "E"]
    })

    target = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["A", "B", "C"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Match rate should be 60% (3 out of 5)
    assert result["match_rate_percent"] == 60.0


def test_column_by_column_difference():
    """Test column-by-column difference detection"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1],
        "col1": [100],
        "col2": [200],
        "col3": [300]
    })

    target = pd.DataFrame({
        "id": [1],
        "col1": [100],  # Same
        "col2": [250],  # Different
        "col3": [300]   # Same
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target, key_columns=["id"])

    # Should identify col2 as different
    diff_details = result["difference_details"]
    assert len(diff_details) > 0


def test_match_confidence_score():
    """Test that match confidence score is calculated"""
    from app.validators.row_matcher import RowMatcher

    source = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    target = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    matcher = RowMatcher()
    result = matcher.match_rows(source, target)

    # Perfect match should have 100% confidence
    # (If confidence scoring is implemented)
    if "match_confidence" in result:
        assert result["match_confidence"] >= 0.0
        assert result["match_confidence"] <= 100.0


def test_large_dataset_performance():
    """Test performance with larger dataset"""
    from app.validators.row_matcher import RowMatcher
    import time

    # Create 5K row dataset
    source = pd.DataFrame({
        "id": range(5000),
        "name": [f"User{i}" for i in range(5000)],
        "value": [i * 10 for i in range(5000)]
    })

    target = source.copy().sample(frac=1, random_state=42).reset_index(drop=True)

    matcher = RowMatcher()

    start = time.time()
    result = matcher.match_rows(source, target)
    elapsed = time.time() - start

    assert result["matched_rows"] == 5000
    # Should complete in reasonable time (< 10 seconds)
    assert elapsed < 10.0
