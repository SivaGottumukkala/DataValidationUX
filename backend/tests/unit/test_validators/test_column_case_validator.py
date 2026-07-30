"""
Unit tests for Column Case Validator - Case-Sensitive Column Name Validation
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd


# ============================================================================
# 🔴 RED: Column Case Validator Tests
# ============================================================================

def test_column_case_validator_exists():
    """Test that ColumnCaseValidator class can be imported"""
    from app.validators.column_case_validator import ColumnCaseValidator
    assert ColumnCaseValidator is not None


def test_exact_match_same_case():
    """Test exact column name match with same case"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId", "Name", "Salary"]
    target_columns = ["EmpId", "Name", "Salary"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    assert result["status"] == "PASS"
    assert result["total_mismatches"] == 0


def test_detect_case_mismatch():
    """Test detection of case mismatch (EmpId vs empid)"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId", "Name", "Salary"]
    target_columns = ["empid", "Name", "Salary"]  # Case mismatch!

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    assert result["status"] == "WARNING"
    assert result["total_mismatches"] == 1
    assert len(result["mismatches"]) == 1


def test_case_mismatch_warning_level():
    """Test that case mismatch is WARNING level (not ERROR)"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId"]
    target_columns = ["empid"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    # Should be WARNING, not ERROR
    assert result["status"] == "WARNING"
    mismatch = result["mismatches"][0]
    assert mismatch["severity"] == "WARNING"


def test_multiple_case_mismatches():
    """Test detection of multiple case mismatches"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId", "FirstName", "LastName", "Salary"]
    target_columns = ["empid", "firstname", "lastname", "Salary"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    assert result["total_mismatches"] == 3


def test_case_insensitive_mode():
    """Test case-insensitive validation mode"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId", "Name"]
    target_columns = ["empid", "name"]

    validator = ColumnCaseValidator(case_sensitive=False)
    result = validator.validate(source_columns, target_columns)

    # In case-insensitive mode, should pass
    assert result["status"] == "PASS"
    assert result["total_mismatches"] == 0


def test_case_sensitive_mode_default():
    """Test that case-sensitive is the default mode"""
    from app.validators.column_case_validator import ColumnCaseValidator

    validator = ColumnCaseValidator()  # No parameters

    # Should be case-sensitive by default
    assert validator.case_sensitive == True


def test_recommendation_generation():
    """Test that recommendations are generated for mismatches"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId"]
    target_columns = ["empid"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    mismatch = result["mismatches"][0]

    # Should have recommendation
    assert "recommendation" in mismatch
    assert len(mismatch["recommendation"]) > 0


def test_defect_report_generation():
    """Test that defect ticket suggestion is generated"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId"]
    target_columns = ["empid"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    mismatch = result["mismatches"][0]

    # Should have action for defect ticket
    assert "action" in mismatch
    assert "defect" in mismatch["action"].lower() or "ticket" in mismatch["action"].lower()


def test_column_mapping_with_case():
    """Test column mapping preserves case information"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId", "Name", "Salary"]
    target_columns = ["empid", "Name", "SALARY"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    # Should have mapping showing source → target
    assert "column_mapping" in result

    mapping = result["column_mapping"]
    # EmpId → empid (case mismatch)
    # Name → Name (exact match)
    # Salary → SALARY (case mismatch)
    assert len(mapping) >= 2  # At least the mismatches


def test_warning_message_format():
    """Test warning message format includes required elements"""
    from app.validators.column_case_validator import ColumnCaseValidator

    source_columns = ["EmpId"]
    target_columns = ["empid"]

    validator = ColumnCaseValidator()
    result = validator.validate(source_columns, target_columns)

    mismatch = result["mismatches"][0]

    # Check required fields
    assert "source_column" in mismatch
    assert "target_column" in mismatch
    assert "message" in mismatch
    assert mismatch["source_column"] == "EmpId"
    assert mismatch["target_column"] == "empid"

    # Message should mention developer clarification
    assert "developer" in mismatch["message"].lower() or "clarification" in mismatch["message"].lower()
