# Enterprise Database Validation Platform - Part 2
## Sections 4-7: Discovery, Mapping, Validation Engine, and Billion-Record Strategy

---

<a name="section-4-database-discovery-engine"></a>
# SECTION 4 – DATABASE DISCOVERY ENGINE

## 4.1 Discovery Architecture

### 4.1.1 Discovery Orchestration Flow

```mermaid
graph TB
    Start[Start Discovery] --> ConnTest[Test Connection]
    ConnTest --> |Success| GetSchemas[Get Schemas]
    ConnTest --> |Failure| Error[Return Error]
    
    GetSchemas --> GetTables[Get Tables per Schema]
    GetTables --> GetColumns[Get Columns per Table]
    GetColumns --> GetPK[Get Primary Keys]
    GetPK --> GetFK[Get Foreign Keys]
    GetFK --> GetIndexes[Get Indexes]
    GetIndexes --> GetViews[Get Views]
    GetViews --> GetMV[Get Materialized Views]
    GetMV --> GetProcs[Get Stored Procedures]
    GetProcs --> Profile[Data Profiling]
    Profile --> ERD[Generate ERD]
    ERD --> Store[Store Metadata]
    Store --> End[Return Discovery Result]
```

### 4.1.2 Discovery Service Implementation

```python
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import asyncio

@dataclass
class TableMetadata:
    schema_name: str
    table_name: str
    table_type: str  # TABLE, VIEW, MATERIALIZED_VIEW
    row_count: int
    size_mb: float
    columns: List[Dict]
    primary_keys: List[str]
    foreign_keys: List[Dict]
    indexes: List[Dict]
    last_analyzed: datetime
    creation_date: datetime

@dataclass
class DatabaseMetadata:
    database_type: str
    database_version: str
    schemas: List[str]
    tables: List[TableMetadata]
    views: List[Dict]
    materialized_views: List[Dict]
    stored_procedures: List[Dict]
    total_tables: int
    total_size_mb: float
    discovery_timestamp: datetime

class DiscoveryEngine:
    """Database discovery engine"""
    
    def __init__(self, connector: BaseConnector):
        self.connector = connector
        self.metadata_cache = {}
    
    async def discover_database(self, deep_scan: bool = False) -> DatabaseMetadata:
        """
        Discover complete database structure
        
        Args:
            deep_scan: If True, perform data profiling on all tables
        
        Returns:
            DatabaseMetadata object with complete schema information
        """
        print(f"Starting database discovery (deep_scan={deep_scan})...")
        
        # Step 1: Get database version
        db_version = await self._get_database_version()
        
        # Step 2: Get all schemas
        schemas = await self.connector.get_schemas()
        print(f"Found {len(schemas)} schemas")
        
        # Step 3: Get tables, views, etc.
        all_tables = []
        all_views = []
        all_materialized_views = []
        total_size_mb = 0
        
        for schema in schemas:
            print(f"Discovering schema: {schema}")
            
            # Get tables
            table_names = await self.connector.get_tables(schema)
            
            # Process tables in parallel (batch of 10)
            batch_size = 10
            for i in range(0, len(table_names), batch_size):
                batch = table_names[i:i+batch_size]
                tasks = [self._discover_table(schema, table, deep_scan) for table in batch]
                table_metadatas = await asyncio.gather(*tasks)
                
                for metadata in table_metadatas:
                    if metadata:
                        all_tables.append(metadata)
                        total_size_mb += metadata.size_mb
            
            # Get views
            views = await self._discover_views(schema)
            all_views.extend(views)
            
            # Get materialized views
            mvs = await self._discover_materialized_views(schema)
            all_materialized_views.extend(mvs)
        
        # Step 4: Get stored procedures
        stored_procs = await self._discover_stored_procedures()
        
        # Step 5: Create metadata object
        metadata = DatabaseMetadata(
            database_type=self.connector.config.database_type,
            database_version=db_version,
            schemas=schemas,
            tables=all_tables,
            views=all_views,
            materialized_views=all_materialized_views,
            stored_procedures=stored_procs,
            total_tables=len(all_tables),
            total_size_mb=total_size_mb,
            discovery_timestamp=datetime.utcnow()
        )
        
        print(f"Discovery complete: {len(all_tables)} tables, {len(all_views)} views")
        return metadata
    
    async def _discover_table(self, schema: str, table: str, deep_scan: bool) -> TableMetadata:
        """Discover single table metadata"""
        try:
            # Get columns
            columns = await self.connector.get_columns(schema, table)
            
            # Get primary keys
            primary_keys = await self.connector.get_primary_keys(schema, table)
            
            # Get foreign keys
            foreign_keys = await self.connector.get_foreign_keys(schema, table)
            
            # Get indexes
            indexes = await self.connector.get_indexes(schema, table)
            
            # Get table stats
            stats = await self.connector.get_table_stats(schema, table)
            
            # Data profiling (if deep_scan enabled)
            if deep_scan:
                columns = await self._profile_columns(schema, table, columns)
            
            metadata = TableMetadata(
                schema_name=schema,
                table_name=table,
                table_type='TABLE',
                row_count=stats.get('row_count', 0),
                size_mb=stats.get('size_mb', 0),
                columns=columns,
                primary_keys=primary_keys,
                foreign_keys=foreign_keys,
                indexes=indexes,
                last_analyzed=stats.get('last_analyzed'),
                creation_date=stats.get('creation_date')
            )
            
            return metadata
        except Exception as e:
            print(f"Error discovering table {schema}.{table}: {str(e)}")
            return None
    
    async def _profile_columns(self, schema: str, table: str, columns: List[Dict]) -> List[Dict]:
        """
        Profile columns to get additional statistics
        - Null percentage
        - Distinct values count
        - Min/max values
        - Data distribution
        """
        for column in columns:
            col_name = column['column_name']
            data_type = column['data_type']
            
            try:
                # Get null percentage
                null_query = f"""
                    SELECT 
                        COUNT(*) as total_rows,
                        COUNT({col_name}) as non_null_rows
                    FROM {schema}.{table}
                """
                result = await self.connector.execute_query(null_query)
                total_rows = result.rows[0][0]
                non_null_rows = result.rows[0][1]
                null_percentage = ((total_rows - non_null_rows) / total_rows * 100) if total_rows > 0 else 0
                
                # Get distinct count
                distinct_query = f"SELECT COUNT(DISTINCT {col_name}) FROM {schema}.{table}"
                result = await self.connector.execute_query(distinct_query)
                distinct_count = result.rows[0][0]
                
                # Get min/max for numeric/date columns
                if data_type in ['NUMBER', 'INTEGER', 'BIGINT', 'NUMERIC', 'DECIMAL', 'FLOAT', 'DOUBLE']:
                    minmax_query = f"SELECT MIN({col_name}), MAX({col_name}) FROM {schema}.{table}"
                    result = await self.connector.execute_query(minmax_query)
                    min_value = result.rows[0][0]
                    max_value = result.rows[0][1]
                    
                    column['min_value'] = min_value
                    column['max_value'] = max_value
                
                column['null_percentage'] = round(null_percentage, 2)
                column['distinct_count'] = distinct_count
                column['distinct_percentage'] = round((distinct_count / total_rows * 100) if total_rows > 0 else 0, 2)
                
            except Exception as e:
                print(f"Error profiling column {col_name}: {str(e)}")
                continue
        
        return columns
    
    async def _discover_views(self, schema: str) -> List[Dict]:
        """Discover views in schema"""
        # Implementation varies by database type
        if isinstance(self.connector, OracleConnector):
            query = """
                SELECT view_name, text
                FROM all_views
                WHERE owner = :schema
                ORDER BY view_name
            """
        elif isinstance(self.connector, PostgreSQLConnector):
            query = """
                SELECT table_name, view_definition
                FROM information_schema.views
                WHERE table_schema = $1
                ORDER BY table_name
            """
        else:
            return []
        
        result = await self.connector.execute_query(query, {"schema": schema})
        views = []
        for row in result.rows:
            views.append({
                "schema": schema,
                "view_name": row[0],
                "definition": row[1]
            })
        return views
    
    async def _discover_materialized_views(self, schema: str) -> List[Dict]:
        """Discover materialized views in schema"""
        if isinstance(self.connector, OracleConnector):
            query = """
                SELECT mview_name, query, refresh_mode, refresh_method
                FROM all_mviews
                WHERE owner = :schema
                ORDER BY mview_name
            """
            result = await self.connector.execute_query(query, {"schema": schema})
            mvs = []
            for row in result.rows:
                mvs.append({
                    "schema": schema,
                    "mview_name": row[0],
                    "query": row[1],
                    "refresh_mode": row[2],
                    "refresh_method": row[3]
                })
            return mvs
        elif isinstance(self.connector, PostgreSQLConnector):
            query = """
                SELECT schemaname, matviewname, definition
                FROM pg_matviews
                WHERE schemaname = $1
                ORDER BY matviewname
            """
            result = await self.connector.execute_query(query, {"schema": schema})
            mvs = []
            for row in result.rows:
                mvs.append({
                    "schema": row[0],
                    "mview_name": row[1],
                    "definition": row[2]
                })
            return mvs
        else:
            return []
    
    async def _discover_stored_procedures(self) -> List[Dict]:
        """Discover stored procedures"""
        if isinstance(self.connector, OracleConnector):
            query = """
                SELECT owner, object_name, object_type, status
                FROM all_objects
                WHERE object_type IN ('PROCEDURE', 'FUNCTION', 'PACKAGE')
                ORDER BY owner, object_name
            """
            result = await self.connector.execute_query(query)
            procs = []
            for row in result.rows:
                procs.append({
                    "schema": row[0],
                    "name": row[1],
                    "type": row[2],
                    "status": row[3]
                })
            return procs
        elif isinstance(self.connector, PostgreSQLConnector):
            query = """
                SELECT n.nspname as schema, p.proname as name, 
                       pg_get_function_result(p.oid) as return_type
                FROM pg_proc p
                JOIN pg_namespace n ON p.pronamespace = n.oid
                WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
                ORDER BY n.nspname, p.proname
            """
            result = await self.connector.execute_query(query)
            procs = []
            for row in result.rows:
                procs.append({
                    "schema": row[0],
                    "name": row[1],
                    "return_type": row[2]
                })
            return procs
        else:
            return []
    
    async def _get_database_version(self) -> str:
        """Get database version"""
        if isinstance(self.connector, OracleConnector):
            query = "SELECT banner FROM v$version WHERE banner LIKE 'Oracle%'"
        elif isinstance(self.connector, PostgreSQLConnector):
            query = "SELECT version()"
        elif isinstance(self.connector, MySQLConnector):
            query = "SELECT VERSION()"
        else:
            query = "SELECT sqlite_version()"
        
        result = await self.connector.execute_query(query)
        return result.rows[0][0] if result.rows else "Unknown"
    
    def generate_erd(self, metadata: DatabaseMetadata) -> Dict:
        """
        Generate Entity-Relationship Diagram data
        Returns JSON structure compatible with visualization libraries (Mermaid, D3.js, etc.)
        """
        nodes = []
        edges = []
        
        # Create nodes for each table
        for table in metadata.tables:
            node = {
                "id": f"{table.schema_name}.{table.table_name}",
                "label": table.table_name,
                "schema": table.schema_name,
                "columns": table.columns,
                "primary_keys": table.primary_keys,
                "row_count": table.row_count,
                "size_mb": table.size_mb
            }
            nodes.append(node)
            
            # Create edges for foreign keys
            for fk in table.foreign_keys:
                edge = {
                    "from": f"{table.schema_name}.{table.table_name}",
                    "to": f"{fk['referenced_schema']}.{fk['referenced_table']}",
                    "label": fk['constraint_name'],
                    "type": "foreign_key",
                    "columns": {
                        "source": fk['column_name'],
                        "target": fk['referenced_column']
                    }
                }
                edges.append(edge)
        
        return {
            "nodes": nodes,
            "edges": edges,
            "layout": "hierarchical",  # or "force", "circular"
            "metadata": {
                "total_tables": len(nodes),
                "total_relationships": len(edges),
                "schemas": metadata.schemas
            }
        }
```

