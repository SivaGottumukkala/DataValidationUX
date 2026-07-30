"""
PostgreSQL Connector - Concrete implementation for PostgreSQL databases
Supports PostgreSQL 9.6+, 10, 11, 12, 13, 14, 15, 16

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd

try:
    import psycopg2
    import psycopg2.extras
except ImportError:
    psycopg2 = None

from app.db.connectors.base_connector import BaseConnector


class PostgreSQLConnector(BaseConnector):
    """
    PostgreSQL database connector

    Example:
        connector = PostgreSQLConnector(
            host="localhost",
            port=5432,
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
        port: int = 5432,
        database: str = "postgres",
        user: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize PostgreSQL connector

        Args:
            host: Database host
            port: Database port (default 5432)
            database: Database name
            user: Database username
            password: Database password
            **kwargs: Additional psycopg2 connection parameters
        """
        super().__init__(db_type="postgresql", **kwargs)

        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection_params = kwargs

        # Build connection string
        self.connection_string = self._build_connection_string()

    def _build_connection_string(self) -> str:
        """
        Build PostgreSQL connection string

        Returns:
            Connection string for psycopg2
        """
        parts = []

        if self.host:
            parts.append(f"host={self.host}")
        if self.port:
            parts.append(f"port={self.port}")
        if self.database:
            parts.append(f"dbname={self.database}")
        if self.user:
            parts.append(f"user={self.user}")
        if self.password:
            parts.append(f"password={self.password}")

        return " ".join(parts)

    def connect(self) -> None:
        """
        Establish connection to PostgreSQL database

        Raises:
            ImportError: If psycopg2 not installed
            Exception: If connection fails
        """
        if psycopg2 is None:
            raise ImportError(
                "psycopg2 is not installed. Install with: pip install psycopg2-binary"
            )

        try:
            self._connection = psycopg2.connect(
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
            raise Exception(f"Failed to connect to PostgreSQL: {e}")

    def disconnect(self) -> None:
        """Close PostgreSQL connection"""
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
        Get list of tables in PostgreSQL database

        Args:
            schema: Optional schema name (default: public)

        Returns:
            List of table names
        """
        if schema:
            query = """
                SELECT tablename
                FROM pg_tables
                WHERE schemaname = %s
                ORDER BY tablename
            """
            result = self.execute_query(query, (schema,))
        else:
            query = """
                SELECT tablename
                FROM pg_tables
                WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
                ORDER BY tablename
            """
            result = self.execute_query(query)

        return result.iloc[:, 0].tolist()

    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get column information for PostgreSQL table

        Args:
            table_name: Name of the table
            schema: Optional schema name (default: public)

        Returns:
            List of column info dictionaries
        """
        if schema is None:
            schema = "public"

        query = """
            SELECT
                c.column_name,
                c.data_type,
                c.is_nullable,
                CASE WHEN pk.column_name IS NOT NULL THEN 'YES' ELSE 'NO' END as is_primary_key
            FROM information_schema.columns c
            LEFT JOIN (
                SELECT kcu.column_name
                FROM information_schema.table_constraints tc
                JOIN information_schema.key_column_usage kcu
                  ON tc.constraint_name = kcu.constraint_name
                  AND tc.table_schema = kcu.table_schema
                WHERE tc.constraint_type = 'PRIMARY KEY'
                  AND tc.table_schema = %s
                  AND tc.table_name = %s
            ) pk ON c.column_name = pk.column_name
            WHERE c.table_schema = %s
              AND c.table_name = %s
            ORDER BY c.ordinal_position
        """

        result = self.execute_query(query, (schema, table_name, schema, table_name))

        # Convert to list of dicts
        columns = []
        for _, row in result.iterrows():
            columns.append({
                "name": row["column_name"],
                "type": row["data_type"],
                "nullable": row["is_nullable"] == "YES",
                "primary_key": row["is_primary_key"] == "YES"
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
        Fetch data from PostgreSQL table

        Args:
            table_name: Name of the table
            schema: Optional schema name (default: public)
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
            full_table_name = f"{schema}.{table_name}"
        else:
            full_table_name = table_name

        # Build query
        query = f"SELECT {col_list} FROM {full_table_name}"

        # Add WHERE clause
        if where_clause:
            query += f" WHERE {where_clause}"

        # Add LIMIT
        if limit:
            query += f" LIMIT {limit}"

        return self.execute_query(query)
