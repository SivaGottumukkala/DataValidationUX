"""
SQLite Connector - Concrete implementation for SQLite databases
Supports SQLite 3.x (built-in with Python)

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd
import sqlite3

from app.db.connectors.base_connector import BaseConnector


class SQLiteConnector(BaseConnector):
    """
    SQLite database connector

    Example:
        # File-based database
        connector = SQLiteConnector(database="mydata.db")

        # In-memory database
        connector = SQLiteConnector(database=":memory:")

        with connector:
            data = connector.fetch_data("employees")
    """

    def __init__(
        self,
        database: str = ":memory:",
        **kwargs
    ):
        """
        Initialize SQLite connector

        Args:
            database: Database file path or ":memory:" for in-memory database
            **kwargs: Additional sqlite3 connection parameters
        """
        super().__init__(db_type="sqlite", **kwargs)

        self.database = database
        self.connection_params = kwargs
        self.connection_string = database

    def connect(self) -> None:
        """Establish connection to SQLite database"""
        try:
            self._connection = sqlite3.connect(
                self.database,
                **self.connection_params
            )
            self._is_connected = True
        except Exception as e:
            self._is_connected = False
            raise Exception(f"Failed to connect to SQLite: {e}")

    def disconnect(self) -> None:
        """Close SQLite connection"""
        if self._connection:
            try:
                self._connection.close()
            except Exception:
                pass
            finally:
                self._is_connected = False
                self._connection = None

    def execute_query(
        self,
        query: str,
        params: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """Execute SQL query and return results as DataFrame"""
        if not self.is_connected:
            raise Exception("Not connected to database. Call connect() first.")

        cursor = self._connection.cursor()

        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame(rows, columns=columns)

            return df

        finally:
            cursor.close()

    def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """Get list of tables in SQLite database"""
        query = """
            SELECT name
            FROM sqlite_master
            WHERE type='table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """

        result = self.execute_query(query)
        return result.iloc[:, 0].tolist()

    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get column information for SQLite table"""
        query = f"PRAGMA table_info({table_name})"

        result = self.execute_query(query)

        columns = []
        for _, row in result.iterrows():
            columns.append({
                "name": row["name"],
                "type": row["type"],
                "nullable": row["notnull"] == 0,
                "primary_key": row["pk"] > 0
            })

        return columns

    def fetch_data(
        self,
        table_name: str,
        schema: Optional[str] = None,
        columns: Optional[List[str]] = None,
        where_clause: Optional[str] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """Fetch data from SQLite table"""
        if columns:
            col_list = ", ".join(columns)
        else:
            col_list = "*"

        query = f"SELECT {col_list} FROM {table_name}"

        if where_clause:
            query += f" WHERE {where_clause}"

        if limit:
            query += f" LIMIT {limit}"

        return self.execute_query(query)