## 4.2 Metadata Extraction by Database Type

### 4.2.1 Oracle Metadata Extraction

```python
class OracleMetadataExtractor:
    """Oracle-specific metadata extraction"""
    
    @staticmethod
    async def get_table_partitions(connector, schema: str, table: str) -> List[Dict]:
        """Get table partition information"""
        query = """
            SELECT 
                partition_name,
                partition_position,
                high_value,
                num_rows,
                tablespace_name
            FROM all_tab_partitions
            WHERE table_owner = :schema
              AND table_name = :table
            ORDER BY partition_position
        """
        result = await connector.execute_query(query, {"schema": schema, "table": table})
        
        partitions = []
        for row in result.rows:
            partitions.append({
                "partition_name": row[0],
                "partition_position": row[1],
                "high_value": row[2],
                "num_rows": row[3],
                "tablespace_name": row[4]
            })
        return partitions
    
    @staticmethod
    async def get_table_constraints(connector, schema: str, table: str) -> List[Dict]:
        """Get all constraints (CHECK, UNIQUE, NOT NULL)"""
        query = """
            SELECT 
                constraint_name,
                constraint_type,
                search_condition,
                status
            FROM all_constraints
            WHERE owner = :schema
              AND table_name = :table
            ORDER BY constraint_type, constraint_name
        """
        result = await connector.execute_query(query, {"schema": schema, "table": table})
        
        constraints = []
        for row in result.rows:
            constraint_type_map = {
                'P': 'PRIMARY KEY',
                'R': 'FOREIGN KEY',
                'U': 'UNIQUE',
                'C': 'CHECK'
            }
            constraints.append({
                "constraint_name": row[0],
                "constraint_type": constraint_type_map.get(row[1], row[1]),
                "search_condition": row[2],
                "status": row[3]
            })
        return constraints
    
    @staticmethod
    async def get_table_statistics(connector, schema: str, table: str) -> Dict:
        """Get detailed table statistics"""
        query = """
            SELECT 
                num_rows,
                blocks,
                avg_row_len,
                last_analyzed
            FROM all_tables
            WHERE owner = :schema
              AND table_name = :table
        """
        result = await connector.execute_query(query, {"schema": schema, "table": table})
        
        if result.rows:
            row = result.rows[0]
            return {
                "num_rows": row[0],
                "blocks": row[1],
                "avg_row_len": row[2],
                "size_mb": (row[1] * 8 / 1024) if row[1] else 0,  # Assuming 8KB block size
                "last_analyzed": row[3]
            }
        return {}
```

