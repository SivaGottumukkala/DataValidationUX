"""
Unit tests for Informix Connector
Concrete implementation of BaseConnector for Informix databases
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch


# ============================================================================
# 🔴 RED: Informix Connector Tests
# ============================================================================

def test_informix_connector_exists():
    """Test that InformixConnector class can be imported"""
    from app.db.connectors.informix_connector import InformixConnector
    assert InformixConnector is not None


def test_informix_connector_inherits_from_base():
    """Test that InformixConnector inherits from BaseConnector"""
    from app.db.connectors.informix_connector import InformixConnector
    from app.db.connectors.base_connector import BaseConnector

    assert issubclass(InformixConnector, BaseConnector)


def test_informix_connector_initialization():
    """Test InformixConnector can be initialized with connection params"""
    from app.db.connectors.informix_connector import InformixConnector

    connector = InformixConnector(
        server="informix_server",
        database="testdb",
        host="localhost",
        user="testuser",
        password="testpass"
    )

    assert connector.server == "informix_server"
    assert connector.database == "testdb"
    assert connector.host == "localhost"
    assert connector.user == "testuser"
    assert connector.db_type == "informix"


@patch('app.db.connectors.informix_connector.pyodbc')
def test_informix_connect(mock_pyodbc):
    """Test connect() establishes Informix connection"""
    from app.db.connectors.informix_connector import InformixConnector

    mock_connection = Mock()
    mock_pyodbc.connect.return_value = mock_connection

    connector = InformixConnector(
        server="informix_server",
        database="testdb",
        host="localhost",
        user="testuser",
        password="testpass"
    )

    connector.connect()

    assert connector.is_connected is True
    assert mock_pyodbc.connect.called


@patch('app.db.connectors.informix_connector.pyodbc')
def test_informix_get_tables(mock_pyodbc):
    """Test get_tables() returns list of table names"""
    from app.db.connectors.informix_connector import InformixConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [("employees",), ("departments",)]
    mock_cursor.description = [("tabname",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_pyodbc.connect.return_value = mock_connection

    connector = InformixConnector(
        server="informix_server",
        database="testdb",
        host="localhost",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    tables = connector.get_tables()

    assert isinstance(tables, list)
    assert len(tables) == 2


@patch('app.db.connectors.informix_connector.pyodbc')
def test_informix_fetch_data(mock_pyodbc):
    """Test fetch_data() retrieves table data"""
    from app.db.connectors.informix_connector import InformixConnector

    mock_cursor = Mock()
    mock_cursor.fetchall.return_value = [(1, "Alice"), (2, "Bob")]
    mock_cursor.description = [("id",), ("name",)]

    mock_connection = Mock()
    mock_connection.cursor.return_value = mock_cursor
    mock_pyodbc.connect.return_value = mock_connection

    connector = InformixConnector(
        server="informix_server",
        database="testdb",
        host="localhost",
        user="testuser",
        password="testpass"
    )

    connector.connect()
    data = connector.fetch_data("employees")

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 2
