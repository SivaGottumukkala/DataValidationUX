"""
Unit tests for Connector Factory & Registry
Factory pattern for creating database connectors dynamically
Following TDD: Write tests FIRST, then implement

🔴 RED PHASE: These tests will FAIL initially
"""

import pytest


# ============================================================================
# 🔴 RED: Connector Factory Tests
# ============================================================================

def test_connector_factory_exists():
    """Test that ConnectorFactory class can be imported"""
    from app.db.connector_factory import ConnectorFactory
    assert ConnectorFactory is not None


def test_factory_create_oracle_connector():
    """Test factory can create Oracle connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="oracle",
        host="localhost",
        port=1521,
        service_name="ORCL",
        user="user",
        password="pass"
    )

    assert connector is not None
    assert connector.db_type == "oracle"


def test_factory_create_postgresql_connector():
    """Test factory can create PostgreSQL connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="postgresql",
        host="localhost",
        port=5432,
        database="testdb",
        user="user",
        password="pass"
    )

    assert connector is not None
    assert connector.db_type == "postgresql"


def test_factory_create_sqlserver_connector():
    """Test factory can create SQL Server connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="sqlserver",
        server="localhost",
        database="testdb",
        user="user",
        password="pass"
    )

    assert connector is not None
    assert connector.db_type == "sqlserver"


def test_factory_create_mysql_connector():
    """Test factory can create MySQL connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="mysql",
        host="localhost",
        port=3306,
        database="testdb",
        user="user",
        password="pass"
    )

    assert connector is not None
    assert connector.db_type == "mysql"


def test_factory_create_db2_connector():
    """Test factory can create DB2 connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="db2",
        host="localhost",
        port=50000,
        database="testdb",
        user="user",
        password="pass"
    )

    assert connector is not None
    assert connector.db_type == "db2"


def test_factory_create_informix_connector():
    """Test factory can create Informix connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="informix",
        server="informix_server",
        database="testdb",
        host="localhost",
        user="user",
        password="pass"
    )

    assert connector is not None
    assert connector.db_type == "informix"


def test_factory_create_sqlite_connector():
    """Test factory can create SQLite connector"""
    from app.db.connector_factory import ConnectorFactory

    connector = ConnectorFactory.create(
        db_type="sqlite",
        database="test.db"
    )

    assert connector is not None
    assert connector.db_type == "sqlite"


def test_factory_invalid_db_type():
    """Test factory raises error for invalid database type"""
    from app.db.connector_factory import ConnectorFactory

    with pytest.raises(ValueError):
        ConnectorFactory.create(db_type="invalid_db")


def test_factory_get_supported_databases():
    """Test factory can list supported database types"""
    from app.db.connector_factory import ConnectorFactory

    supported = ConnectorFactory.get_supported_databases()

    assert isinstance(supported, list)
    assert "oracle" in supported
    assert "postgresql" in supported
    assert "sqlserver" in supported
    assert "mysql" in supported
    assert "db2" in supported
    assert "informix" in supported
    assert "sqlite" in supported


def test_factory_is_supported():
    """Test factory can check if database type is supported"""
    from app.db.connector_factory import ConnectorFactory

    assert ConnectorFactory.is_supported("oracle") is True
    assert ConnectorFactory.is_supported("postgresql") is True
    assert ConnectorFactory.is_supported("invalid") is False


def test_factory_register_custom_connector():
    """Test factory can register custom connector"""
    from app.db.connector_factory import ConnectorFactory
    from app.db.connectors.base_connector import BaseConnector

    class CustomConnector(BaseConnector):
        def connect(self):
            pass
        def disconnect(self):
            pass
        def execute_query(self, query, params=None):
            pass
        def get_tables(self, schema=None):
            pass
        def get_columns(self, table_name, schema=None):
            pass
        def fetch_data(self, table_name, schema=None, columns=None, where_clause=None, limit=None):
            pass

    ConnectorFactory.register("custom", CustomConnector)

    assert ConnectorFactory.is_supported("custom") is True


def test_factory_case_insensitive_db_type():
    """Test factory handles case-insensitive database types"""
    from app.db.connector_factory import ConnectorFactory

    connector1 = ConnectorFactory.create(db_type="ORACLE", host="localhost", service_name="ORCL", user="u", password="p")
    connector2 = ConnectorFactory.create(db_type="Oracle", host="localhost", service_name="ORCL", user="u", password="p")
    connector3 = ConnectorFactory.create(db_type="oracle", host="localhost", service_name="ORCL", user="u", password="p")

    assert connector1.db_type == "oracle"
    assert connector2.db_type == "oracle"
    assert connector3.db_type == "oracle"


def test_factory_get_connector_info():
    """Test factory can provide connector information"""
    from app.db.connector_factory import ConnectorFactory

    info = ConnectorFactory.get_connector_info("oracle")

    assert info is not None
    assert "name" in info
    assert "class" in info


def test_factory_create_from_connection_string():
    """Test factory can create connector from connection string"""
    from app.db.connector_factory import ConnectorFactory

    # PostgreSQL connection string format
    conn_str = "postgresql://user:pass@localhost:5432/testdb"
    connector = ConnectorFactory.create_from_connection_string(conn_str)

    assert connector is not None
    assert connector.db_type == "postgresql"