### 4.2.2 PostgreSQL Metadata Extraction

```python
class PostgreSQLMetadataExtractor:
    """PostgreSQL-specific metadata extraction"""
    
    @staticmethod
    async def get_table_partitions(connector, schema: str, table: str) -> List[Dict]:
        """Get table partition information"""
        query = """
            SELECT 
                c.relname as partition_name,
                pg_get_expr(c.relpartbound, c.oid) as partition_expression,
                pg_size_pretty(pg_relation_size(c.oid)) as size
            FROM pg_class c
            JOIN pg_inherits i ON i.inhrelid = c.oid
            JOIN pg_class p ON p.oid = i.inhparent
            JOIN pg_namespace n ON n.oid = p.relnamespace
            WHERE n.nspname = $1
              AND p.relname = $2
            ORDER BY c.relname
        """
        result = await connector.execute_query(query, {"schema": schema, "table": table})
        
        partitions = []
        for row in result.rows:
            partitions.append({
                "partition_name": row[0],
                "partition_expression": row[1],
                "size": row[2]
            })
        return partitions
    
    @staticmethod
    async def get_table_statistics(connector, schema: str, table: str) -> Dict:
        """Get detailed table statistics"""
        query = """
            SELECT 
                n_live_tup as row_count,
                pg_size_pretty(pg_total_relation_size(c.oid)) as total_size,
                pg_total_relation_size(c.oid) / (1024.0 * 1024.0) as size_mb,
                last_analyze,
                last_autoanalyze
            FROM pg_stat_user_tables s
            JOIN pg_class c ON s.relid = c.oid
            WHERE s.schemaname = $1
              AND s.relname = $2
        """
        result = await connector.execute_query(query, {"schema": schema, "table": table})
        
        if result.rows:
            row = result.rows[0]
            return {
                "num_rows": row[0],
                "total_size": row[1],
                "size_mb": row[2],
                "last_analyzed": row[3] or row[4]
            }
        return {}
    
    @staticmethod
    async def get_table_bloat(connector, schema: str, table: str) -> Dict:
        """Estimate table bloat (dead tuples)"""
        query = """
            SELECT 
                n_dead_tup,
                n_live_tup,
                CASE WHEN n_live_tup > 0 
                    THEN ROUND(100.0 * n_dead_tup / n_live_tup, 2)
                    ELSE 0 
                END as bloat_percentage
            FROM pg_stat_user_tables
            WHERE schemaname = $1
              AND relname = $2
        """
        result = await connector.execute_query(query, {"schema": schema, "table": table})
        
        if result.rows:
            row = result.rows[0]
            return {
                "dead_tuples": row[0],
                "live_tuples": row[1],
                "bloat_percentage": row[2]
            }
        return {}
```

