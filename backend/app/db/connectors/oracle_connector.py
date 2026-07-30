"""
Oracle Connector - Concrete implementation for Oracle databases
Supports Oracle 11g, 12c, 19c, 21c, 23c

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd

try:
    import cx_Oracle
except ImportError:
    cx_Oracle = None

from app.db.connectors.base_connector import BaseConnector


class OracleConnector(BaseConnector):
    """
    Oracle database connector

    Supports connection via:
    - Service Name (recommended)
    - SID (legacy)

    Example:
        connector = OracleConnector(
            host="localhost",
            port=1521,
            service_name="ORCL",
            user="username",
            password="password"
        )

        with connector:
            data = connector.fetch_data("EMPLOYEES")
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 1521,
        service_name: Optional[str] = None,
        sid: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize Oracle connector

        Args:
            host: Database host
            port: Database port (default 1521)
            service_name: Oracle service name (recommended)
            sid: Oracle SID (legacy, use service_name instead)
            user: Database username
            password: Database password
            **kwargs: Additional cx_Oracle connection parameters
        """
        super().__init__(db_type="oracle", **kwargs)

        self.host = host
        self.port = port
        self.service_name = service_name
        self.sid = sid
        self.user = user
        self.password = password
        self.connection_params = kwargs

        # Build connection string
        self.connection_string = self._build_dsn()

    def _build_dsn(self) -> str:
        """
        Build Oracle DSN (Data Source Name)

        Returns:
            DSN string for cx_Oracle
        """
        if cx_Oracle is None:
            return f"{self.host}:{self.port}/{self.service_name or self.sid}"

        if self.service_name:
            # Use service name (recommended)
            dsn = cx_Oracle.makedsn(
                self.host,
                self.port,
                service_name=self.service_name
            )
        elif self.sid:
            # Use SID (legacy)
            dsn = cx_Oracle.makedsn(
                self.host,
                self.port,
                sid=self.sid
            )
        else:
            raise ValueError("Either service_name or sid must be provided")

        return dsn

    def connect(self) -> None:
        """
        Establish connection to Oracle database

        Raises:
            ImportError: If cx_Oracle not installed
            Exception: If connection fails
        """
        if cx_Oracle is None:
            raise ImportError(
                "cx_Oracle is not installed. Install with: pip install cx_Oracle"
            )

        try:
            self._connection = cx_Oracle.connect(
                user=self.user,
                password=self.password,
                dsn=self.connection_string,
                **self.connection_params
            )
            self._is_connected = True
        except Exception as e:
            self._is_connected = False
            raise Exception(f"Failed to connect to Oracle: {e}")

    def disconnect(self) -> None:
        """Close Oracle connection"""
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
        Get list of tables in Oracle database

        Args:
            schema: Optional schema name (default: current user schema)

        Returns:
            List of table names
        """
        if schema:
            query = """
                SELECT table_name
                FROM all_tables
                WHERE owner = :schema
                ORDER BY table_name
            """
            result = self.execute_query(query, {"schema": schema.upper()})
        else:
            query = """
                SELECT table_name
                FROM user_tables
                ORDER BY table_name
            """
            result = self.execute_query(query)

        return result.iloc[:, 0].tolist()

    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get column information for Oracle table

        Args:
            table_name: Name of the table
            schema: Optional schema name

        Returns:
            List of column info dictionaries
        """
        if schema:
            query = """
                SELECT
                    c.column_name,
                    c.data_type,
                    c.nullable,
                    CASE WHEN pk.column_name IS NOT NULL THEN 'Y' ELSE 'N' END as primary_key
                FROM all_tab_columns c
                LEFT JOIN (
                    SELECT cols.column_name
                    FROM all_constraints cons
                    JOIN all_cons_columns cols ON cons.constraint_name = cols.constraint_name
                    WHERE cons.constraint_type = 'P'
                      AND cons.owner = :schema
                      AND cons.table_name = :table_name
                ) pk ON c.column_name = pk.column_name
                WHERE c.owner = :schema
                  AND c.table_name = :table_name
                ORDER BY c.column_id
            """
            result = self.execute_query(
                query,
                {"schema": schema.upper(), "table_name": table_name.upper()}
            )
        else:
            query = """
                SELECT
                    c.column_name,
                    c.data_type,
                    c.nullable,
                    CASE WHEN pk.column_name IS NOT NULL THEN 'Y' ELSE 'N' END as primary_key
                FROM user_tab_columns c
                LEFT JOIN (
                    SELECT cols.column_name
                    FROM user_constraints cons
                    JOIN user_cons_columns cols ON cons.constraint_name = cols.constraint_name
                    WHERE cons.constraint_type = 'P'
                      AND cons.table_name = :table_name
                ) pk ON c.column_name = pk.column_name
                WHERE c.table_name = :table_name
                ORDER BY c.column_id
            """
            result = self.execute_query(query, {"table_name": table_name.upper()})

        # Convert to list of dicts
        columns = []
        for _, row in result.iterrows():
            columns.append({
                "name": row["COLUMN_NAME"],
                "type": row["DATA_TYPE"],
                "nullable": row["NULLABLE"] == "Y",
                "primary_key": row["PRIMARY_KEY"] == "Y"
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
        Fetch data from Oracle table

        Args:
            table_name: Name of the table
            schema: Optional schema name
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

        # Add LIMIT using ROWNUM (Oracle 11g compatible)
        # For Oracle 12c+, could use FETCH FIRST
        if limit:
            if where_clause:
                query = f"SELECT * FROM ({query}) WHERE ROWNUM <= {limit}"
            else:
                query += f" WHERE ROWNUM <= {limit}"

        return self.execute_query(query)
