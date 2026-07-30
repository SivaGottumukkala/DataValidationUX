"""
MySQL Connector - Concrete implementation for MySQL databases
Supports MySQL 5.7, 8.0, 8.1, 8.2 and MariaDB 10.x

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd

try:
    import mysql.connector as mysql_connector
except ImportError:
    mysql_connector = None

from app.db.connectors.base_connector import BaseConnector


class MySQLConnector(BaseConnector):
    """
    MySQL database connector

    Example:
        connector = MySQLConnector(
            host="localhost",
            port=3306,
            database="mydb",
            user="username",
            password="password"
        )

        with connector:
            data = connector.fetch_data("employees")
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 3306,
        database: str = "mysql",
        user: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize MySQL connector

        Args:
            host: Database host
            port: Database port (default 3306)
            database: Database name
            user: Database username
            password: Database password
            **kwargs: Additional mysql.connector connection parameters
        """
        super().__init__(db_type="mysql", **kwargs)

        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection_params = kwargs

        # Build connection string (for display purposes)
        self.connection_string = f"mysql://{user}@{host}:{port}/{database}"

    def connect(self) -> None:
        """
        Establish connection to MySQL database

        Raises:
            ImportError: If mysql.connector not installed
            Exception: If connection fails
        """
        if mysql_connector is None:
            raise ImportError(
                "mysql-connector-python is not installed. Install with: pip install mysql-connector-python"
            )

        try:
            self._connection = mysql_connector.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                **self.connection_params
            )
            self._is_connected = True
        except Exception as e:
            self._is_connected = False
            raise Exception(f"Failed to connect to MySQL: {e}")

    def disconnect(self) -> None:
        """Close MySQL connection"""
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
            df = pd.DataFrame(rows, columns=columns)

            return df

        finally:
            cursor.close()

    def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """
        Get list of tables in MySQL database

        Args:
            schema: Optional database/schema name (default: current database)

        Returns:
            List of table names
        """
        if schema:
            query = """
                SELECT TABLE_NAME
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_SCHEMA = %s
                  AND TABLE_TYPE = 'BASE TABLE'
                ORDER BY TABLE_NAME
            """
            result = self.execute_query(query, (schema,))
        else:
            query = """
                SELECT TABLE_NAME
                FROM INFORMATION_SCHEMA.TABLES
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_TYPE = 'BASE TABLE'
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
        Get column information for MySQL table

        Args:
            table_name: Name of the table
            schema: Optional database/schema name (default: current database)

        Returns:
            List of column info dictionaries
        """
        if schema:
            query = """
                SELECT
                    COLUMN_NAME,
                    DATA_TYPE,
                    IS_NULLABLE,
                    COLUMN_KEY
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = %s
                  AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
            """
            result = self.execute_query(query, (schema, table_name))
        else:
            query = """
                SELECT
                    COLUMN_NAME,
                    DATA_TYPE,
                    IS_NULLABLE,
                    COLUMN_KEY
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
            """
            result = self.execute_query(query, (table_name,))

        # Convert to list of dicts
        columns = []
        for _, row in result.iterrows():
            columns.append({
                "name": row["COLUMN_NAME"],
                "type": row["DATA_TYPE"],
                "nullable": row["IS_NULLABLE"] == "YES",
                "primary_key": row["COLUMN_KEY"] == "PRI"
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
        Fetch data from MySQL table

        Args:
            table_name: Name of the table
            schema: Optional database/schema name
            columns: Optional list of columns (None = all)
            where_clause: Optional WHERE clause
            limit: Optional row limit

        Returns:
            DataFrame with table data
        """
        # Build column list
        if columns:
            col_list = ", ".join([f"`{col}`" for col in columns])
        else:
            col_list = "*"

        # Build table name
        if schema:
            full_table_name = f"`{schema}`.`{table_name}`"
        else:
            full_table_name = f"`{table_name}`"

        # Build query
        query = f"SELECT {col_list} FROM {full_table_name}"

        # Add WHERE clause
        if where_clause:
            query += f" WHERE {where_clause}"

        # Add LIMIT
        if limit:
            query += f" LIMIT {limit}"

        return self.execute_query(query)