---

<a name="section-5-relationship-mapping-engine"></a>
# SECTION 5 – RELATIONSHIP MAPPING ENGINE

## 5.1 Relationship Detection Architecture

### 5.1.1 Relationship Types

```python
from enum import Enum

class RelationshipType(Enum):
    ONE_TO_ONE = "1:1"
    ONE_TO_MANY = "1:N"
    MANY_TO_ONE = "N:1"
    MANY_TO_MANY = "N:M"

class RelationshipDiscoveryMethod(Enum):
    FOREIGN_KEY = "foreign_key"  # Based on FK constraints
    NAMING_CONVENTION = "naming_convention"  # Based on column names
    DATA_ANALYSIS = "data_analysis"  # Based on data sampling
    AI_SUGGESTED = "ai_suggested"  # AI/ML-based inference

@dataclass
class Relationship:
    relationship_id: str
    source_schema: str
    source_table: str
    source_columns: List[str]
    target_schema: str
    target_table: str
    target_columns: List[str]
    relationship_type: RelationshipType
    discovery_method: RelationshipDiscoveryMethod
    confidence_score: float  # 0.0 to 1.0
    is_composite_key: bool
    constraint_name: Optional[str] = None
    metadata: Dict = None
```

### 5.1.2 Relationship Mapping Engine

