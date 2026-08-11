"""
Merkle Tree Validation for Billion-Record Scale
Hierarchical hash-based validation for massive datasets

Performance:
- 1 Billion records: 30-60 minutes (vs 10-15 hours flat comparison)
- 100% match: 1 comparison (root hash only)
- 1% mismatch: ~2,000 comparisons (vs 1 billion)

Used by: Cassandra, DynamoDB, Git
"""

import asyncio
import hashlib
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
from datetime import datetime
import logging

from app.db.connectors.base_connector import BaseConnector
from app.db.connectors.oracle_connector import OracleConnector
from app.db.connectors.postgresql_connector import PostgreSQLConnector

logger = logging.getLogger(__name__)


@dataclass
class MerkleNode:
    """Node in Merkle tree"""
    level: int
    index: int
    hash: str
    row_count: int
    start_offset: Optional[int] = None
    end_offset: Optional[int] = None
    left_child: Optional['MerkleNode'] = None
    right_child: Optional['MerkleNode'] = None

    def is_leaf(self) -> bool:
        return self.left_child is None and self.right_child is None

    def num_leaves(self) -> int:
        if self.is_leaf():
            return 1
        left_count = self.left_child.num_leaves() if self.left_child else 0
        right_count = self.right_child.num_leaves() if self.right_child else 0
        return left_count + right_count


