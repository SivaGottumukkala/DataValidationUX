"""
SQL Server Connector - Concrete implementation for Microsoft SQL Server databases
Supports SQL Server 2012, 2014, 2016, 2017, 2019, 2022

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd

try:
    import pyodbc
except ImportError:
    pyodbc = None

from app.db.connectors.base_connector import BaseConnector


class SQLServerConnector(BaseConnector):
    """
    SQL Server database connector

    Supports:
    - SQL Server Authentication (user/password)
    - Windows Authentication (trusted_connection=True)

    Example:
        # SQL Server Authentication
        connector = SQLServerConnector(
            server="localhost",
            database="mydb",
            user="username",
            password="password"
        )

        # Windows Authentication
        connector = SQLServerConnector(
            server="localhost",
            database="mydb",
            trusted_connection=True
        )

        with connector:
            data = connector.fetch_data("employees")
    """

    def __init__(
        self,
        server: str = "localhost",
        database: str = "master",
        user: Optional[str] = None,
        password: Optional[str] = None,
        trusted_connection: bool = False,
        driver: str = "ODBC Driver 17 for SQL Server",
        **kwargs
    ):
        """
        Initialize SQL Server connector

        Args:
            server: Database server (can include instance: 'server\\instance')
            database: Database name
            user: Database username (for SQL Server auth)
            password: Database password (for SQL Server auth)
            trusted_connection: Use Windows Authentication
            driver: ODBC driver name
            **kwargs: Additional pyodbc connection parameters
        """
        super().__init__(db_type="sqlserver", **kwargs)

        self.server = server
        self.database = database
        self.user = user
        self.password = password
        self.trusted_connection = trusted_connection
        self.driver = driver
        self.connection_params = kwargs

        # Build connection string
        self.connection_string = self._build_connection_string()

    def _build_connection_string(self) -> str:
        """
        Build SQL Server ODBC connection string

        Returns:
            ODBC connection string for pyodbc
        """
        parts = []

        parts.append(f"DRIVER={{{self.driver}}}")
        parts.append(f"SERVER={self.server}")
        parts.append(f"DATABASE={self.database}")

        if self.trusted_connection:
            # Windows Authentication
            parts.append("Trusted_Connection=yes")
        else:
            # SQL Server Authentication
            if self.user:
                parts.append(f"UID={self.user}")
            if self.password:
                parts.append(f"PWD={self.password}")

        return ";".join(parts)

    def connect(self) -> None:
        """
        Establish connection to SQL Server database

        Raises:
            ImportError: If pyodbc not installed
            Exception: If connection fails
        """
        if pyodbc is None:
            raise ImportError(
                "pyodbc is not installed. Install with: pip install pyodbc"
            )

        try:
            self._connection = pyodbc.connect(
                self.connection_string,
                **self.connection_params
            )
            self._is_connected = True
        except Exception as e:
            self._is_connected = False
            raise Exception(f"Failed to connect to SQL Server: {e}")

    def disconnect(self) -> None:
        """Close SQL Server connection"""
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
        """
        Execute SQL query and return results as DataFrame

        Args:
            query: SQL query string
            params: Optional query parameters

        Returns:
            DataFrame with query results

        Raises:
            Exception: If not connected or query fails
        """
        if not self.is_connected:
            raise Exception("Not connected to database. Call connect() first.")

        cursor = self._connection.cursor()

        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            # Get column names
            columns = [desc[0] for desc in cursor.description]

            # Fetch data
            rows = cursor.fetchall()

            # Create DataFrame
            df = pd.DataFrame([tuple(row) for row in rows], columns=columns)

            return df

        finally:
            cursor.close()

    def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """
        Get list of tables in SQL Server database

        Args:
            schema: Optional schema name (default: dbo)

        Returns:
            List of table names
        """
        if schema:
            query = """
                SELECT TABLE_NAME
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_TYPE = 'BASE TABLE'
                  AND TABLE_SCHEMA = ?
                ORDER BY TABLE_NAME
            """
            result = self.execute_query(query, (schema,))
        else:
            query = """
                SELECT TABLE_NAME
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_TYPE = 'BASE TABLE'
                  AND TABLE_SCHEMA NOT IN ('sys', 'INFORMATION_SCHEMA')
                ORDER BY TABLE_NAME
            """
            result = self.execute_query(query)

        return result.iloc[:, 0].tolist()

    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get column information for SQL Server table

        Args:
            table_name: Name of the table
            schema: Optional schema name (default: dbo)

        Returns:
            List of column info dictionaries
        """
        if schema is None:
            schema = "dbo"

        query = """
            SELECT
                c.COLUMN_NAME,
                c.DATA_TYPE,
                c.IS_NULLABLE,
                CASE WHEN pk.COLUMN_NAME IS NOT NULL THEN 'YES' ELSE 'NO' END as IS_PRIMARY_KEY
            FROM INFORMATION_SCHEMA.COLUMNS c
            LEFT JOIN (
                SELECT ku.COLUMN_NAME
                FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
                JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE ku
                  ON tc.CONSTRAINT_NAME = ku.CONSTRAINT_NAME
                WHERE tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
                  AND tc.TABLE_SCHEMA = ?
                  AND tc.TABLE_NAME = ?
            ) pk ON c.COLUMN_NAME = pk.COLUMN_NAME
            WHERE c.TABLE_SCHEMA = ?
              AND c.TABLE_NAME = ?
            ORDER BY c.ORDINAL_POSITION
        """

        result = self.execute_query(query, (schema, table_name, schema, table_name))

        # Convert to list of dicts
        columns = []
        for _, row in result.iterrows():
            columns.append({
                "name": row["COLUMN_NAME"],
                "type": row["DATA_TYPE"],
                "nullable": row["IS_NULLABLE"] == "YES",
                "primary_key": row["IS_PRIMARY_KEY"] == "YES"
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
        """
        Fetch data from SQL Server table

        Args:
            table_name: Name of the table
            schema: Optional schema name (default: dbo)
            columns: Optional list of columns (None = all)
            where_clause: Optional WHERE clause
            limit: Optional row limit

        Returns:
            DataFrame with table data
        """
        # Build column list
        if columns:
            col_list = ", ".join(columns)
        else:
            col_list = "*"

        # Build table name
        if schema:
            full_table_name = f"[{schema}].[{table_name}]"
        else:
            full_table_name = f"[{table_name}]"

        # Build query with TOP (SQL Server style)
        if limit:
            query = f"SELECT TOP {limit} {col_list} FROM {full_table_name}"
        else:
            query = f"SELECT {col_list} FROM {full_table_name}"

        # Add WHERE clause
        if where_clause:
            query += f" WHERE {where_clause}"

        return self.execute_query(query)