```python
class RelationshipMappingEngine:
    """Automatic relationship detection and mapping"""
    
    def __init__(self, source_metadata: DatabaseMetadata, target_metadata: DatabaseMetadata):
        self.source_metadata = source_metadata
        self.target_metadata = target_metadata
        self.relationships = []
    
    async def detect_all_relationships(self) -> List[Relationship]:
        """
        Detect all possible relationships between source and target databases
        Uses multiple detection methods and ranks by confidence
        """
        print("Starting relationship detection...")
        
        # Method 1: Foreign Key-based detection (highest confidence)
        fk_relationships = await self._detect_fk_relationships()
        print(f"Found {len(fk_relationships)} FK-based relationships")
        
        # Method 2: Naming convention-based detection
        naming_relationships = await self._detect_naming_convention_relationships()
        print(f"Found {len(naming_relationships)} naming-based relationships")
        
        # Method 3: Data analysis-based detection
        data_relationships = await self._detect_data_based_relationships()
        print(f"Found {len(data_relationships)} data-based relationships")
        
        # Method 4: AI/ML-based detection
        ai_relationships = await self._detect_ai_relationships()
        print(f"Found {len(ai_relationships)} AI-suggested relationships")
        
        # Combine and deduplicate
        all_relationships = (fk_relationships + naming_relationships + 
                            data_relationships + ai_relationships)
        
        # Deduplicate and rank by confidence
        unique_relationships = self._deduplicate_relationships(all_relationships)
        ranked_relationships = sorted(unique_relationships, 
                                     key=lambda r: r.confidence_score, 
                                     reverse=True)
        
        self.relationships = ranked_relationships
        return ranked_relationships
    
    async def _detect_fk_relationships(self) -> List[Relationship]:
        """Detect relationships based on foreign key constraints"""
        relationships = []
        
        # Build target table lookup
        target_tables = {
            f"{t.schema_name}.{t.table_name}": t 
            for t in self.target_metadata.tables
        }
        
        for source_table in self.source_metadata.tables:
            for fk in source_table.foreign_keys:
                # Check if referenced table exists in target
                ref_key = f"{fk['referenced_schema']}.{fk['referenced_table']}"
                
                if ref_key in target_tables:
                    relationship = Relationship(
                        relationship_id=f"fk_{source_table.schema_name}_{source_table.table_name}_{fk['constraint_name']}",
                        source_schema=source_table.schema_name,
                        source_table=source_table.table_name,
                        source_columns=[fk['column_name']],
                        target_schema=fk['referenced_schema'],
                        target_table=fk['referenced_table'],
                        target_columns=[fk['referenced_column']],
                        relationship_type=RelationshipType.MANY_TO_ONE,
                        discovery_method=RelationshipDiscoveryMethod.FOREIGN_KEY,
                        confidence_score=0.95,  # High confidence for FK
                        is_composite_key=False,
                        constraint_name=fk['constraint_name']
                    )
                    relationships.append(relationship)
        
        return relationships
    
    async def _detect_naming_convention_relationships(self) -> List[Relationship]:
        """
        Detect relationships based on naming conventions
        Example: 
        - customer_id in orders table → customer table
        - order_id in line_items table → orders table
        """
        relationships = []
        
        for source_table in self.source_metadata.tables:
            for source_col in source_table.columns:
                col_name = source_col['column_name'].lower()
                
                # Pattern: {table_name}_id
                if col_name.endswith('_id'):
                    potential_table = col_name[:-3]  # Remove '_id'
                    
                    # Find matching table in target
                    for target_table in self.target_metadata.tables:
                        if target_table.table_name.lower() == potential_table:
                            # Check if target table has 'id' or matching column as PK
                            if 'id' in target_table.primary_keys or potential_table + '_id' in target_table.primary_keys:
                                relationship = Relationship(
                                    relationship_id=f"naming_{source_table.schema_name}_{source_table.table_name}_{col_name}",
                                    source_schema=source_table.schema_name,
                                    source_table=source_table.table_name,
                                    source_columns=[source_col['column_name']],
                                    target_schema=target_table.schema_name,
                                    target_table=target_table.table_name,
                                    target_columns=target_table.primary_keys,
                                    relationship_type=RelationshipType.MANY_TO_ONE,
                                    discovery_method=RelationshipDiscoveryMethod.NAMING_CONVENTION,
                                    confidence_score=0.70,  # Medium confidence
                                    is_composite_key=False
                                )
                                relationships.append(relationship)
        
        return relationships
    
    async def _detect_data_based_relationships(self) -> List[Relationship]:
        """
        Detect relationships by analyzing actual data
        - Sample data from both tables
        - Check for value overlap
        - Analyze cardinality
        """
        relationships = []
        
        # This is expensive, so only run on smaller tables or samples
        for source_table in self.source_metadata.tables[:10]:  # Limit to first 10 tables
            if source_table.row_count > 1000000:
                continue  # Skip very large tables
            
            for target_table in self.target_metadata.tables[:10]:
                if target_table.row_count > 1000000:
                    continue
                
                # Compare primary key of target with columns of source
                for target_pk in target_table.primary_keys:
                    for source_col in source_table.columns:
                        # Check if data types are compatible
                        if self._are_types_compatible(source_col['data_type'], 
                                                     self._get_column_type(target_table, target_pk)):
                            # Sample data and check overlap
                            overlap_score = await self._calculate_data_overlap(
                                source_table, source_col['column_name'],
                                target_table, target_pk
                            )
                            
                            if overlap_score > 0.8:  # 80% overlap
                                relationship = Relationship(
                                    relationship_id=f"data_{source_table.schema_name}_{source_table.table_name}_{source_col['column_name']}",
                                    source_schema=source_table.schema_name,
                                    source_table=source_table.table_name,
                                    source_columns=[source_col['column_name']],
                                    target_schema=target_table.schema_name,
                                    target_table=target_table.table_name,
                                    target_columns=[target_pk],
                                    relationship_type=RelationshipType.MANY_TO_ONE,
                                    discovery_method=RelationshipDiscoveryMethod.DATA_ANALYSIS,
                                    confidence_score=overlap_score,
                                    is_composite_key=False,
                                    metadata={"overlap_score": overlap_score}
                                )
                                relationships.append(relationship)
        
        return relationships
    
    async def _calculate_data_overlap(self, source_table: TableMetadata, source_col: str,
                                     target_table: TableMetadata, target_col: str) -> float:
        """
        Calculate percentage of source values that exist in target
        Uses sampling for large tables
        """
        sample_size = min(1000, source_table.row_count)
        
        # Query to get sample values from source
        source_query = f"""
            SELECT DISTINCT {source_col}
            FROM {source_table.schema_name}.{source_table.table_name}
            WHERE {source_col} IS NOT NULL
            LIMIT {sample_size}
        """
        
        # For each database, execute and compare
        # (Implementation depends on having connectors for both databases)
        
        # Simplified logic:
        # 1. Get distinct values from source (sample)
        # 2. Get distinct values from target (sample)
        # 3. Calculate intersection percentage
        
        # Placeholder return
        return 0.85  # 85% overlap
    
    async def _detect_ai_relationships(self) -> List[Relationship]:
        """
        Use AI/ML to suggest relationships
        - NLP on column names
        - Semantic similarity
        - Historical mapping patterns
        """
        relationships = []
        
        # Use embeddings to find similar column names
        from sentence_transformers import SentenceTransformer
        
        # Load pre-trained model
        model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Create embeddings for all column names
        source_columns_data = []
        for table in self.source_metadata.tables:
            for col in table.columns:
                source_columns_data.append({
                    "table": table,
                    "column": col,
                    "full_name": f"{table.table_name}.{col['column_name']}"
                })
        
        target_columns_data = []
        for table in self.target_metadata.tables:
            for col in table.primary_keys:
                target_columns_data.append({
                    "table": table,
                    "column": col,
                    "full_name": f"{table.table_name}.{col}"
                })
        
        # Generate embeddings
        source_names = [c["full_name"] for c in source_columns_data]
        target_names = [c["full_name"] for c in target_columns_data]
        
        source_embeddings = model.encode(source_names)
        target_embeddings = model.encode(target_names)
        
        # Calculate cosine similarity
        from sklearn.metrics.pairwise import cosine_similarity
        
        similarities = cosine_similarity(source_embeddings, target_embeddings)
        
        # Find high similarity pairs
        threshold = 0.7
        for i, source_data in enumerate(source_columns_data):
            for j, target_data in enumerate(target_columns_data):
                if similarities[i][j] > threshold:
                    relationship = Relationship(
                        relationship_id=f"ai_{source_data['table'].schema_name}_{source_data['table'].table_name}_{source_data['column']['column_name']}",
                        source_schema=source_data['table'].schema_name,
                        source_table=source_data['table'].table_name,
                        source_columns=[source_data['column']['column_name']],
                        target_schema=target_data['table'].schema_name,
                        target_table=target_data['table'].table_name,
                        target_columns=[target_data['column']],
                        relationship_type=RelationshipType.MANY_TO_ONE,
                        discovery_method=RelationshipDiscoveryMethod.AI_SUGGESTED,
                        confidence_score=float(similarities[i][j]),
                        is_composite_key=False,
                        metadata={"similarity_score": float(similarities[i][j])}
                    )
                    relationships.append(relationship)
        
        return relationships
    
    def _deduplicate_relationships(self, relationships: List[Relationship]) -> List[Relationship]:
        """Remove duplicate relationships, keeping highest confidence"""
        unique = {}
        
        for rel in relationships:
            key = (rel.source_schema, rel.source_table, 
                   tuple(rel.source_columns), rel.target_schema, 
                   rel.target_table, tuple(rel.target_columns))
            
            if key not in unique or unique[key].confidence_score < rel.confidence_score:
                unique[key] = rel
        
        return list(unique.values())
    
    def visualize_relationships(self) -> Dict:
        """Generate visualization data for relationship graph"""
        nodes = []
        edges = []
        
        # Create nodes for unique tables
        tables_seen = set()
        for rel in self.relationships:
            source_key = f"{rel.source_schema}.{rel.source_table}"
            target_key = f"{rel.target_schema}.{rel.target_table}"
            
            if source_key not in tables_seen:
                nodes.append({
                    "id": source_key,
                    "label": rel.source_table,
                    "schema": rel.source_schema,
                    "type": "source"
                })
                tables_seen.add(source_key)
            
            if target_key not in tables_seen:
                nodes.append({
                    "id": target_key,
                    "label": rel.target_table,
                    "schema": rel.target_schema,
                    "type": "target"
                })
                tables_seen.add(target_key)
            
            # Create edge
            edges.append({
                "from": source_key,
                "to": target_key,
                "label": f"{rel.relationship_type.value}",
                "confidence": rel.confidence_score,
                "method": rel.discovery_method.value,
                "columns": {
                    "source": rel.source_columns,
                    "target": rel.target_columns
                }
            })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "summary": {
                "total_relationships": len(self.relationships),
                "by_method": self._count_by_method(),
                "by_confidence": self._count_by_confidence_range()
            }
        }
    
    def _count_by_method(self) -> Dict:
        counts = {}
        for rel in self.relationships:
            method = rel.discovery_method.value
            counts[method] = counts.get(method, 0) + 1
        return counts
    
    def _count_by_confidence_range(self) -> Dict:
        ranges = {"0.9-1.0": 0, "0.7-0.9": 0, "0.5-0.7": 0, "<0.5": 0}
        for rel in self.relationships:
            if rel.confidence_score >= 0.9:
                ranges["0.9-1.0"] += 1
            elif rel.confidence_score >= 0.7:
                ranges["0.7-0.9"] += 1
            elif rel.confidence_score >= 0.5:
                ranges["0.5-0.7"] += 1
            else:
                ranges["<0.5"] += 1
        return ranges
```

