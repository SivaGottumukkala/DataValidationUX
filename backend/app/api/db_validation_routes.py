"""
API routes for database-to-database validation at billion-record scale
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from app.db.connectors.base_connector import BaseConnector
from app.db.connectors.oracle_connector import OracleConnector
from app.db.connectors.postgresql_connector import PostgreSQLConnector
from app.db.connectors.mysql_connector import MySQLConnector
from app.validators.billion_record_db_validator import BillionRecordValidator, ValidationStrategy
from app.validators.merkle_tree_validator import MerkleTreeValidator
from app.validators.incremental_validator import IncrementalValidator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/db-validation", tags=["Database Validation"])


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class DatabaseConnectionConfig(BaseModel):
    """Database connection configuration"""
    host: str
    port: int
    database: str
    username: str
    password: Optional[str] = None
    password_vault_path: Optional[str] = None
    db_type: str = Field(..., description="oracle, postgresql, mysql")


class ValidationRequest(BaseModel):
    """Database validation request"""
    source_connection: DatabaseConnectionConfig
    target_connection: DatabaseConnectionConfig
    source_table: str
    target_table: str
    primary_keys: List[str]
    columns: Optional[List[str]] = None
    strategy: str = Field(default="auto", description="auto, partition, merkle, chunked, sample, incremental")
    job_id: Optional[str] = None


class IncrementalValidationRequest(BaseModel):
    """Incremental validation request"""
    source_connection: DatabaseConnectionConfig
    target_connection: DatabaseConnectionConfig
    source_table: str
    target_table: str
    primary_keys: List[str]
    timestamp_column: str
    last_validation_time: datetime
    columns: Optional[List[str]] = None


class MerkleValidationRequest(BaseModel):
    """Merkle tree validation request"""
    source_connection: DatabaseConnectionConfig
    target_connection: DatabaseConnectionConfig
    source_table: str
    target_table: str
    primary_keys: List[str]
    columns: List[str]
    leaf_size: int = 1_000_000


class ValidationResponse(BaseModel):
    """Validation response"""
    status: str
    job_id: Optional[str] = None
    source_rows: int
    target_rows: int
    matched: int
    mismatched: int
    match_percentage: float
    execution_time_seconds: float
    strategy_used: str
    partitions_validated: Optional[int] = None
    mismatched_partitions: Optional[List[str]] = None
    checkpoint_recoveries: Optional[int] = None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_connector(config: DatabaseConnectionConfig) -> BaseConnector:
    """Create database connector from configuration"""
    if config.db_type.lower() == "oracle":
        return OracleConnector(
            host=config.host,
            port=config.port,
            database=config.database,
            username=config.username,
            password=config.password,
            password_vault_path=config.password_vault_path
        )
    elif config.db_type.lower() == "postgresql":
        return PostgreSQLConnector(
            host=config.host,
            port=config.port,
            database=config.database,
            username=config.username,
            password=config.password,
            password_vault_path=config.password_vault_path
        )
    elif config.db_type.lower() == "mysql":
        return MySQLConnector(
            host=config.host,
            port=config.port,
            database=config.database,
            username=config.username,
            password=config.password,
            password_vault_path=config.password_vault_path
        )
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported database type: {config.db_type}"
        )


# ============================================================================
# API ENDPOINTS
# ============================================================================

@router.post("/validate", response_model=ValidationResponse)
async def validate_databases(request: ValidationRequest):
    """
    Validate two databases with automatic strategy selection

    Strategies:
    - auto: Automatically choose based on table size
    - partition: Partition-aware parallel validation (10-50x faster)
    - merkle: Merkle tree hierarchical validation (10-20x faster)
    - chunked: Chunked validation for non-partitioned tables
    - sample: Quick sample-based validation
    - incremental: Only validate changed records

    Example:
    ```json
    {
      "source_connection": {
        "host": "oracle-prod.company.com",
        "port": 1521,
        "database": "ORCL",
        "username": "validation_user",
        "password_vault_path": "database/oracle/prod/password",
        "db_type": "oracle"
      },
      "target_connection": {
        "host": "postgres-prod.company.com",
        "port": 5432,
        "database": "datawarehouse",
        "username": "validation_user",
        "password_vault_path": "database/postgres/prod/password",
        "db_type": "postgresql"
      },
      "source_table": "sales.transactions",
      "target_table": "public.transactions",
      "primary_keys": ["transaction_id"],
      "strategy": "partition"
    }
    ```
    """
    try:
        # Create connectors
        source_conn = create_connector(request.source_connection)
        target_conn = create_connector(request.target_connection)

        # Initialize validator
        validator = BillionRecordValidator(
            source_connector=source_conn,
            target_connector=target_conn,
            max_workers=10
        )

        # Execute validation
        result = await validator.validate_large_table(
            source_table=request.source_table,
            target_table=request.target_table,
            primary_keys=request.primary_keys,
            columns=request.columns,
            strategy=request.strategy,
            job_id=request.job_id
        )

        # Build response
        return ValidationResponse(
            status=result.status,
            job_id=result.job_id,
            source_rows=result.source_rows,
            target_rows=result.target_rows,
            matched=result.matched,
            mismatched=result.mismatched,
            match_percentage=result.match_percentage,
            execution_time_seconds=result.execution_time_seconds,
            strategy_used=result.strategy_used,
            partitions_validated=result.partitions_validated,
            mismatched_partitions=result.mismatched_partitions,
            checkpoint_recoveries=result.checkpoint_recoveries
        )

    except Exception as e:
        logger.error(f"Validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate/merkle")
async def validate_with_merkle_tree(request: MerkleValidationRequest):
    """
    Validate using Merkle tree approach (fastest for large datasets)

    Use for:
    - Quick smoke tests
    - Daily validation checks
    - Disaster recovery validation
    - Tables > 100M records

    Performance:
    - 1 billion records: 30-60 minutes
    - If 100% match: <1 second comparison
    - If mismatch: drill down to mismatched leaves only

    Example:
    ```json
    {
      "source_connection": {...},
      "target_connection": {...},
      "source_table": "prod.customer_master",
      "target_table": "dr.customer_master",
      "primary_keys": ["customer_id"],
      "columns": ["customer_id", "name", "email", "created_at"],
      "leaf_size": 1000000
    }
    ```
    """
    try:
        source_conn = create_connector(request.source_connection)
        target_conn = create_connector(request.target_connection)

        merkle_validator = MerkleTreeValidator(leaf_size=request.leaf_size)

        result = await merkle_validator.validate_with_merkle(
            source_conn=source_conn,
            target_conn=target_conn,
            source_table=request.source_table,
            target_table=request.target_table,
            primary_keys=request.primary_keys,
            columns=request.columns
        )

        return result

    except Exception as e:
        logger.error(f"Merkle validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate/incremental")
async def validate_incremental(request: IncrementalValidationRequest):
    """
    Validate only changed records (fastest for daily reconciliation)

    Use for:
    - Daily validation
    - Near real-time validation
    - CDC pipeline validation
    - Continuous data quality

    Performance:
    - 1 billion records with 100K daily changes
    - Full scan: 10 hours
    - Incremental: 1 minute (600x faster)

    Example:
    ```json
    {
      "source_connection": {...},
      "target_connection": {...},
      "source_table": "public.orders",
      "target_table": "staging.orders",
      "primary_keys": ["order_id"],
      "timestamp_column": "updated_at",
      "last_validation_time": "2024-01-01T00:00:00Z"
    }
    ```
    """
    try:
        source_conn = create_connector(request.source_connection)
        target_conn = create_connector(request.target_connection)

        incremental_validator = IncrementalValidator()

        result = await incremental_validator.validate_incremental_timestamp(
            source_conn=source_conn,
            target_conn=target_conn,
            source_table=request.source_table,
            target_table=request.target_table,
            primary_keys=request.primary_keys,
            timestamp_column=request.timestamp_column,
            last_validation_time=request.last_validation_time,
            columns=request.columns
        )

        return {
            "status": result.status,
            "validated_at": result.validated_at.isoformat(),
            "records_validated": result.records_validated,
            "matched": result.matched,
            "mismatched": result.mismatched,
            "missing_in_target": result.missing_in_target,
            "extra_in_target": result.extra_in_target,
            "change_detection_method": result.change_detection_method,
            "execution_time_seconds": result.execution_time_seconds
        }

    except Exception as e:
        logger.error(f"Incremental validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/strategies")
async def get_validation_strategies():
    """
    Get available validation strategies with recommendations

    Returns strategy details and when to use each
    """
    return {
        "strategies": [
            {
                "name": "auto",
                "description": "Automatically select best strategy based on table size",
                "recommended_for": "General use, unknown table sizes",
                "selection_logic": {
                    "< 1M records": "full_scan",
                    "1M - 10M records": "chunked",
                    "10M - 100M records": "partition (if partitioned)",
                    "> 100M records": "merkle"
                }
            },
            {
                "name": "partition",
                "description": "Partition-aware parallel validation",
                "performance": "10-50x faster than sequential",
                "recommended_for": "Partitioned tables (Oracle, PostgreSQL)",
                "requirements": "Table must be partitioned",
                "use_cases": [
                    "Production migrations",
                    "Large partitioned tables (10M - 1B+ records)",
                    "When partitions exist"
                ]
            },
            {
                "name": "merkle",
                "description": "Merkle tree hierarchical validation",
                "performance": "10-20x faster for large datasets",
                "recommended_for": "Very large tables (>100M records)",
                "use_cases": [
                    "Daily smoke tests",
                    "Disaster recovery validation",
                    "Quick confidence checks",
                    "Billion-record tables"
                ]
            },
            {
                "name": "chunked",
                "description": "Chunked validation with parallel processing",
                "performance": "5-10x faster than single-threaded",
                "recommended_for": "Non-partitioned medium tables (1M - 10M)",
                "use_cases": [
                    "Tables without partitions",
                    "Medium-sized datasets",
                    "Standard validation"
                ]
            },
            {
                "name": "sample",
                "description": "Sample-based quick validation",
                "performance": "Completes in <1 minute",
                "recommended_for": "Quick confidence checks",
                "use_cases": [
                    "Pre-validation checks",
                    "Development testing",
                    "Smoke tests"
                ]
            },
            {
                "name": "incremental",
                "description": "Validate only changed records",
                "performance": "100-1000x faster for small change sets",
                "recommended_for": "Daily reconciliation",
                "requirements": "Timestamp or sequence column required",
                "use_cases": [
                    "Daily validation",
                    "Near real-time validation",
                    "CDC pipelines",
                    "Continuous monitoring"
                ]
            }
        ]
    }


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Database Validation API",
        "version": "1.0.0",
        "features": [
            "Billion-record validation",
            "Partition-aware validation",
            "Merkle tree validation",
            "Incremental validation",
            "Checkpoint recovery",
            "Multi-database support (Oracle, PostgreSQL, MySQL)"
        ]
    }
