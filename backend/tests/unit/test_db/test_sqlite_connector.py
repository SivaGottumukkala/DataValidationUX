"""
Unit tests for SQLite Connector
Concrete implementation of BaseConnector for SQLite databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch
import tempfile


# ============================================================================
# 🔴 RED: SQLite Connector Tests
# ============================================================================

def test_sqlite_connector_exists():
    """Test that SQLiteConnector class can be imported"""
    from app.db.connectors.sqlite_connector import SQLiteConnector
    assert SQLiteConnector is not None


def test_sqlite_connector_inherits_from_base():
    """Test that SQLiteConnector inherits from BaseConnector"""
    from app.db.connectors.sqlite_connector import SQLiteConnector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(SQLiteConnector, BaseConnector)


def test_sqlite_connector_initialization():
    """Test SQLiteConnector can be initialized with database path"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    connector = SQLiteConnector(database="test.db")

    assert connector.database == "test.db"
    assert connector.db_type == "sqlite"


def test_sqlite_connector_in_memory():
    """Test SQLiteConnector can use in-memory database"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    connector = SQLiteConnector(database=":memory:")

    assert connector.database == ":memory:"


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_connect(mock_sqlite3):
    """Test connect() establishes SQLite connection"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_connection = Mock()
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()

    assert connector.is_connected is True
    assert mock_sqlite3.connect.called


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_disconnect(mock_sqlite3):
    """Test disconnect() closes SQLite connection"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_connection = Mock()
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()
    connector.disconnect()

    assert connector.is_connected is False
    assert mock_connection.close.called


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_execute_query(mock_sqlite3):
    """Test execute_query() runs SQL and returns DataFrame"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()
    result = connector.execute_query("SELECT * FROM employees")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_get_tables(mock_sqlite3):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",)]
    mock_cursor.description = [("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 2
    assert "employees" in tables


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_get_columns(mock_sqlite3):
    """Test get_columns() returns column information"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        (0, "id", "INTEGER", 0, None, 1),
        (1, "name", "TEXT", 0, None, 0)
    ]
    mock_cursor.description = [("cid",), ("name",), ("type",), ("notnull",), ("dflt_value",), ("pk",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()
    columns = connector.get_columns("employees")

    assert isinstance(columns, list)
    assert len(columns) == 2
    assert columns[0]["name"] == "id"


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_fetch_data(mock_sqlite3):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()
    data = connector.fetch_data("employees")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_fetch_data_with_limit(mock_sqlite3):
    """Test fetch_data() with limit parameter"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")
    connector.connect()
    data = connector.fetch_data("employees", limit=1)

    # Check that LIMIT was used
    call_args = mock_cursor.execute.call_args[0][0]
    assert "LIMIT" in call_args.upper()


@patch('app.db.connectors.sqlite_connector.sqlite3')
def test_sqlite_context_manager(mock_sqlite3):
    """Test SQLite connector with context manager"""
    from app.db.connectors.sqlite_connector import SQLiteConnector

    mock_connection = Mock()
    mock_sqlite3.connect.return_value = mock_connection

    connector = SQLiteConnector(database="test.db")

    with connector as conn:
        assert conn.is_connected is True

    assert connector.is_connected is False
