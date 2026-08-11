"""
Comparators for cell and row comparison.

Comparators handle the actual comparison logic after normalization.
"""

import pandas as pd
import numpy as np
from typing import Any, List, Dict, Optional, Tuple
from abc import ABC, abstractmethod


class CellComparator:
    """
    Compare individual cell values.

    Handles comparison of normalized values with appropriate logic
    for different data types.
    """

    def __init__(self, numeric_tolerance: float = 1e-9):
        self.numeric_tolerance = numeric_tolerance

    def compare(
        self,
        value1: Any,
        value2: Any
    ) -> Tuple[bool, Optional[str]]:
        """
        Compare two cell values.

        Returns:
            (are_equal: bool, difference_type: str or None)

        difference_type can be:
            - None (values are equal)
            - "value" (different values)
            - "type" (different types)
            - "null_mismatch" (one null, one not)
        """

        # Both null/nan
        if pd.isna(value1) and pd.isna(value2):
            return True, None

        # One null, one not
        if pd.isna(value1) or pd.isna(value2):
            return False, "null_mismatch"

        # Both numeric - use tolerance
        if isinstance(value1, (int, float)) and isinstance(value2, (int, float)):
            if np.isclose(value1, value2, rtol=self.numeric_tolerance, atol=self.numeric_tolerance):
                return True, None
            else:
                return False, "value"

        # Type mismatch
        if type(value1) != type(value2):
            # Try comparing as strings
            if str(value1) == str(value2):
                return True, None
            return False, "type"

        # Direct comparison
        if value1 == value2:
            return True, None

        return False, "value"


class RowComparator:
    """
    Compare entire rows and identify cell-level differences.
    """

    def __init__(
        self,
        cell_comparator: Optional[CellComparator] = None,
        normalizers: Optional[List] = None
    ):
        self.cell_comparator = cell_comparator or CellComparator()
        self.normalizers = normalizers or []

    def compare_rows(
        self,
        source_row: pd.Series,
        target_row: pd.Series,
        compare_columns: List[str],
        column_mapping: Dict[str, str]
    ) -> Dict:
        """
        Compare two rows cell-by-cell.

        Returns:
            {
                'is_identical': bool,
                'matching_cells': int,
                'total_cells': int,
                'differences': [
                    {
                        'column': str,
                        'source_value': Any,
                        'target_value': Any,
                        'difference_type': str
                    },
                    ...
                ]
            }
        """

        differences = []
        matching_cells = 0
        total_cells = len(compare_columns)

        for src_col in compare_columns:
            tgt_col = column_mapping.get(src_col, src_col)

            # Get values
            src_val = source_row.get(src_col)
            tgt_val = target_row.get(tgt_col) if tgt_col in target_row.index else None

            # Apply normalizers
            for normalizer in self.normalizers:
                src_val = normalizer.normalize(src_val)
                tgt_val = normalizer.normalize(tgt_val)

            # Compare
            is_equal, diff_type = self.cell_comparator.compare(src_val, tgt_val)

            if is_equal:
                matching_cells += 1
            else:
                differences.append({
                    'column': src_col,
                    'source_value': src_val,
                    'target_value': tgt_val,
                    'difference_type': diff_type
                })

        return {
            'is_identical': len(differences) == 0,
            'matching_cells': matching_cells,
            'total_cells': total_cells,
            'similarity': matching_cells / total_cells if total_cells > 0 else 0.0,
            'differences': differences
        }

    def compare_dataframes(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        matched_pairs: List[Tuple[int, int]],
        compare_columns: List[str],
        column_mapping: Dict[str, str]
    ) -> List[Dict]:
        """
        Compare multiple matched row pairs.

        Returns:
            List of comparison results for each matched pair
        """

        results = []

        for src_idx, tgt_idx in matched_pairs:
            src_row = source_df.loc[src_idx]
            tgt_row = target_df.loc[tgt_idx]

            comparison = self.compare_rows(
                src_row, tgt_row, compare_columns, column_mapping
            )

            comparison['source_index'] = src_idx
            comparison['target_index'] = tgt_idx

            results.append(comparison)

        return results


