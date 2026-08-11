"""
Billion-Record Database Validation Examples
Demonstrates all validation strategies with real-world scenarios

Run: python -m examples.billion_record_validation_example
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.db.connectors.oracle_connector import OracleConnector
from app.db.connectors.postgresql_connector import PostgreSQLConnector
from app.validators.billion_record_db_validator import BillionRecordValidator, ValidationStrategy
from app.validators.merkle_tree_validator import MerkleTreeValidator
from app.validators.incremental_validator import IncrementalValidator
from datetime import datetime, timedelta


async def example_1_partition_aware_validation():
    """
    EXAMPLE 1: Partition-Aware Validation

    Scenario: Validate 1 billion record table partitioned by date
    - 100 partitions (10M rows each)
    - 10 parallel workers
    - Checkpoint recovery enabled

    Time: 1-2 hours (vs 10-15 hours sequential)
    """
    print("=" * 80)
    print("EXAMPLE 1: Partition-Aware Validation (1 Billion Records)")
    print("=" * 80)

    # Connect to databases
    source_conn = OracleConnector(
        host="oracle-prod.company.com",
        port=1521,
        database="ORCL",
        username="validation_user",
        password_vault_path="database/oracle/prod/password"
    )

    target_conn = PostgreSQLConnector(
        host="postgres-prod.company.com",
        port=5432,
        database="datawarehouse",
        username="validation_user",
        password_vault_path="database/postgres/prod/password"
    )

    # Initialize validator
    validator = BillionRecordValidator(
        source_connector=source_conn,
        target_connector=target_conn,
        max_workers=10  # 10 parallel partition validators
    )

    # Execute validation
    result = await validator.validate_large_table(
        source_table="sales.transactions",  # Oracle
        target_table="public.transactions",  # PostgreSQL
        primary_keys=["transaction_id"],
        columns=None,  # Auto-detect common columns
        strategy="partition",  # Use partition-aware strategy
        job_id="prod_migration_validation_001"
    )

    # Print results
    print(f"\nStatus: {result.status}")
    print(f"Source rows: {result.source_rows:,}")
    print(f"Target rows: {result.target_rows:,}")
    print(f"Match percentage: {result.match_percentage:.2f}%")
    print(f"Execution time: {result.execution_time_seconds / 60:.1f} minutes")
    print(f"Partitions validated: {result.partitions_validated}")

    if result.mismatched_partitions:
        print(f"\nMismatched partitions: {result.mismatched_partitions}")

    return result


async def example_2_merkle_tree_validation():
    """
    EXAMPLE 2: Merkle Tree Validation

    Scenario: Quick check if two 1 billion record tables are identical
    - Build tree: 30 minutes
    - Compare: <1 second if match
    - Drill-down: 10-30 minutes if mismatch

    Best for: Smoke tests, daily validation checks
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Merkle Tree Validation (Fast Hierarchical Comparison)")
    print("=" * 80)

    source_conn = OracleConnector(
        host="oracle-prod.company.com",
        port=1521,
        database="ORCL",
        username="validation_user",
        password_vault_path="database/oracle/prod/password"
    )

    target_conn = OracleConnector(
        host="oracle-dr.company.com",
        port=1521,
        database="ORCL",
        username="validation_user",
        password_vault_path="database/oracle/dr/password"
    )

    # Initialize Merkle tree validator
    merkle_validator = MerkleTreeValidator(
        leaf_size=1_000_000  # 1M rows per leaf node
    )

    # Execute validation
    result = await merkle_validator.validate_with_merkle(
        source_conn=source_conn,
        target_conn=target_conn,
        source_table="prod.customer_master",
        target_table="dr.customer_master",
        primary_keys=["customer_id"],
        columns=["customer_id", "name", "email", "created_at", "updated_at"]
    )

    print(f"\nStatus: {result['status']}")
    print(f"Source rows: {result['source_rows']:,}")
    print(f"Comparisons: {result.get('comparisons', 'N/A')}")
    print(f"Execution time: {result['execution_time_seconds'] / 60:.1f} minutes")

    if result['status'] == 'PERFECT_MATCH':
        print("\n✅ Tables are IDENTICAL (root hash match)")
    else:
        print(f"\n❌ Found {result['mismatched_leaf_count']} mismatched leaf nodes")
        print(f"Mismatch percentage: {result['mismatch_percentage']:.2f}%")

    return result


