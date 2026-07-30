"""
Unit tests for Oracle Connector
Concrete implementation of BaseConnector for Oracle databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock


# ============================================================================
# 🔴 RED: Oracle Connector Tests
# ============================================================================

def test_oracle_connector_exists():
    """Test that OracleConnector class can be imported"""
    from app.db.connectors.oracle_connector import OracleConnector
    assert OracleConnector is not None


def test_oracle_connector_inherits_from_base():
    """Test that OracleConnector inherits from BaseConnector"""
    from app.db.connectors.oracle_connector import OracleConnector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(OracleConnector, BaseConnector)


def test_oracle_connector_initialization():
    """Test OracleConnector can be initialized with connection params"""
    from app.db.connectors.oracle_connector import OracleConnector

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    assert connector.host == "localhost"
    assert connector.port == 1521
    assert connector.service_name == "ORCL"
    assert connector.user == "testuser"
    assert connector.db_type == "oracle"


def test_oracle_connector_with_sid():
    """Test OracleConnector can use SID instead of service name"""
    from app.db.connectors.oracle_connector import OracleConnector

    connector = OracleConnector(
        host="localhost",
        port=1521,
        sid="ORCL",
        user="testuser",
        password="testpass"
    )

    assert connector.sid == "ORCL"


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_connect(mock_cx_oracle):
    """Test connect() establishes Oracle connection"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_connection = Mock()
    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()

    assert connector.is_connected is True
    assert mock_cx_oracle.connect.called


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_disconnect(mock_cx_oracle):
    """Test disconnect() closes Oracle connection"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_connection = Mock()
    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    connector.disconnect()

    assert connector.is_connected is False
    assert mock_connection.close.called


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_execute_query(mock_cx_oracle):
    """Test execute_query() runs SQL and returns DataFrame"""
    from app.db.connectors.oracle_connector import OracleConnector

    # Mock connection and cursor
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    result = connector.execute_query("SELECT * FROM employees")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert mock_cursor.execute.called


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_get_tables(mock_cx_oracle):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.oracle_connector import OracleConnector

    # Mock cursor returning table names
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("EMPLOYEES",), ("DEPARTMENTS",), ("LOCATIONS",)]
    mock_cursor.description = [("TABLE_NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 3
    assert "EMPLOYEES" in tables


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_get_columns(mock_cx_oracle):
    """Test get_columns() returns column information"""
    from app.db.connectors.oracle_connector import OracleConnector

    # Mock cursor returning column info
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        ("ID", "NUMBER", "N", "Y"),
        ("NAME", "VARCHAR2", "Y", "N"),
        ("SALARY", "NUMBER", "Y", "N")
    ]
    mock_cursor.description = [("COLUMN_NAME",), ("DATA_TYPE",), ("NULLABLE",), ("PRIMARY_KEY",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    columns = connector.get_columns("EMPLOYEES")

    assert isinstance(columns, list)
    assert len(columns) == 3
    assert columns[0]["name"] == "ID"
    assert columns[0]["type"] == "NUMBER"


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_fetch_data(mock_cx_oracle):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        (1, "Alice", 50000),
        (2, "Bob", 60000)
    ]
    mock_cursor.description = [("ID",), ("NAME",), ("SALARY",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("EMPLOYEES")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
    assert "ID" in data.columns


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_fetch_data_with_limit(mock_cx_oracle):
    """Test fetch_data() with limit parameter"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("ID",), ("NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("EMPLOYEES", limit=1)

    # Check that ROWNUM was used in query
    call_args = mock_cursor.execute.call_args[0][0]
    assert "ROWNUM" in call_args.upper() or "FETCH FIRST" in call_args.upper()


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_fetch_data_with_where_clause(mock_cx_oracle):
    """Test fetch_data() with WHERE clause"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("ID",), ("NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("EMPLOYEES", where_clause="ID = 1")

    # Check that WHERE clause was included
    call_args = mock_cursor.execute.call_args[0][0]
    assert "WHERE" in call_args.upper()


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_context_manager(mock_cx_oracle):
    """Test Oracle connector with context manager"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_connection = Mock()
    mock_cx_oracle.connect.return_value = mock_connection

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    with connector as conn:
        assert conn.is_connected is True

    assert connector.is_connected is False


@patch('app.db.connectors.oracle_connector.cx_Oracle')
def test_oracle_connection_error_handling(mock_cx_oracle):
    """Test connection error handling"""
    from app.db.connectors.oracle_connector import OracleConnector

    mock_cx_oracle.connect.side_effect = Exception("Connection failed")

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    with pytest.raises(Exception):
        connector.connect()


def test_oracle_connection_string_builder():
    """Test DSN/connection string is built correctly"""
    from app.db.connectors.oracle_connector import OracleConnector

    connector = OracleConnector(
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="testuser",
        password="testpass"
    )

    # Should have method to build DSN
    assert hasattr(connector, '_build_dsn') or hasattr(connector, 'connection_string')
