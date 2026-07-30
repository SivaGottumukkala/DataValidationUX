"""
Unit tests for Row Hasher - Order-Independent Row Matching
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
import hashlib


# ============================================================================
# 🔴 RED: Row Hash Calculation Tests
# ============================================================================

def test_row_hasher_class_exists():
    """Test that RowHasher class can be imported"""
    from app.utils.row_hasher import RowHasher
    assert RowHasher is not None


def test_calculate_row_hash_returns_string():
    """Test that calculate_row_hash returns a string hash"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row_data = {"id": 1, "name": "Alice", "amount": 100}

    hash_value = hasher.calculate_row_hash(row_data)

    assert isinstance(hash_value, str)
    assert len(hash_value) > 0


def test_hash_consistency():
    """Test that same data produces same hash"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row_data = {"id": 1, "name": "Alice", "amount": 100}

    hash1 = hasher.calculate_row_hash(row_data)
    hash2 = hasher.calculate_row_hash(row_data)

    assert hash1 == hash2


def test_different_rows_different_hashes():
    """Test that different data produces different hashes"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row1 = {"id": 1, "name": "Alice", "amount": 100}
    row2 = {"id": 2, "name": "Bob", "amount": 200}

    hash1 = hasher.calculate_row_hash(row1)
    hash2 = hasher.calculate_row_hash(row2)

    assert hash1 != hash2


def test_same_data_same_hash_different_order():
    """Test that same data with different key order produces same hash"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row1 = {"id": 1, "name": "Alice", "amount": 100}
    row2 = {"amount": 100, "id": 1, "name": "Alice"}  # Different order

    hash1 = hasher.calculate_row_hash(row1)
    hash2 = hasher.calculate_row_hash(row2)

    assert hash1 == hash2  # Should be same (order-independent)


def test_hash_with_null_values():
    """Test hash calculation with null/None values"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row = {"id": 1, "name": None, "amount": 100}

    hash_value = hasher.calculate_row_hash(row)

    assert isinstance(hash_value, str)
    assert len(hash_value) > 0


def test_hash_with_special_characters():
    """Test hash calculation with special characters"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row = {"id": 1, "name": "O'Brien", "email": "test@example.com"}

    hash_value = hasher.calculate_row_hash(row)

    assert isinstance(hash_value, str)


def test_hash_selected_columns_only():
    """Test hash calculation using only selected columns"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row = {"id": 1, "name": "Alice", "amount": 100, "updated_at": "2024-01-01"}

    # Hash only id and name (ignore amount and updated_at)
    hash_value = hasher.calculate_row_hash(row, columns=["id", "name"])

    assert isinstance(hash_value, str)


def test_hash_all_columns_default():
    """Test that by default all columns are used for hash"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row1 = {"id": 1, "name": "Alice", "amount": 100}
    row2 = {"id": 1, "name": "Alice", "amount": 200}  # Different amount

    hash1 = hasher.calculate_row_hash(row1)
    hash2 = hasher.calculate_row_hash(row2)

    assert hash1 != hash2  # Should be different


def test_hash_dataframe_row():
    """Test hash calculation from pandas DataFrame row"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    df = pd.DataFrame({
        "id": [1],
        "name": ["Alice"],
        "amount": [100]
    })

    row = df.iloc[0]
    hash_value = hasher.calculate_row_hash(row.to_dict())

    assert isinstance(hash_value, str)


# ============================================================================
# 🔴 RED: Batch Hash Calculation Tests
# ============================================================================

def test_calculate_hashes_for_dataframe():
    """Test calculating hashes for entire DataFrame"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"],
        "amount": [100, 200, 300]
    })

    hashes = hasher.calculate_dataframe_hashes(df)

    assert len(hashes) == 3
    assert all(isinstance(h, str) for h in hashes)


def test_dataframe_hash_column_added():
    """Test that hash column is added to DataFrame"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    df_with_hash = hasher.add_hash_column(df)

    assert "_row_hash" in df_with_hash.columns
    assert len(df_with_hash) == 3


def test_hash_column_name_customizable():
    """Test that hash column name can be customized"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    df = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"]
    })

    df_with_hash = hasher.add_hash_column(df, hash_column_name="custom_hash")

    assert "custom_hash" in df_with_hash.columns


# ============================================================================
# 🔴 RED: Hash Algorithm Tests
# ============================================================================

def test_hash_algorithm_is_md5_or_sha256():
    """Test that hash uses standard algorithm"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row = {"id": 1, "name": "Alice"}

    hash_value = hasher.calculate_row_hash(row)

    # MD5 = 32 chars, SHA256 = 64 chars
    assert len(hash_value) in [32, 64]


def test_hash_is_deterministic():
    """Test that hash is deterministic across multiple instances"""
    from app.utils.row_hasher import RowHasher

    row = {"id": 1, "name": "Alice", "amount": 100}

    hasher1 = RowHasher()
    hasher2 = RowHasher()

    hash1 = hasher1.calculate_row_hash(row)
    hash2 = hasher2.calculate_row_hash(row)

    assert hash1 == hash2


# ============================================================================
# 🔴 RED: Performance Tests
# ============================================================================

def test_hash_performance_large_dataset():
    """Test hash calculation performance with large dataset"""
    from app.utils.row_hasher import RowHasher
    import time

    hasher = RowHasher()

    # Create large DataFrame (10K rows)
    df = pd.DataFrame({
        "id": range(10000),
        "name": [f"User{i}" for i in range(10000)],
        "amount": [i * 100 for i in range(10000)]
    })

    start = time.time()
    hashes = hasher.calculate_dataframe_hashes(df)
    elapsed = time.time() - start

    assert len(hashes) == 10000
    # Should complete in reasonable time (< 5 seconds)
    assert elapsed < 5.0


# ============================================================================
# 🔴 RED: Edge Cases
# ============================================================================

def test_hash_empty_row():
    """Test hash calculation with empty row"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row = {}

    hash_value = hasher.calculate_row_hash(row)

    assert isinstance(hash_value, str)


def test_hash_with_numeric_types():
    """Test hash with different numeric types (int, float)"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()

    # These should produce different hashes (type matters)
    row1 = {"value": 100}  # int
    row2 = {"value": 100.0}  # float

    hash1 = hasher.calculate_row_hash(row1)
    hash2 = hasher.calculate_row_hash(row2)

    # Depending on implementation, these might be same or different
    # Document the expected behavior
    assert isinstance(hash1, str)
    assert isinstance(hash2, str)


def test_hash_with_boolean_values():
    """Test hash with boolean values"""
    from app.utils.row_hasher import RowHasher

    hasher = RowHasher()
    row = {"id": 1, "is_active": True, "is_deleted": False}

    hash_value = hasher.calculate_row_hash(row)

    assert isinstance(hash_value, str)


def test_hash_with_date_values():
    """Test hash with date/datetime values"""
    from app.utils.row_hasher import RowHasher
    from datetime import datetime

    hasher = RowHasher()
    row = {"id": 1, "created_at": datetime(2024, 1, 1, 12, 0, 0)}

    hash_value = hasher.calculate_row_hash(row)

    assert isinstance(hash_value, str)