class ColumnComparator:
    """
    Compare column schemas between two dataframes.

    Checks column names, types, and order.
    """

    def compare_schemas(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        case_sensitive: bool = False
    ) -> Dict:
        """
        Compare column schemas with offset detection.

        Returns:
            {
                'exact_matches': [(src_col, tgt_col), ...],
                'case_mismatch': [(src_col, tgt_col), ...],
                'missing_from_target': [col, ...],
                'extra_in_target': [col, ...],
                'type_mismatches': [(col, src_type, tgt_type), ...],
                'structural_issues': [str, ...]  # Detected structural problems
            }
        """

        # Detect column offset (Unnamed columns at start indicating header shift)
        structural_issues = []

        # Check for unnamed columns at the start of target (indicates header offset)
        target_unnamed_prefix = []
        for col in target_df.columns:
            if str(col).startswith('Unnamed:'):
                target_unnamed_prefix.append(col)
            else:
                break  # Stop at first named column

        # Check for unnamed columns at the start of source
        source_unnamed_prefix = []
        for col in source_df.columns:
            if str(col).startswith('Unnamed:'):
                source_unnamed_prefix.append(col)
            else:
                break

        # Report structural issues
        if len(target_unnamed_prefix) > 0:
            structural_issues.append(
                f"Target has {len(target_unnamed_prefix)} unnamed column(s) at the start. "
                f"Headers appear to start from column {chr(65 + len(target_unnamed_prefix))} instead of column A. "
                f"This suggests data layout differences between files."
            )

        if len(source_unnamed_prefix) > 0:
            structural_issues.append(
                f"Source has {len(source_unnamed_prefix)} unnamed column(s) at the start."
            )

        # Filter out unnamed columns for actual comparison
        source_cols = set(col for col in source_df.columns if not str(col).startswith('Unnamed:'))
        target_cols = set(col for col in target_df.columns if not str(col).startswith('Unnamed:'))

        exact_matches = []
        case_mismatch = []
        missing_from_target = []
        extra_in_target = []
        type_mismatches = []

        # Compare column names
        if case_sensitive:
            exact_matches = list(source_cols & target_cols)
            missing_from_target = list(source_cols - target_cols)
            extra_in_target = list(target_cols - source_cols)
        else:
            # Case-insensitive comparison
            source_lower = {col.lower(): col for col in source_cols}
            target_lower = {col.lower(): col for col in target_cols}

            for lower_col, src_col in source_lower.items():
                if lower_col in target_lower:
                    tgt_col = target_lower[lower_col]
                    if src_col == tgt_col:
                        exact_matches.append((src_col, tgt_col))
                    else:
                        case_mismatch.append((src_col, tgt_col))
                else:
                    missing_from_target.append(src_col)

            for lower_col, tgt_col in target_lower.items():
                if lower_col not in source_lower:
                    extra_in_target.append(tgt_col)

        # Compare data types for matching columns
        column_mapping = {src: tgt for src, tgt in exact_matches + case_mismatch}

        for src_col, tgt_col in column_mapping.items():
            src_type = str(source_df[src_col].dtype)
            tgt_type = str(target_df[tgt_col].dtype)

            if src_type != tgt_type:
                type_mismatches.append((src_col, src_type, tgt_type))

        return {
            'exact_matches': exact_matches,
            'case_mismatch': case_mismatch,
            'missing_from_target': missing_from_target,
            'extra_in_target': extra_in_target,
            'type_mismatches': type_mismatches,
            'column_mapping': column_mapping,
            'structural_issues': structural_issues,
            'target_column_offset': len(target_unnamed_prefix),
            'source_column_offset': len(source_unnamed_prefix)
        }