## 5.2 Composite Key Detection

```python
class CompositeKeyAnalyzer:
    """Analyze and detect composite key relationships"""
    
    @staticmethod
    def detect_composite_keys(table_metadata: TableMetadata) -> List[Dict]:
        """
        Detect composite primary and foreign keys
        """
        composite_keys = []
        
        # Check primary keys
        if len(table_metadata.primary_keys) > 1:
            composite_keys.append({
                "type": "PRIMARY_KEY",
                "columns": table_metadata.primary_keys,
                "table": f"{table_metadata.schema_name}.{table_metadata.table_name}"
            })
        
        # Group foreign keys by constraint name to find composite FKs
        fk_groups = {}
        for fk in table_metadata.foreign_keys:
            constraint_name = fk['constraint_name']
            if constraint_name not in fk_groups:
                fk_groups[constraint_name] = []
            fk_groups[constraint_name].append(fk)
        
        # Find composite foreign keys (multiple columns in same constraint)
        for constraint_name, fks in fk_groups.items():
            if len(fks) > 1:
                composite_keys.append({
                    "type": "FOREIGN_KEY",
                    "constraint_name": constraint_name,
                    "columns": [fk['column_name'] for fk in fks],
                    "referenced_table": f"{fks[0]['referenced_schema']}.{fks[0]['referenced_table']}",
                    "referenced_columns": [fk['referenced_column'] for fk in fks]
                })
        
        return composite_keys
```

