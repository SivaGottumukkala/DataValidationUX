"""
Unit tests for SQL Server Connector
Concrete implementation of BaseConnector for SQL Server databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock


# ============================================================================
# 🔴 RED: SQL Server Connector Tests
# ============================================================================

def test_sqlserver_connector_exists():
    """Test that SQLServerConnector class can be imported"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector
    assert SQLServerConnector is not None


def test_sqlserver_connector_inherits_from_base():
    """Test that SQLServerConnector inherits from BaseConnector"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(SQLServerConnector, BaseConnector)


def test_sqlserver_connector_initialization():
    """Test SQLServerConnector can be initialized with connection params"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    assert connector.server == "localhost"
    assert connector.database == "testdb"
    assert connector.user == "testuser"
    assert connector.db_type == "sqlserver"


def test_sqlserver_connector_with_windows_auth():
    """Test SQLServerConnector can use Windows Authentication"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        trusted_connection=True
    )

    assert connector.trusted_connection is True


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_connect(mock_pyodbc):
    """Test connect() establishes SQL Server connection"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_connection = Mock()
    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()

    assert connector.is_connected is True
    assert mock_pyodbc.connect.called


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_disconnect(mock_pyodbc):
    """Test disconnect() closes SQL Server connection"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_connection = Mock()
    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    connector.disconnect()

    assert connector.is_connected is False
    assert mock_connection.close.called


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_execute_query(mock_pyodbc):
    """Test execute_query() runs SQL and returns DataFrame"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    # Mock cursor
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    result = connector.execute_query("SELECT * FROM employees")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert mock_cursor.execute.called


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_get_tables(mock_pyodbc):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    # Mock cursor returning table names
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",), ("locations",)]
    mock_cursor.description = [("TABLE_NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 3
    assert "employees" in tables


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_get_tables_with_schema(mock_pyodbc):
    """Test get_tables() with specific schema"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",)]
    mock_cursor.description = [("TABLE_NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables(schema="dbo")

    assert isinstance(tables, list)
    # Verify schema was used in query
    call_args = mock_cursor.execute.call_args[0][0]
    assert "dbo" in call_args.lower() or "table_schema" in call_args.lower()


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_get_columns(mock_pyodbc):
    """Test get_columns() returns column information"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    # Mock cursor returning column info
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        ("id", "int", "NO", "YES"),
        ("name", "varchar", "YES", "NO"),
        ("salary", "decimal", "YES", "NO")
    ]
    mock_cursor.description = [("COLUMN_NAME",), ("DATA_TYPE",), ("IS_NULLABLE",), ("IS_PRIMARY_KEY",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    columns = connector.get_columns("employees")

    assert isinstance(columns, list)
    assert len(columns) == 3
    assert columns[0]["name"] == "id"
    assert columns[0]["type"] == "int"


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_fetch_data(mock_pyodbc):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        (1, "Alice", 50000),
        (2, "Bob", 60000)
    ]
    mock_cursor.description = [("id",), ("name",), ("salary",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
    assert "id" in data.columns


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_fetch_data_with_limit(mock_pyodbc):
    """Test fetch_data() with limit parameter"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees", limit=1)

    # Check that TOP was used in query
    call_args = mock_cursor.execute.call_args[0][0]
    assert "TOP" in call_args.upper() or "OFFSET" in call_args.upper()


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_fetch_data_with_where_clause(mock_pyodbc):
    """Test fetch_data() with WHERE clause"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees", where_clause="id = 1")

    # Check that WHERE clause was included
    call_args = mock_cursor.execute.call_args[0][0]
    assert "WHERE" in call_args.upper()


@patch('app.db.connectors.sqlserver_connector.pyodbc')
def test_sqlserver_context_manager(mock_pyodbc):
    """Test SQL Server connector with context manager"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    mock_connection = Mock()
    mock_pyodbc.connect.return_value = mock_connection

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    with connector as conn:
        assert conn.is_connected is True

    assert connector.is_connected is False


def test_sqlserver_connection_string_builder():
    """Test connection string is built correctly"""
    from app.db.connectors.sqlserver_connector import SQLServerConnector

    connector = SQLServerConnector(
        server="localhost",
        database="testdb",
        user="testuser",
        password="testpass"
    )

    # Should build connection string
    assert connector.connection_string is not None
    assert "localhost" in connector.connection_string
    assert "testdb" in connector.connection_string
