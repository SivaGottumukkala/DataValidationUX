"""
Unit tests for Validation Models
Data models for validation jobs, results, and configurations
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
from datetime import datetime


# ============================================================================
# 🔴 RED: Validation Job Model Tests
# ============================================================================

def test_validation_job_model_exists():
    """Test that ValidationJob model can be imported"""
    from app.models.validation_models import ValidationJob
    assert ValidationJob is not None


def test_validation_job_creation():
    """Test ValidationJob can be created with required fields"""
    from app.models.validation_models import ValidationJob

    job = ValidationJob(
        name="Employee Data Validation",
        source_type="oracle",
        target_type="postgresql",
        source_config={"host": "localhost", "database": "source_db"},
        target_config={"host": "localhost", "database": "target_db"}
    )

    assert job.name == "Employee Data Validation"
    assert job.source_type == "oracle"
    assert job.target_type == "postgresql"


def test_validation_job_with_id():
    """Test ValidationJob has ID field"""
    from app.models.validation_models import ValidationJob

    job = ValidationJob(
        name="Test Job",
        source_type="mysql",
        target_type="postgresql"
    )

    assert hasattr(job, 'id')


def test_validation_job_with_status():
    """Test ValidationJob has status field"""
    from app.models.validation_models import ValidationJob

    job = ValidationJob(
        name="Test Job",
        source_type="mysql",
        target_type="postgresql",
        status="pending"
    )

    assert job.status == "pending"


def test_validation_job_with_timestamps():
    """Test ValidationJob has timestamp fields"""
    from app.models.validation_models import ValidationJob

    job = ValidationJob(
        name="Test Job",
        source_type="mysql",
        target_type="postgresql"
    )

    assert hasattr(job, 'created_at')
    assert hasattr(job, 'updated_at')


def test_validation_job_to_dict():
    """Test ValidationJob can be converted to dictionary"""
    from app.models.validation_models import ValidationJob

    job = ValidationJob(
        name="Test Job",
        source_type="mysql",
        target_type="postgresql"
    )

    job_dict = job.to_dict()

    assert isinstance(job_dict, dict)
    assert job_dict['name'] == "Test Job"
    assert job_dict['source_type'] == "mysql"


# ============================================================================
# 🔴 RED: Validation Result Model Tests
# ============================================================================

def test_validation_result_model_exists():
    """Test that ValidationResult model can be imported"""
    from app.models.validation_models import ValidationResult
    assert ValidationResult is not None


def test_validation_result_creation():
    """Test ValidationResult can be created"""
    from app.models.validation_models import ValidationResult

    result = ValidationResult(
        job_id="job-123",
        status="PASS",
        total_rows_source=1000,
        total_rows_target=1000,
        matched_rows=1000,
        missing_rows=0,
        extra_rows=0
    )

    assert result.job_id == "job-123"
    assert result.status == "PASS"
    assert result.matched_rows == 1000


def test_validation_result_with_match_rate():
    """Test ValidationResult calculates match rate"""
    from app.models.validation_models import ValidationResult

    result = ValidationResult(
        job_id="job-123",
        status="FAIL",
        total_rows_source=1000,
        total_rows_target=900,
        matched_rows=900,
        missing_rows=100,
        extra_rows=0
    )

    assert result.match_rate_percent == 90.0


def test_validation_result_with_column_validation():
    """Test ValidationResult can store column validation results"""
    from app.models.validation_models import ValidationResult

    result = ValidationResult(
        job_id="job-123",
        status="WARNING",
        total_rows_source=1000,
        total_rows_target=1000,
        matched_rows=1000,
        column_validation_status="WARNING",
        column_mismatches=2
    )

    assert result.column_validation_status == "WARNING"
    assert result.column_mismatches == 2


def test_validation_result_to_dict():
    """Test ValidationResult can be converted to dictionary"""
    from app.models.validation_models import ValidationResult

    result = ValidationResult(
        job_id="job-123",
        status="PASS",
        total_rows_source=100,
        total_rows_target=100,
        matched_rows=100
    )

    result_dict = result.to_dict()

    assert isinstance(result_dict, dict)
    assert result_dict['job_id'] == "job-123"
    assert result_dict['status'] == "PASS"


# ============================================================================
# 🔴 RED: Data Source Config Model Tests
# ============================================================================

def test_data_source_config_model_exists():
    """Test that DataSourceConfig model can be imported"""
    from app.models.validation_models import DataSourceConfig
    assert DataSourceConfig is not None


def test_data_source_config_creation():
    """Test DataSourceConfig can be created"""
    from app.models.validation_models import DataSourceConfig

    config = DataSourceConfig(
        source_type="oracle",
        connection_params={
            "host": "localhost",
            "port": 1521,
            "service_name": "ORCL",
            "user": "username",
            "password": "password"
        },
        table_name="EMPLOYEES",
        schema="HR"
    )

    assert config.source_type == "oracle"
    assert config.table_name == "EMPLOYEES"
    assert config.schema == "HR"


def test_data_source_config_with_query():
    """Test DataSourceConfig can store custom query"""
    from app.models.validation_models import DataSourceConfig

    config = DataSourceConfig(
        source_type="postgresql",
        connection_params={"host": "localhost", "database": "mydb"},
        custom_query="SELECT * FROM employees WHERE active = true"
    )

    assert config.custom_query is not None


def test_data_source_config_validation():
    """Test DataSourceConfig validates required fields"""
    from app.models.validation_models import DataSourceConfig

    with pytest.raises(ValueError):
        # Missing source_type
        config = DataSourceConfig(
            connection_params={"host": "localhost"}
        )


# ============================================================================
# 🔴 RED: Validation Config Model Tests
# ============================================================================

def test_validation_config_model_exists():
    """Test that ValidationConfig model can be imported"""
    from app.models.validation_models import ValidationConfig
    assert ValidationConfig is not None


def test_validation_config_creation():
    """Test ValidationConfig can be created"""
    from app.models.validation_models import ValidationConfig

    config = ValidationConfig(
        key_columns=["id", "employee_id"],
        case_sensitive_columns=True,
        ignore_columns=["updated_at", "modified_date"],
        row_matching_mode="order_independent"
    )

    assert config.key_columns == ["id", "employee_id"]
    assert config.case_sensitive_columns is True
    assert config.row_matching_mode == "order_independent"


def test_validation_config_with_defaults():
    """Test ValidationConfig has sensible defaults"""
    from app.models.validation_models import ValidationConfig

    config = ValidationConfig()

    assert hasattr(config, 'case_sensitive_columns')
    assert hasattr(config, 'row_matching_mode')


def test_validation_config_to_dict():
    """Test ValidationConfig can be converted to dictionary"""
    from app.models.validation_models import ValidationConfig

    config = ValidationConfig(
        key_columns=["id"],
        case_sensitive_columns=False
    )

    config_dict = config.to_dict()

    assert isinstance(config_dict, dict)
    assert 'key_columns' in config_dict
