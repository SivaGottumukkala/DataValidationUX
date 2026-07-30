"""
Connector Factory - Factory pattern for creating database connectors
Simplifies connector creation and management

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import Dict, Any, List, Optional, Type
from urllib.parse import urlparse

from app.db.connectors.base_connector import BaseConnector
from app.db.connectors.oracle_connector import OracleConnector
from app.db.connectors.postgresql_connector import PostgreSQLConnector
from app.db.connectors.sqlserver_connector import SQLServerConnector
from app.db.connectors.mysql_connector import MySQLConnector
from app.db.connectors.db2_connector import DB2Connector
from app.db.connectors.informix_connector import InformixConnector
from app.db.connectors.sqlite_connector import SQLiteConnector


class ConnectorFactory:
    """
    Factory for creating database connectors

    Example:
        # Create Oracle connector
        connector = ConnectorFactory.create(
            db_type="oracle",
            host="localhost",
            port=1521,
            service_name="ORCL",
            user="username",
            password="password"
        )

        # Check supported databases
        supported = ConnectorFactory.get_supported_databases()

        # Create from connection string
        connector = ConnectorFactory.create_from_connection_string(
            "postgresql://user:pass@localhost:5432/mydb"
        )
    """

    # Registry of available connectors
    _registry: Dict[str, Type[BaseConnector]] = {
        "oracle": OracleConnector,
        "postgresql": PostgreSQLConnector,
        "sqlserver": SQLServerConnector,
        "mysql": MySQLConnector,
        "db2": DB2Connector,
        "informix": InformixConnector,
        "sqlite": SQLiteConnector,
    }

    # Connector metadata
    _connector_info: Dict[str, Dict[str, Any]] = {
        "oracle": {
            "name": "Oracle Database",
            "class": OracleConnector,
            "driver": "cx_Oracle",
            "versions": ["11g", "12c", "19c", "21c", "23c"]
        },
        "postgresql": {
            "name": "PostgreSQL",
            "class": PostgreSQLConnector,
            "driver": "psycopg2",
            "versions": ["9.6+", "10", "11", "12", "13", "14", "15", "16"]
        },
        "sqlserver": {
            "name": "Microsoft SQL Server",
            "class": SQLServerConnector,
            "driver": "pyodbc",
            "versions": ["2012", "2014", "2016", "2017", "2019", "2022"]
        },
        "mysql": {
            "name": "MySQL",
            "class": MySQLConnector,
            "driver": "mysql-connector-python",
            "versions": ["5.7", "8.0", "8.1", "8.2", "MariaDB 10.x"]
        },
        "db2": {
            "name": "IBM DB2",
            "class": DB2Connector,
            "driver": "ibm_db",
            "versions": ["9.7", "10.x", "11.x"]
        },
        "informix": {
            "name": "IBM Informix",
            "class": InformixConnector,
            "driver": "pyodbc",
            "versions": ["11.x", "12.x", "14.x"]
        },
        "sqlite": {
            "name": "SQLite",
            "class": SQLiteConnector,
            "driver": "sqlite3 (built-in)",
            "versions": ["3.x"]
        },
    }

    @classmethod
    def create(cls, db_type: str, **kwargs) -> BaseConnector:
        """
        Create a database connector

        Args:
            db_type: Type of database (oracle, postgresql, sqlserver, mysql, db2, informix, sqlite)
            **kwargs: Connection parameters specific to the database type

        Returns:
            Database connector instance

        Raises:
            ValueError: If database type is not supported

        Example:
            connector = ConnectorFactory.create(
                db_type="postgresql",
                host="localhost",
                port=5432,
                database="mydb",
                user="username",
                password="password"
            )
        """
        # Normalize db_type to lowercase
        db_type_lower = db_type.lower()

        if db_type_lower not in cls._registry:
            supported = ", ".join(cls._registry.keys())
            raise ValueError(
                f"Unsupported database type: '{db_type}'. "
                f"Supported types: {supported}"
            )

        connector_class = cls._registry[db_type_lower]
        return connector_class(**kwargs)

    @classmethod
    def get_supported_databases(cls) -> List[str]:
        """
        Get list of supported database types

        Returns:
            List of supported database type names
        """
        return list(cls._registry.keys())

    @classmethod
    def is_supported(cls, db_type: str) -> bool:
        """
        Check if a database type is supported

        Args:
            db_type: Database type to check

        Returns:
            True if supported, False otherwise
        """
        return db_type.lower() in cls._registry

    @classmethod
    def register(cls, db_type: str, connector_class: Type[BaseConnector]) -> None:
        """
        Register a custom connector

        Args:
            db_type: Unique identifier for the database type
            connector_class: Connector class (must inherit from BaseConnector)

        Raises:
            TypeError: If connector_class doesn't inherit from BaseConnector

        Example:
            class CustomConnector(BaseConnector):
                # Implementation...
                pass

            ConnectorFactory.register("custom", CustomConnector)
        """
        if not issubclass(connector_class, BaseConnector):
            raise TypeError(
                f"Connector class must inherit from BaseConnector, "
                f"got {connector_class}"
            )

        cls._registry[db_type.lower()] = connector_class

    @classmethod
    def get_connector_info(cls, db_type: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a connector

        Args:
            db_type: Database type

        Returns:
            Dictionary with connector information or None if not found
        """
        return cls._connector_info.get(db_type.lower())

    @classmethod
    def create_from_connection_string(cls, connection_string: str) -> BaseConnector:
        """
        Create connector from connection string

        Supports formats:
        - postgresql://user:pass@host:port/database
        - mysql://user:pass@host:port/database
        - sqlite:///path/to/database.db

        Args:
            connection_string: Database connection string URL

        Returns:
            Database connector instance

        Raises:
            ValueError: If connection string format is invalid

        Example:
            connector = ConnectorFactory.create_from_connection_string(
                "postgresql://user:pass@localhost:5432/mydb"
            )
        """
        try:
            parsed = urlparse(connection_string)
            db_type = parsed.scheme

            if not cls.is_supported(db_type):
                raise ValueError(f"Unsupported database type in connection string: {db_type}")

            # Extract connection parameters
            params = {}

            if db_type == "sqlite":
                # SQLite format: sqlite:///path/to/db.db
                params["database"] = parsed.path.lstrip("/")
            else:
                # Standard format: scheme://user:pass@host:port/database
                params["host"] = parsed.hostname
                params["port"] = parsed.port
                params["user"] = parsed.username
                params["password"] = parsed.password

                if db_type == "sqlserver":
                    params["server"] = parsed.hostname
                    params["database"] = parsed.path.lstrip("/")
                elif db_type == "informix":
                    params["server"] = parsed.hostname.split(".")[0]  # Extract server name
                    params["database"] = parsed.path.lstrip("/")
                else:
                    params["database"] = parsed.path.lstrip("/")

            return cls.create(db_type, **params)

        except Exception as e:
            raise ValueError(f"Invalid connection string format: {e}")
