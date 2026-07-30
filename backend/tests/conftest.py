"""
Pytest configuration and shared fixtures for DataValidationUX tests
"""

import pytest
import pandas as pd
from pathlib import Path
from typing import Generator
import tempfile
import os

# Test data directory
FIXTURES_DIR = Path(__file__).parent / "fixtures"


# ============================================================================
# Session-scoped fixtures
# ============================================================================

@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Path to test data directory"""
    return FIXTURES_DIR


@pytest.fixture(scope="session")
def temp_dir() -> Generator[Path, None, None]:
    """Temporary directory for test files"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


# ============================================================================
# Sample DataFrames for testing
# ============================================================================

@pytest.fixture
def sample_dataframe() -> pd.DataFrame:
    """Simple DataFrame for basic tests"""
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["Alice", "Bob", "Charlie", "David", "Eve"],
        "age": [25, 30, 35, 40, 45],
        "city": ["New York", "London", "Paris", "Tokyo", "Sydney"]
    })


@pytest.fixture
def sample_dataframe_with_nulls() -> pd.DataFrame:
    """DataFrame with null values for data quality tests"""
    return pd.DataFrame({
        "id": [1, 2, 3, 4, 5],
        "name": ["Alice", None, "Charlie", "", "Eve"],
        "age": [25, 30, None, 40, 45],
        "email": ["alice@example.com", "bob@example.com", None, "david@example.com", ""]
    })


@pytest.fixture
def sample_dataframe_with_duplicates() -> pd.DataFrame:
    """DataFrame with duplicate records"""
    return pd.DataFrame({
        "id": [1, 2, 2, 3, 3],
        "name": ["Alice", "Bob", "Bob", "Charlie", "Charlie"],
        "value": [100, 200, 200, 300, 300]
    })


@pytest.fixture
def source_dataframe() -> pd.DataFrame:
    """Source DataFrame for validation tests"""
    return pd.DataFrame({
        "customer_id": [1, 2, 3, 4, 5],
        "customer_name": ["Alice Smith", "Bob Jones", "Charlie Brown", "David Wilson", "Eve Davis"],
        "email": ["alice@example.com", "bob@example.com", "charlie@example.com", "david@example.com", "eve@example.com"],
        "amount": [100.00, 200.50, 150.75, 300.00, 175.25]
    })


@pytest.fixture
def target_dataframe() -> pd.DataFrame:
    """Target DataFrame for validation tests (with differences)"""
    return pd.DataFrame({
        "customer_id": [1, 2, 3, 4],  # Missing record 5
        "customer_name": ["Alice Smith", "Bob Jones", "Charlie Brown", "David Wilson"],
        "email": ["alice@example.com", "bob@example.com", "charlie@example.com", "david@example.com"],
        "amount": [100.00, 200.50, 151.00, 300.00]  # Amount difference for customer_id 3
    })


# ============================================================================
# Sample CSV files
# ============================================================================

@pytest.fixture
def sample_csv_file(tmp_path) -> Path:
    """Create a sample CSV file for testing"""
    csv_content = """id,name,age,city
1,Alice,25,New York
2,Bob,30,London
3,Charlie,35,Paris
"""
    file_path = tmp_path / "sample.csv"
    file_path.write_text(csv_content)
    return file_path


@pytest.fixture
def sample_csv_with_pipe_delimiter(tmp_path) -> Path:
    """Create a CSV file with pipe delimiter"""
    csv_content = """id|name|age|city
1|Alice|25|New York
2|Bob|30|London
3|Charlie|35|Paris
"""
    file_path = tmp_path / "sample_pipe.csv"
    file_path.write_text(csv_content)
    return file_path


@pytest.fixture
def malformed_csv_file(tmp_path) -> Path:
    """Create a malformed CSV file"""
    csv_content = """id,name,age,city
1,Alice,25,New York
2,Bob,30  # Missing columns
3,"Charlie,35,Paris
"""
    file_path = tmp_path / "malformed.csv"
    file_path.write_text(csv_content)
    return file_path


# ============================================================================
# Database configuration fixtures
# ============================================================================

@pytest.fixture
def oracle_test_config() -> dict:
    """Oracle database test configuration"""
    return {
        "host": os.getenv("ORACLE_TEST_HOST", "localhost"),
        "port": int(os.getenv("ORACLE_TEST_PORT", "1521")),
        "service_name": os.getenv("ORACLE_TEST_SERVICE", "XEPDB1"),
        "user": os.getenv("ORACLE_TEST_USER", "test_user"),
        "password": os.getenv("ORACLE_TEST_PASSWORD", "test_password")
    }


@pytest.fixture
def postgres_test_config() -> dict:
    """PostgreSQL database test configuration"""
    return {
        "host": os.getenv("POSTGRES_TEST_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_TEST_PORT", "5432")),
        "database": os.getenv("POSTGRES_TEST_DB", "test_db"),
        "user": os.getenv("POSTGRES_TEST_USER", "test_user"),
        "password": os.getenv("POSTGRES_TEST_PASSWORD", "test_password")
    }


@pytest.fixture
def mysql_test_config() -> dict:
    """MySQL database test configuration"""
    return {
        "host": os.getenv("MYSQL_TEST_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_TEST_PORT", "3306")),
        "database": os.getenv("MYSQL_TEST_DB", "test_db"),
        "user": os.getenv("MYSQL_TEST_USER", "test_user"),
        "password": os.getenv("MYSQL_TEST_PASSWORD", "test_password")
    }


@pytest.fixture
def sqlserver_test_config() -> dict:
    """SQL Server database test configuration"""
    return {
        "host": os.getenv("SQLSERVER_TEST_HOST", "localhost"),
        "port": int(os.getenv("SQLSERVER_TEST_PORT", "1433")),
        "database": os.getenv("SQLSERVER_TEST_DB", "test_db"),
        "user": os.getenv("SQLSERVER_TEST_USER", "test_user"),
        "password": os.getenv("SQLSERVER_TEST_PASSWORD", "test_password")
    }


# ============================================================================
# Mock fixtures
# ============================================================================

@pytest.fixture
def mock_claude_response():
    """Mock Claude API response"""
    class MockResponse:
        def __init__(self):
            self.content = [{
                "type": "text",
                "text": """{
                    "root_cause": "Data transformation issue",
                    "explanation": "The price column shows rounding differences",
                    "remediation": "Review ETL transformation logic",
                    "confidence_score": 0.95
                }"""
            }]

    return MockResponse()


# ============================================================================
# Test markers and utilities
# ============================================================================

def pytest_configure(config):
    """Configure custom markers"""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "e2e: End-to-end tests")
    config.addinivalue_line("markers", "slow: Slow running tests")
    config.addinivalue_line("markers", "smoke: Smoke tests")


# ============================================================================
# Test data cleanup
# ============================================================================

@pytest.fixture(autouse=True)
def cleanup_test_files():
    """Cleanup test files after each test"""
    yield
    # Cleanup logic here if needed
