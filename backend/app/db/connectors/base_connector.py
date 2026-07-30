"""
Base Connector - Abstract Base Class for All Database Connectors
Defines interface that all database connectors must implement

🟢 GREEN PHASE: Implementation to pass tests
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import pandas as pd


class BaseConnector(ABC):
    """
    Abstract base class for all database connectors.

    All database-specific connectors (Oracle, PostgreSQL, SQL Server, etc.)
    must inherit from this class and implement all abstract methods.

    Usage:
        class OracleConnector(BaseConnector):
            def connect(self):
                # Oracle-specific connection logic
                pass
            ...
    """

    def __init__(
        self,
        connection_string: Optional[str] = None,
        db_type: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize base connector

        Args:
            connection_string: Database connection string
            db_type: Type of database (e.g., "oracle", "postgresql")
            **kwargs: Additional connection parameters
        """
        self.connection_string = connection_string
        self.db_type = db_type
        self._is_connected = False
        self._connection = None
        self.connection_params = kwargs

    @property
    def is_connected(self) -> bool:
        """Check if connector is currently connected"""
        return self._is_connected

    @abstractmethod
    def connect(self) -> None:
        """
        Establish connection to database

        Must be implemented by subclasses with database-specific logic.

        Raises:
            ConnectionError: If connection fails
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """
        Close database connection

        Must be implemented by subclasses with database-specific logic.
        """
        pass

    @abstractmethod
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        Execute SQL query and return results as DataFrame

        Args:
            query: SQL query string
            params: Optional query parameters for parameterized queries

        Returns:
            DataFrame with query results

        Raises:
            QueryExecutionError: If query fails
        """
        pass

    @abstractmethod
    def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """
        Get list of tables in database or schema

        Args:
            schema: Optional schema name (database-specific)

        Returns:
            List of table names
        """
        pass

    @abstractmethod
    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get column information for a table

        Args:
            table_name: Name of the table
            schema: Optional schema name

        Returns:
            List of dicts with column info:
            [
                {
                    "name": "column_name",
                    "type": "data_type",
                    "nullable": True/False,
                    "primary_key": True/False
                },
                ...
            ]
        """
        pass

    @abstractmethod
    def fetch_data(
        self,
        table_name: str,
        schema: Optional[str] = None,
        columns: Optional[List[str]] = None,
        where_clause: Optional[str] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Fetch data from a table

        Args:
            table_name: Name of the table
            schema: Optional schema name
            columns: Optional list of columns to fetch (None = all)
            where_clause: Optional WHERE clause (without "WHERE" keyword)
            limit: Optional limit on number of rows

        Returns:
            DataFrame with table data
        """
        pass

    def test_connection(self) -> bool:
        """
        Test if connection can be established

        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.connect()
            self.disconnect()
            return True
        except Exception:
            return False

    def get_row_count(
        self,
        table_name: str,
        schema: Optional[str] = None,
        where_clause: Optional[str] = None
    ) -> int:
        """
        Get row count for a table

        Args:
            table_name: Name of the table
            schema: Optional schema name
            where_clause: Optional WHERE clause

        Returns:
            Number of rows
        """
        # Build query
        if schema:
            full_table_name = f"{schema}.{table_name}"
        else:
            full_table_name = table_name

        query = f"SELECT COUNT(*) as row_count FROM {full_table_name}"
        if where_clause:
            query += f" WHERE {where_clause}"

        result = self.execute_query(query)
        return int(result.iloc[0]['row_count'])

    def __enter__(self):
        """Support for context manager (with statement)"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Support for context manager (with statement)"""
        self.disconnect()
        return False

    def __repr__(self) -> str:
        """String representation"""
        return f"{self.__class__.__name__}(db_type='{self.db_type}', connected={self.is_connected})"
