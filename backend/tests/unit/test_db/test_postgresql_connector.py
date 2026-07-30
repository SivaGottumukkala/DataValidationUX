"""
Unit tests for PostgreSQL Connector
Concrete implementation of BaseConnector for PostgreSQL databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock


# ============================================================================
# 🔴 RED: PostgreSQL Connector Tests
# ============================================================================

def test_postgresql_connector_exists():
    """Test that PostgreSQLConnector class can be imported"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector
    assert PostgreSQLConnector is not None


def test_postgresql_connector_inherits_from_base():
    """Test that PostgreSQLConnector inherits from BaseConnector"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(PostgreSQLConnector, BaseConnector)


def test_postgresql_connector_initialization():
    """Test PostgreSQLConnector can be initialized with connection params"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    assert connector.host == "localhost"
    assert connector.port == 5432
    assert connector.database == "testdb"
    assert connector.user == "testuser"
    assert connector.db_type == "postgresql"


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_connect(mock_psycopg2):
    """Test connect() establishes PostgreSQL connection"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_connection = Mock()
    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()

    assert connector.is_connected is True
    assert mock_psycopg2.connect.called


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_disconnect(mock_psycopg2):
    """Test disconnect() closes PostgreSQL connection"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_connection = Mock()
    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    connector.disconnect()

    assert connector.is_connected is False
    assert mock_connection.close.called


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_execute_query(mock_psycopg2):
    """Test execute_query() runs SQL and returns DataFrame"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    # Mock cursor
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    result = connector.execute_query("SELECT * FROM employees")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert mock_cursor.execute.called


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_get_tables(mock_psycopg2):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    # Mock cursor returning table names
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",), ("locations",)]
    mock_cursor.description = [("tablename",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 3
    assert "employees" in tables


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_get_tables_with_schema(mock_psycopg2):
    """Test get_tables() with specific schema"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",)]
    mock_cursor.description = [("tablename",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables(schema="public")

    assert isinstance(tables, list)
    # Verify schema was used in query
    call_args = mock_cursor.execute.call_args[0][0]
    assert "public" in call_args.lower() or "schemaname" in call_args.lower()


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_get_columns(mock_psycopg2):
    """Test get_columns() returns column information"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    # Mock cursor returning column info
    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        ("id", "integer", "NO", "YES"),
        ("name", "character varying", "YES", "NO"),
        ("salary", "numeric", "YES", "NO")
    ]
    mock_cursor.description = [("column_name",), ("data_type",), ("is_nullable",), ("is_primary_key",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    columns = connector.get_columns("employees")

    assert isinstance(columns, list)
    assert len(columns) == 3
    assert columns[0]["name"] == "id"
    assert columns[0]["type"] == "integer"


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_fetch_data(mock_psycopg2):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        (1, "Alice", 50000),
        (2, "Bob", 60000)
    ]
    mock_cursor.description = [("id",), ("name",), ("salary",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
    assert "id" in data.columns


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_fetch_data_with_limit(mock_psycopg2):
    """Test fetch_data() with limit parameter"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees", limit=1)

    # Check that LIMIT was used in query
    call_args = mock_cursor.execute.call_args[0][0]
    assert "LIMIT" in call_args.upper()


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_fetch_data_with_where_clause(mock_psycopg2):
    """Test fetch_data() with WHERE clause"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor

    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees", where_clause="id = 1")

    # Check that WHERE clause was included
    call_args = mock_cursor.execute.call_args[0][0]
    assert "WHERE" in call_args.upper()


@patch('app.db.connectors.postgresql_connector.psycopg2')
def test_postgresql_context_manager(mock_psycopg2):
    """Test PostgreSQL connector with context manager"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    mock_connection = Mock()
    mock_psycopg2.connect.return_value = mock_connection

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    with connector as conn:
        assert conn.is_connected is True

    assert connector.is_connected is False


def test_postgresql_connection_string_builder():
    """Test connection string/DSN is built correctly"""
    from app.db.connectors.postgresql_connector import PostgreSQLConnector

    connector = PostgreSQLConnector(
        host="localhost",
        port=5432,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    # Should build connection string
    assert connector.connection_string is not None
    assert "localhost" in connector.connection_string
    assert "testdb" in connector.connection_string