async def example_3_incremental_validation():
    """
    EXAMPLE 3: Incremental/CDC Validation

    Scenario: Daily validation of only changed records
    - 1 billion record table
    - 100K daily changes
    - Full scan: 10 hours
    - Incremental: 1 minute (600x faster)

    Best for: Daily reconciliation, continuous validation
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Incremental Validation (Changed Records Only)")
    print("=" * 80)

    source_conn = PostgreSQLConnector(
        host="postgres-prod.company.com",
        port=5432,
        database="application_db",
        username="validation_user",
        password_vault_path="database/postgres/prod/password"
    )

    target_conn = PostgreSQLConnector(
        host="postgres-warehouse.company.com",
        port=5432,
        database="warehouse",
        username="validation_user",
        password_vault_path="database/postgres/warehouse/password"
    )

    # Initialize incremental validator
    incremental_validator = IncrementalValidator()

    # Get last validation time (from previous run)
    last_validation_time = datetime.utcnow() - timedelta(days=1)

    # Execute incremental validation
    result = await incremental_validator.validate_incremental_timestamp(
        source_conn=source_conn,
        target_conn=target_conn,
        source_table="public.orders",
        target_table="staging.orders",
        primary_keys=["order_id"],
        timestamp_column="updated_at",  # Track changes via timestamp
        last_validation_time=last_validation_time,
        columns=None  # Auto-detect
    )

    print(f"\nStatus: {result.status}")
    print(f"Records validated: {result.records_validated:,}")
    print(f"Matched: {result.matched:,}")
    print(f"Mismatched: {result.mismatched:,}")
    print(f"Missing in target: {result.missing_in_target:,}")
    print(f"Execution time: {result.execution_time_seconds:.1f} seconds")
    print(f"Change detection: {result.change_detection_method}")

    if result.status == "NO_CHANGES":
        print("\n✅ No changes detected since last validation")

    return result


async def example_4_sample_validation():
    """
    EXAMPLE 4: Sample-Based Validation

    Scenario: Quick confidence check (10K sample)
    - 1 billion record table
    - Sample 10K random rows
    - Time: <1 minute

    Best for: Smoke tests, pre-validation checks
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Sample-Based Validation (Quick Confidence Check)")
    print("=" * 80)

    source_conn = OracleConnector(
        host="oracle-prod.company.com",
        port=1521,
        database="ORCL",
        username="validation_user",
        password_vault_path="database/oracle/prod/password"
    )

    target_conn = PostgreSQLConnector(
        host="postgres-prod.company.com",
        port=5432,
        database="datawarehouse",
        username="validation_user",
        password_vault_path="database/postgres/prod/password"
    )

    validator = BillionRecordValidator(
        source_connector=source_conn,
        target_connector=target_conn
    )

    # Execute sample validation
    result = await validator.validate_large_table(
        source_table="sales.transactions",
        target_table="public.transactions",
        primary_keys=["transaction_id"],
        strategy="sample"  # Sample-based strategy
    )

    print(f"\nStatus: {result.status}")
    print(f"Sample size: {result.source_rows:,}")
    print(f"Match percentage: {result.match_percentage:.2f}%")
    print(f"Execution time: {result.execution_time_seconds:.1f} seconds")

    if result.match_percentage >= 95:
        print("\n✅ HIGH CONFIDENCE: Sample shows good data quality")
    elif result.match_percentage >= 80:
        print("\n⚠️ MODERATE CONFIDENCE: Consider full validation")
    else:
        print("\n❌ LOW CONFIDENCE: Full validation recommended")

    return result