---

<a name="section-6-data-validation-engine"></a>
# SECTION 6 – DATA VALIDATION ENGINE

## 6.1 Validation Architecture

```mermaid
graph TB
    Start[Validation Job] --> Parse[Parse Configuration]
    Parse --> Part[Partition Data]
    Part --> Dist[Distribute to Workers]
    
    Dist --> W1[Worker 1]
    Dist --> W2[Worker 2]
    Dist --> W3[Worker N]
    
    W1 --> V1[Validate Partition 1]
    W2 --> V2[Validate Partition 2]
    W3 --> V3[Validate Partition N]
    
    V1 --> Agg[Aggregate Results]
    V2 --> Agg
    V3 --> Agg
    
    Agg --> Report[Generate Report]
    Report --> Store[Store Results]
    Store --> Notify[Notify User]
```

## 6.2 Validation Types Implementation

### 6.2.1 Count Validation

```python
class CountValidator:
    """Validate row counts between source and target"""
    
    def __init__(self, source_connector: BaseConnector, target_connector: BaseConnector):
        self.source_connector = source_connector
        self.target_connector = target_connector
    
    async def validate(self, source_table: str, target_table: str, 
                      where_clause: Optional[str] = None) -> Dict:
        """
        Compare row counts between source and target tables
        """
        # Get source count
        source_count = await self.source_connector.get_row_count(
            *source_table.split('.'), where_clause
        )
        
        # Get target count
        target_count = await self.target_connector.get_row_count(
            *target_table.split('.'), where_clause
        )
        
        # Calculate difference
        difference = abs(source_count - target_count)
        match_percentage = (min(source_count, target_count) / max(source_count, target_count) * 100) if max(source_count, target_count) > 0 else 100
        
        return {
            "validation_type": "count",
            "source_count": source_count,
            "target_count": target_count,
            "difference": difference,
            "match_percentage": round(match_percentage, 2),
            "status": "PASS" if difference == 0 else "FAIL",
            "where_clause": where_clause
        }
```

### 6.2.2 Column Validation

```python
class ColumnValidator:
    """Validate column structure between source and target"""
    
    async def validate(self, source_columns: List[Dict], target_columns: List[Dict]) -> Dict:
        """
        Compare column structures
        - Column names
        - Data types
        - Nullability
        - Order
        """
        source_cols = {col['column_name']: col for col in source_columns}
        target_cols = {col['column_name']: col for col in target_columns}
        
        # Find missing columns
        missing_in_target = [col for col in source_cols.keys() if col not in target_cols]
        extra_in_target = [col for col in target_cols.keys() if col not in source_cols]
        
        # Find data type mismatches
        type_mismatches = []
        for col_name in set(source_cols.keys()) & set(target_cols.keys()):
            source_type = source_cols[col_name]['data_type']
            target_type = target_cols[col_name]['data_type']
            
            if not self._are_types_compatible(source_type, target_type):
                type_mismatches.append({
                    "column": col_name,
                    "source_type": source_type,
                    "target_type": target_type
                })
        
        # Find nullability differences
        nullability_differences = []
        for col_name in set(source_cols.keys()) & set(target_cols.keys()):
            source_nullable = source_cols[col_name].get('nullable', True)
            target_nullable = target_cols[col_name].get('nullable', True)
            
            if source_nullable != target_nullable:
                nullability_differences.append({
                    "column": col_name,
                    "source_nullable": source_nullable,
                    "target_nullable": target_nullable
                })
        
        total_issues = len(missing_in_target) + len(extra_in_target) + len(type_mismatches) + len(nullability_differences)
        
        return {
            "validation_type": "column",
            "status": "PASS" if total_issues == 0 else "FAIL",
            "missing_in_target": missing_in_target,
            "extra_in_target": extra_in_target,
            "type_mismatches": type_mismatches,
            "nullability_differences": nullability_differences,
            "total_issues": total_issues
        }
    
    def _are_types_compatible(self, source_type: str, target_type: str) -> bool:
        """Check if data types are compatible"""
        # Normalize types
        type_map = {
            'NUMBER': ['NUMERIC', 'DECIMAL', 'FLOAT', 'DOUBLE', 'INTEGER', 'BIGINT'],
            'VARCHAR2': ['VARCHAR', 'TEXT', 'STRING'],
            'DATE': ['TIMESTAMP', 'DATETIME'],
            'CLOB': ['TEXT', 'LONGTEXT']
        }
        
        source_type = source_type.upper()
        target_type = target_type.upper()
        
        if source_type == target_type:
            return True
        
        for canonical, alternatives in type_map.items():
            if source_type in [canonical] + alternatives and target_type in [canonical] + alternatives:
                return True
        
        return False
```

### 6.2.3 Schema Validation

