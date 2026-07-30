"""
Unit tests for DB2 Connector
Concrete implementation of BaseConnector for IBM DB2 databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch


# ============================================================================
# 🔴 RED: DB2 Connector Tests
# ============================================================================

def test_db2_connector_exists():
    """Test that DB2Connector class can be imported"""
    from app.db.connectors.db2_connector import DB2Connector
    assert DB2Connector is not None


def test_db2_connector_inherits_from_base():
    """Test that DB2Connector inherits from BaseConnector"""
    from app.db.connectors.db2_connector import DB2Connector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(DB2Connector, BaseConnector)


def test_db2_connector_initialization():
    """Test DB2Connector can be initialized with connection params"""
    from app.db.connectors.db2_connector import DB2Connector

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    assert connector.host == "localhost"
    assert connector.port == 50000
    assert connector.database == "testdb"
    assert connector.user == "testuser"
    assert connector.db_type == "db2"


@patch('app.db.connectors.db2_connector.ibm_db')
@patch('app.db.connectors.db2_connector.ibm_db_dbi')
def test_db2_connect(mock_dbi, mock_ibm_db):
    """Test connect() establishes DB2 connection"""
    from app.db.connectors.db2_connector import DB2Connector

    mock_connection = Mock()
    mock_ibm_db.connect.return_value = mock_connection

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()

    assert connector.is_connected is True
    assert mock_ibm_db.connect.called


@patch('app.db.connectors.db2_connector.ibm_db')
@patch('app.db.connectors.db2_connector.ibm_db_dbi')
def test_db2_disconnect(mock_dbi, mock_ibm_db):
    """Test disconnect() closes DB2 connection"""
    from app.db.connectors.db2_connector import DB2Connector

    mock_connection = Mock()
    mock_ibm_db.connect.return_value = mock_connection

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    connector.disconnect()

    assert connector.is_connected is False
    assert mock_ibm_db.close.called


@patch('app.db.connectors.db2_connector.ibm_db')
@patch('app.db.connectors.db2_connector.ibm_db_dbi')
def test_db2_execute_query(mock_dbi, mock_ibm_db):
    """Test execute_query() runs SQL and returns DataFrame"""
    from app.db.connectors.db2_connector import DB2Connector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_dbi_connection = Mock()
    mock_dbi_connection.cursor.return_value = mock_cursor
    mock_dbi.Connection.return_value = mock_dbi_connection

    mock_connection = Mock()
    mock_ibm_db.connect.return_value = mock_connection

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    result = connector.execute_query("SELECT * FROM employees")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2


@patch('app.db.connectors.db2_connector.ibm_db')
@patch('app.db.connectors.db2_connector.ibm_db_dbi')
def test_db2_get_tables(mock_dbi, mock_ibm_db):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.db2_connector import DB2Connector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("EMPLOYEES",), ("DEPARTMENTS",)]
    mock_cursor.description = [("TABNAME",)]

    mock_dbi_connection = Mock()
    mock_dbi_connection.cursor.return_value = mock_cursor
    mock_dbi.Connection.return_value = mock_dbi_connection

    mock_connection = Mock()
    mock_ibm_db.connect.return_value = mock_connection

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 2
    assert "EMPLOYEES" in tables


@patch('app.db.connectors.db2_connector.ibm_db')
@patch('app.db.connectors.db2_connector.ibm_db_dbi')
def test_db2_get_columns(mock_dbi, mock_ibm_db):
    """Test get_columns() returns column information"""
    from app.db.connectors.db2_connector import DB2Connector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [
        ("ID", "INTEGER", "N", "Y"),
        ("NAME", "VARCHAR", "Y", "N")
    ]
    mock_cursor.description = [("COLNAME",), ("TYPENAME",), ("NULLS",), ("KEYSEQ",)]

    mock_dbi_connection = Mock()
    mock_dbi_connection.cursor.return_value = mock_cursor
    mock_dbi.Connection.return_value = mock_dbi_connection

    mock_connection = Mock()
    mock_ibm_db.connect.return_value = mock_connection

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    columns = connector.get_columns("EMPLOYEES")

    assert isinstance(columns, list)
    assert len(columns) == 2
    assert columns[0]["name"] == "ID"


@patch('app.db.connectors.db2_connector.ibm_db')
@patch('app.db.connectors.db2_connector.ibm_db_dbi')
def test_db2_fetch_data(mock_dbi, mock_ibm_db):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.db2_connector import DB2Connector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("ID",), ("NAME",)]

    mock_dbi_connection = Mock()
    mock_dbi_connection.cursor.return_value = mock_cursor
    mock_dbi.Connection.return_value = mock_dbi_connection

    mock_connection = Mock()
    mock_ibm_db.connect.return_value = mock_connection

    connector = DB2Connector(
        host="localhost",
        port=50000,
        database="testdb",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("EMPLOYEES")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
