"""
Row Matcher - Order-Independent Row Matching
Matches rows by content hash, not position

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import Dict, Any, List, Optional
import pandas as pd
from app.utils.row_hasher import RowHasher


class RowMatcher:
    """
    Match rows between source and target DataFrames based on content,
    not position. Enables order-independent validation.

    Features:
    - Match by full row hash or specific key columns
    - Track position mapping (source row X → target row Y)
    - Detect missing, extra, and matched rows
    - Detect data differences in matched rows
    - Generate comprehensive match report
    """

    def __init__(self):
        """Initialize RowMatcher with RowHasher"""
        self.hasher = RowHasher()

    def match_rows(
        self,
        source: pd.DataFrame,
        target: pd.DataFrame,
        key_columns: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Match rows between source and target DataFrames

        Args:
            source: Source DataFrame
            target: Target DataFrame
            key_columns: Optional list of columns to use as key for matching.
                        If None, uses all columns (full row hash).

        Returns:
            Dictionary containing match results:
            {
                "total_source_rows": int,
                "total_target_rows": int,
                "matched_rows": int,
                "matched_with_differences": int,
                "missing_rows": int,
                "extra_rows": int,
                "match_rate_percent": float,
                "position_mapping": dict,  # source_idx → target_idx
                "missing_row_details": list,
                "extra_row_details": list,
                "difference_details": list
            }
        """
        # Handle empty DataFrames
        total_source = len(source)
        total_target = len(target)

        if total_source == 0:
            return {
                "total_source_rows": 0,
                "total_target_rows": total_target,
                "matched_rows": 0,
                "matched_with_differences": 0,
                "missing_rows": 0,
                "extra_rows": total_target,
                "match_rate_percent": 0.0,
                "position_mapping": {},
                "missing_row_details": [],
                "extra_row_details": self._get_row_details(target, list(range(total_target))),
                "difference_details": []
            }

        if total_target == 0:
            return {
                "total_source_rows": total_source,
                "total_target_rows": 0,
                "matched_rows": 0,
                "matched_with_differences": 0,
                "missing_rows": total_source,
                "extra_rows": 0,
                "match_rate_percent": 0.0,
                "position_mapping": {},
                "missing_row_details": self._get_row_details(source, list(range(total_source))),
                "extra_row_details": [],
                "difference_details": []
            }

        # Calculate hashes for matching
        source_hashes = self.hasher.calculate_dataframe_hashes(source, columns=key_columns)
        target_hashes = self.hasher.calculate_dataframe_hashes(target, columns=key_columns)

        # Build hash → indices mapping
        source_hash_map = {}  # hash → list of source indices
        for idx, hash_val in enumerate(source_hashes):
            if hash_val not in source_hash_map:
                source_hash_map[hash_val] = []
            source_hash_map[hash_val].append(idx)

        target_hash_map = {}  # hash → list of target indices
        for idx, hash_val in enumerate(target_hashes):
            if hash_val not in target_hash_map:
                target_hash_map[hash_val] = []
            target_hash_map[hash_val].append(idx)

        # Perform matching
        matched_source_indices = set()
        matched_target_indices = set()
        position_mapping = {}  # source_idx → target_idx
        difference_details = []
        matched_with_differences = 0

        # Match source rows
        for hash_val, source_indices in source_hash_map.items():
            if hash_val in target_hash_map:
                target_indices = target_hash_map[hash_val]

                # Match pairs (handle duplicates)
                for i, src_idx in enumerate(source_indices):
                    if i < len(target_indices):
                        tgt_idx = target_indices[i]
                        matched_source_indices.add(src_idx)
                        matched_target_indices.add(tgt_idx)
                        position_mapping[src_idx] = tgt_idx

                        # If using key columns, check for data differences
                        if key_columns is not None:
                            diff = self._compare_rows(
                                source.iloc[src_idx],
                                target.iloc[tgt_idx],
                                key_columns
                            )
                            if diff:
                                matched_with_differences += 1
                                difference_details.append({
                                    "source_row": src_idx,
                                    "target_row": tgt_idx,
                                    "differences": diff
                                })

        # Calculate statistics
        matched_rows = len(matched_source_indices)
        missing_rows = total_source - matched_rows
        extra_rows = total_target - len(matched_target_indices)

        match_rate_percent = (matched_rows / total_source * 100) if total_source > 0 else 0.0

        # Get details for missing and extra rows
        missing_indices = [i for i in range(total_source) if i not in matched_source_indices]
        extra_indices = [i for i in range(total_target) if i not in matched_target_indices]

        missing_row_details = self._get_row_details(source, missing_indices)
        extra_row_details = self._get_row_details(target, extra_indices)

        return {
            "total_source_rows": total_source,
            "total_target_rows": total_target,
            "matched_rows": matched_rows,
            "matched_with_differences": matched_with_differences,
            "missing_rows": missing_rows,
            "extra_rows": extra_rows,
            "match_rate_percent": round(match_rate_percent, 2),
            "position_mapping": position_mapping,
            "missing_row_details": missing_row_details,
            "extra_row_details": extra_row_details,
            "difference_details": difference_details
        }

    def _compare_rows(
        self,
        source_row: pd.Series,
        target_row: pd.Series,
        key_columns: List[str]
    ) -> Optional[Dict[str, Any]]:
        """
        Compare two rows column-by-column (excluding key columns)

        Args:
            source_row: Source row
            target_row: Target row
            key_columns: Columns used for matching (don't compare these)

        Returns:
            Dictionary of differences or None if rows are identical
        """
        differences = {}

        # Check for column structure differences
        source_cols = set(source_row.index)
        target_cols = set(target_row.index)
        missing_cols = source_cols - target_cols
        extra_cols = target_cols - source_cols

        # Mark missing columns as differences
        for col in missing_cols:
            if col not in key_columns:
                differences[col] = {
                    "source": source_row[col],
                    "target": "COLUMN MISSING"
                }

        # Mark extra columns as differences
        for col in extra_cols:
            if col not in key_columns:
                differences[col] = {
                    "source": "COLUMN MISSING",
                    "target": target_row[col]
                }

        # Compare all common columns except key columns
        common_columns = source_cols & target_cols
        for col in common_columns:
            if col not in key_columns:
                source_val = source_row[col]
                target_val = target_row[col]

                # Handle NaN/None comparison
                source_is_null = pd.isna(source_val)
                target_is_null = pd.isna(target_val)

                if source_is_null and target_is_null:
                    continue  # Both null, considered equal

                if source_is_null or target_is_null:
                    differences[col] = {
                        "source": None if source_is_null else source_val,
                        "target": None if target_is_null else target_val
                    }
                    continue

                # Compare values
                if source_val != target_val:
                    differences[col] = {
                        "source": source_val,
                        "target": target_val
                    }

        return differences if differences else None

    def _get_row_details(
        self,
        df: pd.DataFrame,
        indices: List[int],
        max_rows: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get details for specific rows

        Args:
            df: DataFrame
            indices: List of row indices
            max_rows: Maximum rows to return

        Returns:
            List of row details
        """
        details = []

        for idx in indices[:max_rows]:
            row = df.iloc[idx]
            details.append({
                "row_index": int(idx),
                "data": row.to_dict()
            })

        if len(indices) > max_rows:
            details.append({
                "note": f"... and {len(indices) - max_rows} more rows"
            })

        return details
