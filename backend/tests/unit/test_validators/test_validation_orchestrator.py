"""
Unit tests for Enhanced Validation Orchestrator
Integrates all validators (Row Matcher, Column Validator, Text Processor)
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
import tempfile
from pathlib import Path


# ============================================================================
# 🔴 RED: Validation Orchestrator Tests
# ============================================================================

def test_validation_orchestrator_exists():
    """Test that ValidationOrchestrator class can be imported"""
    from app.validators.validation_orchestrator import ValidationOrchestrator
    assert ValidationOrchestrator is not None


def test_orchestrator_initialization():
    """Test orchestrator can be initialized"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    orchestrator = ValidationOrchestrator()
    assert orchestrator is not None


def test_validate_dataframes():
    """Test validating two DataFrames (CSV/Excel flow)"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    target_df = pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert result is not None
    assert "status" in result
    assert "column_validation" in result
    assert "row_validation" in result


def test_column_validation_included():
    """Test that column validation is performed"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"EmpId": [1], "Name": [2]})
    target_df = pd.DataFrame({"empid": [1], "Name": [2]})  # Case mismatch

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert "column_validation" in result
    assert result["column_validation"]["status"] == "WARNING"


def test_row_validation_included():
    """Test that row validation is performed"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"id": [1, 2, 3]})
    target_df = pd.DataFrame({"id": [1, 2]})  # Missing row 3

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert "row_validation" in result
    assert result["row_validation"]["missing_rows"] == 1


def test_text_file_validation():
    """Test validating text files"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f1:
        f1.write("Hello World\n")
        file1 = f1.name

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f2:
        f2.write("Hello World\n")
        file2 = f2.name

    try:
        orchestrator = ValidationOrchestrator()
        result = orchestrator.validate_files(file1, file2)

        assert result is not None
        assert "text_validation" in result
        assert result["text_validation"]["status"] == "IDENTICAL"
    finally:
        Path(file1).unlink()
        Path(file2).unlink()


def test_overall_status_pass():
    """Test overall status is PASS when all validations pass"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"id": [1, 2]})
    target_df = pd.DataFrame({"id": [1, 2]})

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert result["status"] == "PASS"


def test_overall_status_fail():
    """Test overall status is FAIL when row validation fails"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"id": [1, 2, 3]})
    target_df = pd.DataFrame({"id": [1, 2]})  # Missing row

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert result["status"] in ["FAIL", "WARNING"]


def test_overall_status_warning():
    """Test overall status is WARNING for column case mismatches"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"EmpId": [1]})
    target_df = pd.DataFrame({"empid": [1]})  # Case mismatch

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert result["status"] == "WARNING"


def test_validation_summary():
    """Test that validation summary is generated"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"id": [1, 2, 3]})
    target_df = pd.DataFrame({"id": [1, 2]})

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert "summary" in result
    summary = result["summary"]
    assert "total_validations" in summary
    assert "passed" in summary
    assert "failed" in summary
    assert "warnings" in summary


def test_key_columns_support():
    """Test that key columns can be specified"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"],
        "salary": [50000, 60000]
    })

    target_df = pd.DataFrame({
        "id": [1, 2],
        "name": ["Alice", "Bob"],
        "salary": [55000, 60000]  # Different salary
    })

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df, key_columns=["id"])

    # Should match by ID even though salary differs
    assert result["row_validation"]["matched_rows"] == 2
    assert result["row_validation"]["matched_with_differences"] == 1


def test_validation_metadata():
    """Test that validation metadata is included"""
    from app.validators.validation_orchestrator import ValidationOrchestrator

    source_df = pd.DataFrame({"id": [1, 2]})
    target_df = pd.DataFrame({"id": [1, 2]})

    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(source_df, target_df)

    assert "metadata" in result
    metadata = result["metadata"]
    assert "source_row_count" in metadata
    assert "target_row_count" in metadata
    assert "source_column_count" in metadata
    assert "target_column_count" in metadata
