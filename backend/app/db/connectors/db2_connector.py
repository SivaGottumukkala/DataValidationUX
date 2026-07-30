"""
DB2 Connector - Concrete implementation for IBM DB2 databases
Supports DB2 LUW (Linux, Unix, Windows) v9.7, 10.x, 11.x

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import List, Dict, Any, Optional
import pandas as pd

try:
    import ibm_db
    import ibm_db_dbi
except ImportError:
    ibm_db = None
    ibm_db_dbi = None

from app.db.connectors.base_connector import BaseConnector


class DB2Connector(BaseConnector):
    """
    IBM DB2 database connector

    Example:
        connector = DB2Connector(
            host="localhost",
            port=50000,
            database="mydb",
            user="username",
            password="password"
        )

        with connector:
            data = connector.fetch_data("EMPLOYEES")
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 50000,
        database: str = "sample",
        user: Optional[str] = None,
        password: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize DB2 connector

        Args:
            host: Database host
            port: Database port (default 50000)
            database: Database name
            user: Database username
            password: Database password
            **kwargs: Additional connection parameters
        """
        super().__init__(db_type="db2", **kwargs)

        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection_params = kwargs

        # Build connection string
        self.connection_string = self._build_connection_string()

    def _build_connection_string(self) -> str:
        """Build DB2 connection string"""
        return (
            f"DATABASE={self.database};"
            f"HOSTNAME={self.host};"
            f"PORT={self.port};"
            f"PROTOCOL=TCPIP;"
            f"UID={self.user};"
            f"PWD={self.password};"
        )

    def connect(self) -> None:
        """Establish connection to DB2 database"""
        if ibm_db is None or ibm_db_dbi is None:
            raise ImportError(
                "ibm_db is not installed. Install with: pip install ibm_db"
            )

        try:
            self._connection = ibm_db.connect(self.connection_string, "", "")
            self._dbi_connection = ibm_db_dbi.Connection(self._connection)
            self._is_connected = True
        except Exception as e:
            self._is_connected = False
            raise Exception(f"Failed to connect to DB2: {e}")

    def disconnect(self) -> None:
        """Close DB2 connection"""
        if self._connection:
            try:
                ibm_db.close(self._connection)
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

        cursor = self._dbi_connection.cursor()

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
        """Get list of tables in DB2 database"""
        if schema:
            query = """
                SELECT TABNAME
                FROM SYSCAT.TABLES
                WHERE TABSCHEMA = ?
                  AND TYPE = 'T'
                ORDER BY TABNAME
            """
            result = self.execute_query(query, (schema.upper(),))
        else:
            query = """
                SELECT TABNAME
                FROM SYSCAT.TABLES
                WHERE TYPE = 'T'
                  AND TABSCHEMA NOT IN ('SYSIBM', 'SYSCAT', 'SYSSTAT', 'SYSFUN', 'SYSPROC')
                ORDER BY TABNAME
            """
            result = self.execute_query(query)

        return result.iloc[:, 0].tolist()

    def get_columns(
        self,
        table_name: str,
        schema: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get column information for DB2 table"""
        if schema:
            query = """
                SELECT COLNAME, TYPENAME, NULLS, KEYSEQ
                FROM SYSCAT.COLUMNS
                WHERE TABSCHEMA = ?
                  AND TABNAME = ?
                ORDER BY COLNO
            """
            result = self.execute_query(query, (schema.upper(), table_name.upper()))
        else:
            query = """
                SELECT COLNAME, TYPENAME, NULLS, KEYSEQ
                FROM SYSCAT.COLUMNS
                WHERE TABNAME = ?
                ORDER BY COLNO
            """
            result = self.execute_query(query, (table_name.upper(),))

        columns = []
        for _, row in result.iterrows():
            # KEYSEQ can be string or int, handle both
            keyseq = row["KEYSEQ"]
            is_pk = False
            if keyseq is not None and keyseq != "N":
                try:
                    is_pk = int(keyseq) > 0 if isinstance(keyseq, (int, float, str)) else False
                except (ValueError, TypeError):
                    is_pk = keyseq == "Y"

            columns.append({
                "name": row["COLNAME"],
                "type": row["TYPENAME"],
                "nullable": row["NULLS"] == "Y",
                "primary_key": is_pk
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
        """Fetch data from DB2 table"""
        if columns:
            col_list = ", ".join(columns)
        else:
            col_list = "*"

        if schema:
            full_table_name = f"{schema}.{table_name}"
        else:
            full_table_name = table_name

        query = f"SELECT {col_list} FROM {full_table_name}"

        if where_clause:
            query += f" WHERE {where_clause}"

        if limit:
            query += f" FETCH FIRST {limit} ROWS ONLY"

        return self.execute_query(query)