```python
class SchemaValidator:
    """Comprehensive schema validation"""
    
    async def validate_schema(self, source_metadata: TableMetadata, 
                             target_metadata: TableMetadata) -> Dict:
        """
        Validate complete schema compatibility
        """
        issues = []
        
        # 1. Column validation
        column_validator = ColumnValidator()
        column_result = await column_validator.validate(
            source_metadata.columns, target_metadata.columns
        )
        if column_result['total_issues'] > 0:
            issues.append(column_result)
        
        # 2. Primary key validation
        source_pks = set(source_metadata.primary_keys)
        target_pks = set(target_metadata.primary_keys)
        
        if source_pks != target_pks:
            issues.append({
                "type": "primary_key_mismatch",
                "source_keys": list(source_pks),
                "target_keys": list(target_pks),
                "missing_in_target": list(source_pks - target_pks),
                "extra_in_target": list(target_pks - source_pks)
            })
        
        # 3. Index validation
        source_indexes = {idx['index_name'] for idx in source_metadata.indexes}
        target_indexes = {idx['index_name'] for idx in target_metadata.indexes}
        
        missing_indexes = source_indexes - target_indexes
        if missing_indexes:
            issues.append({
                "type": "missing_indexes",
                "indexes": list(missing_indexes)
            })
        
        return {
            "validation_type": "schema",
            "status": "PASS" if len(issues) == 0 else "FAIL",
            "issues": issues,
            "issue_count": len(issues)
        }
```

### 6.2.4 Data Type Validation

```python
class DataTypeValidator:
    """Validate data type compatibility and conversion"""
    
    async def validate_data_types(self, source_connector: BaseConnector, 
                                  target_connector: BaseConnector,
                                  source_table: str, target_table: str,
                                  column_mapping: Dict[str, str]) -> Dict:
        """
        Validate data type conversions
        Sample data and check for conversion errors
        """
        issues = []
        sample_size = 1000
        
        for source_col, target_col in column_mapping.items():
            # Get sample data from source
            source_query = f"""
                SELECT {source_col}
                FROM {source_table}
                WHERE {source_col} IS NOT NULL
                LIMIT {sample_size}
            """
            source_result = await source_connector.execute_query(source_query)
            
            # Get data type info
            source_metadata = await source_connector.get_columns(*source_table.split('.'))
            target_metadata = await target_connector.get_columns(*target_table.split('.'))
            
            source_type = next((col['data_type'] for col in source_metadata if col['column_name'] == source_col), None)
            target_type = next((col['data_type'] for col in target_metadata if col['column_name'] == target_col), None)
            
            # Check for potential conversion issues
            conversion_errors = 0
            for row in source_result.rows:
                value = row[0]
                if not self._can_convert(value, source_type, target_type):
                    conversion_errors += 1
            
            if conversion_errors > 0:
                issues.append({
                    "source_column": source_col,
                    "target_column": target_col,
                    "source_type": source_type,
                    "target_type": target_type,
                    "conversion_errors": conversion_errors,
                    "error_percentage": round(conversion_errors / len(source_result.rows) * 100, 2)
                })
        
        return {
            "validation_type": "data_type",
            "status": "PASS" if len(issues) == 0 else "FAIL",
            "issues": issues,
            "issue_count": len(issues)
        }
    
    def _can_convert(self, value: Any, source_type: str, target_type: str) -> bool:
        """Check if value can be converted from source type to target type"""
        try:
            # Implement type conversion logic
            if target_type in ['INTEGER', 'BIGINT']:
                int(value)
            elif target_type in ['FLOAT', 'DOUBLE', 'NUMERIC', 'DECIMAL']:
                float(value)
            elif target_type in ['VARCHAR', 'TEXT']:
                str(value)
            # Add more type conversions as needed
            return True
        except:
            return False
```

### 6.2.5 Null Validation

```python
class NullValidator:
    """Validate null value consistency"""
    
    async def validate_nulls(self, source_connector: BaseConnector, 
                            target_connector: BaseConnector,
                            source_table: str, target_table: str,
                            primary_key: List[str]) -> Dict:
        """
        Compare null patterns between source and target
        """
        # Get null statistics from source
        source_nulls = await self._get_null_statistics(source_connector, source_table)
        
        # Get null statistics from target
        target_nulls = await self._get_null_statistics(target_connector, target_table)
        
        # Compare null percentages
        differences = []
        for col in source_nulls:
            if col in target_nulls:
                source_pct = source_nulls[col]['null_percentage']
                target_pct = target_nulls[col]['null_percentage']
                diff = abs(source_pct - target_pct)
                
                if diff > 1.0:  # More than 1% difference
                    differences.append({
                        "column": col,
                        "source_null_pct": source_pct,
                        "target_null_pct": target_pct,
                        "difference": diff
                    })
        
        return {
            "validation_type": "null",
            "status": "PASS" if len(differences) == 0 else "FAIL",
            "differences": differences,
            "total_columns_checked": len(source_nulls)
        }
    
    async def _get_null_statistics(self, connector: BaseConnector, table: str) -> Dict:
        """Get null statistics for all columns"""
        schema, table_name = table.split('.')
        columns = await connector.get_columns(schema, table_name)
        
        null_stats = {}
        for col in columns:
            col_name = col['column_name']
            query = f"""
                SELECT 
                    COUNT(*) as total,
                    COUNT({col_name}) as non_null
                FROM {table}
            """
            result = await connector.execute_query(query)
            total = result.rows[0][0]
            non_null = result.rows[0][1]
            null_count = total - non_null
            null_percentage = (null_count / total * 100) if total > 0 else 0
            
            null_stats[col_name] = {
                "null_count": null_count,
                "null_percentage": round(null_percentage, 2)
            }
        
        return null_stats
```

This is Part 2 covering sections 4-6. The content is very extensive. Should I continue with Part 3 (Sections 7-9: Billion-Record Strategy, Security, and Visualization) or would you like me to focus on specific sections?