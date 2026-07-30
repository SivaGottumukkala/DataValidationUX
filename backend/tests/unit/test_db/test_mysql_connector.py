"""
Unit tests for MySQL Connector
Concrete implementation of BaseConnector for MySQL databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock


# ============================================================================
# 🔴 RED: MySQL Connector Tests
# ============================================================================

def test_mysql_connector_exists():
    """Test that MySQLConnector class can be imported"""
    from app.db.connectors.mysql_connector import MySQLConnector
    assert MySQLConnector is not None


def test_mysql_connector_inherits_from_base():
    """Test that MySQLConnector inherits from BaseConnector"""
    from app.db.connectors.mysql_connector import MySQLConnector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(MySQLConnector, BaseConnector)


def test_mysql_connector_initialization():
    """Test MySQLConnector can be initialized with connection params"""
    from app.db.connectors.mysql_connector import MySQLConnector

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    assert connector.host == "localhost"
    assert connector.port == 3306
    assert connector.database == "testdb"
    assert connector.user == "testuser"
    assert connector.db_type == "mysql"


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_connect(mock_mysql):
    """Test connect() establishes MySQL connection"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_connection = Mock()
    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()

    assert connector.is_connected is True
    assert mock_mysql.connect.called


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_disconnect(mock_mysql):
    """Test disconnect() closes MySQL connection"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_connection = Mock()
    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    connector.disconnect()

    assert connector.is_connected is False
    assert mock_connection.close.called


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_execute_query(mock_mysql):
    """Test execute_query() runs SQL and returns DataFrame"""
    from app.db.connectors.mysql_connector import MySQLConnector

    # Mock cursor
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    result = connector.execute_query("SELECT * FROM employees")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert mock_cursor.execute.called


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_get_tables(mock_mysql):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.mysql_connector import MySQLConnector

    # Mock cursor returning table names
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",), ("locations",)]
    mock_cursor.description = [("TABLE_NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 3
    assert "employees" in tables


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_get_tables_with_schema(mock_mysql):
    """Test get_tables() with specific database/schema"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",)]
    mock_cursor.description = [("TABLE_NAME",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables(schema="testdb")

    assert isinstance(tables, list)


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_get_columns(mock_mysql):
    """Test get_columns() returns column information"""
    from app.db.connectors.mysql_connector import MySQLConnector

    # Mock cursor returning column info
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        ("id", "int", "NO", "PRI"),
        ("name", "varchar", "YES", ""),
        ("salary", "decimal", "YES", "")
    ]
    mock_cursor.description = [("COLUMN_NAME",), ("DATA_TYPE",), ("IS_NULLABLE",), ("COLUMN_KEY",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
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


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_fetch_data(mock_mysql):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        (1, "Alice", 50000),
        (2, "Bob", 60000)
    ]
    mock_cursor.description = [("id",), ("name",), ("salary",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
    assert "id" in data.columns


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_fetch_data_with_limit(mock_mysql):
    """Test fetch_data() with limit parameter"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees", limit=1)

    # Check that LIMIT was used in query
    call_args = mock_cursor.execute.call_args[0][0]
    assert "LIMIT" in call_args.upper()


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_fetch_data_with_where_clause(mock_mysql):
    """Test fetch_data() with WHERE clause"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees", where_clause="id = 1")

    # Check that WHERE clause was included
    call_args = mock_cursor.execute.call_args[0][0]
    assert "WHERE" in call_args.upper()


@patch('app.db.connectors.mysql_connector.mysql_connector')
def test_mysql_context_manager(mock_mysql):
    """Test MySQL connector with context manager"""
    from app.db.connectors.mysql_connector import MySQLConnector

    mock_connection = Mock()
    mock_mysql.connect.return_value = mock_connection

    connector = MySQLConnector(
        host="localhost",
        port=3306,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    with connector as conn:
        assert conn.is_connected is True

    assert connector.is_connected is False
