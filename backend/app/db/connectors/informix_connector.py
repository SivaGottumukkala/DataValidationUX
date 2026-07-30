"""
Informix Connector - Concrete implementation for Informix databases
Supports Informix 11.x, 12.x, 14.x

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd

try:
    import pyodbc
except ImportError:
    pyodbc = None

from app.db.connectors.base_connector import BaseConnector


class InformixConnector(BaseConnector):
    """
    Informix database connector

    Example:
        connector = InformixConnector(
            server="informix_server",
            database="mydb",
            host="localhost",
            user="username",
            password="password"
        )

        with connector:
            data = connector.fetch_data("employees")
    """

    def __init__(
        self,
        server: str,
        database: str,
        host: str = "localhost",
        port: int = 9088,
        user: Optional[str] = None,
        password: Optional[str] = None,
        driver: str = "IBM INFORMIX ODBC DRIVER",
        **kwargs
    ):
        """
        Initialize Informix connector

        Args:
            server: Informix server name
            database: Database name
            host: Database host
            port: Database port (default 9088)
            user: Database username
            password: Database password
            driver: ODBC driver name
            **kwargs: Additional connection parameters
        """
        super().__init__(db_type="informix", **kwargs)

        self.server = server
        self.database = database
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.driver = driver
        self.connection_params = kwargs

        self.connection_string = self._build_connection_string()

    def _build_connection_string(self) -> str:
        """Build Informix ODBC connection string"""
        parts = []
        parts.append(f"DRIVER={{{self.driver}}}")
        parts.append(f"SERVER={self.server}")
        parts.append(f"DATABASE={self.database}")
        parts.append(f"HOST={self.host}")
        parts.append(f"SERVICE={self.port}")
        parts.append(f"PROTOCOL=onsoctcp")

        if self.user:
            parts.append(f"UID={self.user}")
        if self.password:
            parts.append(f"PWD={self.password}")

        return ";".join(parts)

    def connect(self) -> None:
        """Establish connection to Informix database"""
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
            raise Exception(f"Failed to connect to Informix: {e}")

    def disconnect(self) -> None:
        """Close Informix connection"""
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
            df = pd.DataFrame([tuple(row) for row in rows], columns=columns)

            return df

        finally:
            cursor.close()

    def get_tables(self, schema: Optional[str] = None) -> List[str]:
        """Get list of tables in Informix database"""
        if schema:
            query = """
                SELECT tabname
                FROM systables
                WHERE owner = ?
                  AND tabtype = 'T'
                ORDER BY tabname
            """
            result = self.execute_query(query, (schema,))
        else:
            query = """
                SELECT tabname
                FROM systables
                WHERE tabtype = 'T'
                  AND tabid >= 100
                ORDER BY tabname
            """
            result = self.execute_query(query)

        return result.iloc[:, 0].tolist()

    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get column information for Informix table"""
        query = """
            SELECT colname, coltype
            FROM syscolumns
            WHERE tabid = (SELECT tabid FROM systables WHERE tabname = ?)
            ORDER BY colno
        """

        result = self.execute_query(query, (table_name.lower(),))

        columns = []
        for _, row in result.iterrows():
            columns.append({
                "name": row["colname"],
                "type": str(row["coltype"]),
                "nullable": True,
                "primary_key": False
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
        """Fetch data from Informix table"""
        if columns:
            col_list = ", ".join(columns)
        else:
            col_list = "*"

        if schema:
            full_table_name = f"{schema}:{table_name}"
        else:
            full_table_name = table_name

        query = f"SELECT {col_list} FROM {full_table_name}"

        if where_clause:
            query += f" WHERE {where_clause}"

        if limit:
            query = f"SELECT FIRST {limit} {col_list} FROM {full_table_name}"
            if where_clause:
                query += f" WHERE {where_clause}"

        return self.execute_query(query)