async def example_5_auto_strategy_selection():
    """
    EXAMPLE 5: Automatic Strategy Selection

    Scenario: Let the system choose the best validation strategy
    based on table size and partition status

    - < 1M records: Full scan
    - 1M-10M: Chunked
    - 10M-100M: Partition-aware
    - > 100M: Merkle tree
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Automatic Strategy Selection")
    print("=" * 80)

    source_conn = PostgreSQLConnector(
        host="postgres-prod.company.com",
        port=5432,
        database="application_db",
        username="validation_user",
        password_vault_path="database/postgres/prod/password"
    )

    target_conn = PostgreSQLConnector(
        host="postgres-warehouse.company.com",
        port=5432,
        database="warehouse",
        username="validation_user",
        password_vault_path="database/postgres/warehouse/password"
    )

    validator = BillionRecordValidator(
        source_connector=source_conn,
        target_connector=target_conn
    )

    # Auto-select strategy based on table size
    result = await validator.validate_large_table(
        source_table="public.orders",
        target_table="staging.orders",
        primary_keys=["order_id"],
        strategy="auto"  # Automatic strategy selection
    )

    print(f"\nSelected strategy: {result.strategy_used}")
    print(f"Status: {result.status}")
    print(f"Source rows: {result.source_rows:,}")
    print(f"Match percentage: {result.match_percentage:.2f}%")
    print(f"Execution time: {result.execution_time_seconds / 60:.1f} minutes")

    return result


async def example_6_checkpoint_recovery():
    """
    EXAMPLE 6: Checkpoint Recovery

    Scenario: Resume failed validation from last checkpoint
    - Validation failed at 90% completion
    - Resume from checkpoint instead of restarting
    - Save 9 hours of re-processing
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 6: Checkpoint Recovery (Resume from Failure)")
    print("=" * 80)

    source_conn = OracleConnector(
        host="oracle-prod.company.com",
        port=1521,
        database="ORCL",
        username="validation_user",
        password_vault_path="database/oracle/prod/password"
    )

    target_conn = PostgreSQLConnector(
        host="postgres-prod.company.com",
        port=5432,
        database="datawarehouse",
        username="validation_user",
        password_vault_path="database/postgres/prod/password"
    )

    validator = BillionRecordValidator(
        source_connector=source_conn,
        target_connector=target_conn
    )

    # Resume validation using same job_id
    result = await validator.validate_large_table(
        source_table="sales.transactions",
        target_table="public.transactions",
        primary_keys=["transaction_id"],
        strategy="partition",
        job_id="prod_migration_validation_001"  # Same job ID as before
    )

    print(f"\nStatus: {result.status}")
    print(f"Checkpoint recoveries: {result.checkpoint_recoveries}")

    if result.checkpoint_recoveries > 0:
        print("\n✅ Validation resumed from checkpoint")
    else:
        print("\n✅ Validation completed without interruption")

    print(f"Match percentage: {result.match_percentage:.2f}%")
    print(f"Execution time: {result.execution_time_seconds / 60:.1f} minutes")

    return result


async def main():
    """Run all examples"""
    print("\n" + "=" * 80)
    print("BILLION-RECORD DATABASE VALIDATION EXAMPLES")
    print("Enterprise-Grade Validation at Scale")
    print("=" * 80)

    # Run examples
    try:
        # Example 1: Partition-aware (production validation)
        # await example_1_partition_aware_validation()

        # Example 2: Merkle tree (fast hierarchical comparison)
        # await example_2_merkle_tree_validation()

        # Example 3: Incremental (daily changed records)
        # await example_3_incremental_validation()

        # Example 4: Sample (quick confidence check)
        # await example_4_sample_validation()

        # Example 5: Auto strategy selection
        # await example_5_auto_strategy_selection()

        # Example 6: Checkpoint recovery
        # await example_6_checkpoint_recovery()

        print("\n" + "=" * 80)
        print("All examples completed successfully!")
        print("=" * 80)

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Uncomment to run examples
    print("\n📋 Example file loaded successfully")
    print("\nTo run examples, uncomment the await calls in main()")
    print("\nExample usage:")
    print("  python -m examples.billion_record_validation_example")

    # asyncio.run(main())