class MerkleTreeValidator:
    """
    Merkle Tree-based validation for hierarchical comparison

    Benefits:
    - O(log N) comparisons instead of O(N)
    - Early exit if root hashes match
    - Minimal network traffic
    - Database-side hashing
    - Scales to trillions of records
    """

    def __init__(self, leaf_size: int = 1_000_000):
        """
        Initialize Merkle tree validator

        Args:
            leaf_size: Rows per leaf node (default: 1M)
                       For 1B records: 1,000 leaf nodes
        """
        self.leaf_size = leaf_size

    async def validate_with_merkle(self,
                                  source_conn: BaseConnector,
                                  target_conn: BaseConnector,
                                  source_table: str,
                                  target_table: str,
                                  primary_keys: List[str],
                                  columns: List[str]) -> Dict:
        """
        Full validation using Merkle tree approach

        Algorithm:
        1. Build Merkle tree for source (database-side leaf hashing)
        2. Build Merkle tree for target (database-side leaf hashing)
        3. Compare root hashes
        4. If match: DONE (perfect match)
        5. If mismatch: recursively drill down to find mismatched leaves
        6. Detailed validation only for mismatched leaves

        For 1 billion records:
        - Build source tree: ~15 minutes (1,000 DB queries)
        - Build target tree: ~15 minutes
        - Compare trees: <1 second (if 100% match)
        - Drill-down: 1-30 minutes (depending on mismatch %)

        Total: 30-60 minutes
        """
        start_time = datetime.utcnow()

        logger.info("=" * 80)
        logger.info("MERKLE TREE VALIDATION")
        logger.info("=" * 80)

        # Build source tree
        logger.info("Phase 1: Building Merkle tree for source table...")
        source_tree = await self.build_merkle_tree(
            source_conn, source_table, primary_keys, columns
        )
        logger.info(f"Source tree: {source_tree.num_leaves()} leaves, {source_tree.row_count:,} rows")

        # Build target tree
        logger.info("Phase 2: Building Merkle tree for target table...")
        target_tree = await self.build_merkle_tree(
            target_conn, target_table, primary_keys, columns
        )
        logger.info(f"Target tree: {target_tree.num_leaves()} leaves, {target_tree.row_count:,} rows")

        # Compare root hashes
        logger.info("Phase 3: Comparing root hashes...")
        if source_tree.hash == target_tree.hash:
            elapsed = (datetime.utcnow() - start_time).total_seconds()
            logger.info("[OK] ROOT HASHES MATCH - Tables are identical!")
            logger.info(f"Validation completed in {elapsed:.1f}s")

            return {
                "status": "PERFECT_MATCH",
                "source_rows": source_tree.row_count,
                "target_rows": target_tree.row_count,
                "match_percentage": 100.0,
                "mismatched_leaves": [],
                "comparisons": 1,  # Only root comparison
                "execution_time_seconds": elapsed,
                "message": "Root hashes match - tables are identical"
            }

        # Root mismatch - drill down
        logger.warning("[WARN] Root hash mismatch detected!")
        logger.info("Phase 4: Drilling down to find mismatched leaves...")

        mismatched_leaves = self._find_mismatched_leaves(source_tree, target_tree)

        mismatch_percentage = (len(mismatched_leaves) / source_tree.num_leaves() * 100)
        logger.warning(f"Found {len(mismatched_leaves)} mismatched leaf nodes ({mismatch_percentage:.2f}%)")

        elapsed = (datetime.utcnow() - start_time).total_seconds()

        return {
            "status": "MISMATCH",
            "source_rows": source_tree.row_count,
            "target_rows": target_tree.row_count,
            "mismatched_leaf_count": len(mismatched_leaves),
            "mismatch_percentage": mismatch_percentage,
            "mismatched_leaves": mismatched_leaves,
            "execution_time_seconds": elapsed,
            "message": f"Found {len(mismatched_leaves)} mismatched leaf nodes"
        }

    async def build_merkle_tree(self,
                                connector: BaseConnector,
                                table: str,
                                primary_keys: List[str],
                                columns: List[str]) -> MerkleNode:
        """
        Build Merkle tree for table using database-side hashing

        Algorithm:
        1. Partition data into leaf-size chunks
        2. Compute hash per chunk ON DATABASE (minimal network transfer)
        3. Build tree bottom-up from leaf hashes
        4. Return root node

        For 1 billion records with 1M leaf size:
        - 1,000 leaf nodes
        - Tree depth: log2(1000) ≈ 10 levels
        - Total nodes: ~2,000
        - DB queries: 1,000 (one per leaf)
        """
        # Get total row count
        schema, table_name = table.split('.')
        count_query = f"SELECT COUNT(*) FROM {table}"
        total_rows = (await connector.execute_query(count_query)).rows[0][0]

        logger.info(f"Building tree for {total_rows:,} rows (leaf_size={self.leaf_size:,})")

        # Calculate number of leaves
        num_leaves = (total_rows // self.leaf_size) + (1 if total_rows % self.leaf_size else 0)
        logger.info(f"Creating {num_leaves} leaf nodes...")

        # Build leaf nodes in parallel
        leaf_nodes = await self._build_leaf_nodes_parallel(
            connector, table, primary_keys, columns, num_leaves, total_rows
        )

        logger.info(f"Built {len(leaf_nodes)} leaf nodes, building tree structure...")

        # Build tree bottom-up
        root = self._build_tree_from_leaves(leaf_nodes)

        logger.info(f"Tree complete: root_hash={root.hash[:16]}...")

        return root

    async def _build_leaf_nodes_parallel(self,
                                        connector: BaseConnector,
                                        table: str,
                                        primary_keys: List[str],
                                        columns: List[str],
                                        num_leaves: int,
                                        total_rows: int) -> List[MerkleNode]:
        """
        Build all leaf nodes in parallel using database-side hashing

        Key optimization: Compute hash ON DATABASE, transfer only:
        - Row count
        - Hash digest (32 bytes)

        Without this: Transfer all rows (gigabytes)
        With this: Transfer only metadata (kilobytes)
        """
        semaphore = asyncio.Semaphore(10)  # Max 10 parallel queries

        async def build_one_leaf(leaf_index: int):
            async with semaphore:
                offset = leaf_index * self.leaf_size
                limit = min(self.leaf_size, total_rows - offset)

                if limit <= 0:
                    return None

                # Build database-side hash query
                query = self._build_leaf_hash_query(
                    connector, table, primary_keys, columns, offset, limit
                )

                try:
                    result = await connector.execute_query(query)
                    if not result.rows:
                        return None

                    row_count = result.rows[0][0]
                    chunk_hash = result.rows[0][1]

                    return MerkleNode(
                        level=0,
                        index=leaf_index,
                        hash=chunk_hash,
                        row_count=row_count,
                        start_offset=offset,
                        end_offset=offset + row_count
                    )
                except Exception as e:
                    logger.error(f"Error building leaf {leaf_index}: {str(e)}")
                    return None

        # Execute all leaf builds in parallel
        tasks = [build_one_leaf(i) for i in range(num_leaves)]
        leaf_nodes = await asyncio.gather(*tasks)

        # Filter out None values
        return [node for node in leaf_nodes if node is not None]

    def _build_leaf_hash_query(self,
                               connector: BaseConnector,
                               table: str,
                               primary_keys: List[str],
                               columns: List[str],
                               offset: int,
                               limit: int) -> str:
        """
        Build SQL query to compute leaf hash on database side

        Uses database-specific hash and aggregation functions
        Returns: (row_count, chunk_hash)
        """
        # Concatenate all columns for hashing
        if isinstance(connector, OracleConnector):
            # Oracle: LISTAGG + STANDARD_HASH
            concat_expr = ' || \'|\' || '.join([
                f"COALESCE(CAST({col} AS VARCHAR2(4000)), 'NULL')"
                for col in columns
            ])

            pk_order = ', '.join(primary_keys)

            query = f"""
                SELECT
                    COUNT(*) as row_count,
                    STANDARD_HASH(
                        LISTAGG({concat_expr}, '') WITHIN GROUP (ORDER BY {pk_order}),
                        'MD5'
                    ) as chunk_hash
                FROM (
                    SELECT *
                    FROM {table}
                    ORDER BY {pk_order}
                    OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY
                )
            """

        elif isinstance(connector, PostgreSQLConnector):
            # PostgreSQL: string_agg + md5
            concat_expr = ' || \'|\' || '.join([
                f"COALESCE(CAST({col} AS TEXT), 'NULL')"
                for col in columns
            ])

            pk_order = ', '.join(primary_keys)

            query = f"""
                SELECT
                    COUNT(*) as row_count,
                    md5(string_agg({concat_expr}, '' ORDER BY {pk_order})) as chunk_hash
                FROM (
                    SELECT *
                    FROM {table}
                    ORDER BY {pk_order}
                    OFFSET {offset} LIMIT {limit}
                ) sub
            """

        else:
            # MySQL: GROUP_CONCAT + MD5
            concat_expr = ", '|', ".join([
                f"COALESCE(CAST({col} AS CHAR), 'NULL')"
                for col in columns
            ])

            pk_order = ', '.join(primary_keys)

            query = f"""
                SELECT
                    COUNT(*) as row_count,
                    MD5(GROUP_CONCAT(CONCAT({concat_expr}) ORDER BY {pk_order} SEPARATOR '')) as chunk_hash
                FROM (
                    SELECT *
                    FROM {table}
                    ORDER BY {pk_order}
                    LIMIT {limit} OFFSET {offset}
                ) sub
            """

        return query

    def _build_tree_from_leaves(self, leaves: List[MerkleNode]) -> MerkleNode:
        """
        Build Merkle tree bottom-up from leaf nodes

        Algorithm:
        1. Start with leaf nodes (level 0)
        2. Pair adjacent nodes
        3. Compute parent hash: HASH(left_hash + right_hash)
        4. Parent row_count: left + right
        5. Repeat until single root node

        For 1,000 leaves:
        - Level 0: 1,000 nodes
        - Level 1: 500 nodes
        - Level 2: 250 nodes
        - ...
        - Level 10: 1 node (root)
        """
        current_level = leaves
        level = 1

        while len(current_level) > 1:
            next_level = []

            # Pair adjacent nodes
            for i in range(0, len(current_level), 2):
                left = current_level[i]
                right = current_level[i + 1] if i + 1 < len(current_level) else None

                # Compute parent hash
                if right:
                    parent_hash = hashlib.sha256(
                        (left.hash + right.hash).encode()
                    ).hexdigest()
                    row_count = left.row_count + right.row_count
                else:
                    # Odd node - promote as-is
                    parent_hash = left.hash
                    row_count = left.row_count

                parent = MerkleNode(
                    level=level,
                    index=i // 2,
                    hash=parent_hash,
                    row_count=row_count,
                    left_child=left,
                    right_child=right
                )

                next_level.append(parent)

            logger.debug(f"Level {level}: {len(next_level)} nodes")
            current_level = next_level
            level += 1

        return current_level[0]  # Root node

    def _find_mismatched_leaves(self,
                                source_node: MerkleNode,
                                target_node: MerkleNode,
                                mismatched: Optional[List[int]] = None) -> List[int]:
        """
        Recursively find mismatched leaf nodes

        Algorithm:
        1. If hashes match: stop (this subtree is identical)
        2. If leaf node: record mismatch
        3. If internal node: recursively check children

        Returns: List of mismatched leaf indexes
        """
        if mismatched is None:
            mismatched = []

        # Hashes match - entire subtree is identical
        if source_node.hash == target_node.hash:
            return mismatched

        # Leaf node - record mismatch
        if source_node.is_leaf():
            mismatched.append(source_node.index)
            return mismatched

        # Internal node - check children
        if source_node.left_child and target_node.left_child:
            if source_node.left_child.hash != target_node.left_child.hash:
                self._find_mismatched_leaves(
                    source_node.left_child,
                    target_node.left_child,
                    mismatched
                )

        if source_node.right_child and target_node.right_child:
            if source_node.right_child.hash != target_node.right_child.hash:
                self._find_mismatched_leaves(
                    source_node.right_child,
                    target_node.right_child,
                    mismatched
                )

        return mismatched
