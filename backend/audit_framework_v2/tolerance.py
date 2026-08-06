"""
Tolerance Configuration for Numeric Comparisons

Allows configurable tolerance for numeric differences:
- Absolute tolerance: ±0.01
- Relative tolerance: ±0.1%
- Per-column tolerance overrides
"""

from dataclasses import dataclass
from typing import Dict, Optional
import pandas as pd
import numpy as np


@dataclass
class ToleranceConfig:
    """
    Tolerance configuration for numeric validation

    Examples:
        # Allow ±0.01 absolute difference
        ToleranceConfig(absolute_tolerance=0.01)

        # Allow ±1% relative difference
        ToleranceConfig(relative_tolerance=0.01)

        # Column-specific tolerance
        ToleranceConfig(
            absolute_tolerance=0.01,
            column_overrides={
                'Price': 0.001,  # ±0.001 for Price column
                'Quantity': 1.0  # ±1 for Quantity column
            }
        )
    """

    # Global tolerances
    absolute_tolerance: Optional[float] = None  # e.g., 0.01 means ±0.01
    relative_tolerance: Optional[float] = None  # e.g., 0.01 means ±1%

    # Per-column overrides
    column_overrides: Dict[str, float] = None  # {column_name: tolerance}

    # Tolerance type per column
    column_tolerance_type: Dict[str, str] = None  # {column_name: 'absolute'|'relative'}

    def __post_init__(self):
        if self.column_overrides is None:
            self.column_overrides = {}
        if self.column_tolerance_type is None:
            self.column_tolerance_type = {}

    def get_tolerance(self, column_name: str) -> tuple[Optional[float], str]:
        """
        Get tolerance for specific column

        Returns:
            (tolerance_value, tolerance_type)
        """
        if column_name in self.column_overrides:
            tolerance = self.column_overrides[column_name]
            tolerance_type = self.column_tolerance_type.get(column_name, 'absolute')
            return tolerance, tolerance_type

        # Use global settings
        if self.absolute_tolerance is not None:
            return self.absolute_tolerance, 'absolute'
        elif self.relative_tolerance is not None:
            return self.relative_tolerance, 'relative'
        else:
            return None, 'none'

    def values_match(self, val1, val2, column_name: str = None) -> tuple[bool, Optional[str]]:
        """
        Check if two values match within tolerance

        Returns:
            (matches: bool, reason: str)
        """
        # Try to convert to numbers
        try:
            num1 = float(val1) if not pd.isna(val1) else None
            num2 = float(val2) if not pd.isna(val2) else None
        except (ValueError, TypeError):
            # Not numeric, exact match only
            return val1 == val2, None

        # Both null
        if num1 is None and num2 is None:
            return True, None

        # One null
        if num1 is None or num2 is None:
            return False, None

        # Get tolerance for this column
        tolerance, tol_type = self.get_tolerance(column_name)

        if tolerance is None:
            # No tolerance, exact match
            return num1 == num2, None

        # Calculate difference
        diff = abs(num1 - num2)

        if tol_type == 'absolute':
            # Absolute tolerance: |a - b| <= tolerance
            # Use small epsilon for float comparison
            matches = diff <= tolerance + 1e-10
            reason = f"diff={diff:.6f}, tolerance=±{tolerance}" if matches else None
            return matches, reason

        elif tol_type == 'relative':
            # Relative tolerance: |a - b| / max(|a|, |b|) <= tolerance
            max_val = max(abs(num1), abs(num2))
            if max_val == 0:
                matches = True  # Both zero
            else:
                relative_diff = diff / max_val
                matches = relative_diff <= tolerance
            reason = f"rel_diff={relative_diff:.6f}, tolerance=±{tolerance*100}%" if matches else None
            return matches, reason

        return False, None


class ToleranceValidator:
    """
    Validator that applies tolerance rules during comparison
    """

    def __init__(self, tolerance_config: ToleranceConfig):
        self.config = tolerance_config

    def compare_rows(
        self,
        source_row: pd.Series,
        target_row: pd.Series,
        columns: list[str]
    ) -> Dict:
        """
        Compare two rows with tolerance

        Returns:
            {
                'exact_match': bool,
                'tolerance_match': bool,
                'differences': [{col, src_val, tgt_val, diff, reason}]
            }
        """
        exact_match = True
        tolerance_match = True
        differences = []

        for col in columns:
            src_val = source_row.get(col)
            tgt_val = target_row.get(col)

            # Exact comparison
            if src_val != tgt_val:
                exact_match = False

                # Tolerance comparison
                matches, reason = self.config.values_match(src_val, tgt_val, col)

                if not matches:
                    tolerance_match = False

                differences.append({
                    'column': col,
                    'source_value': src_val,
                    'target_value': tgt_val,
                    'difference': abs(float(src_val) - float(tgt_val)) if matches else None,
                    'within_tolerance': matches,
                    'reason': reason
                })

        return {
            'exact_match': exact_match,
            'tolerance_match': tolerance_match,
            'differences': differences
        }

    def generate_tolerance_signature(
        self,
        row: pd.Series,
        columns: list[str]
    ) -> str:
        """
        Generate signature with tolerance applied

        Rounds numeric values to tolerance precision before hashing
        """
        import hashlib

        values = []
        for col in columns:
            val = row.get(col)

            # Try to apply tolerance rounding
            tolerance, tol_type = self.config.get_tolerance(col)

            if tolerance is not None and pd.notna(val):
                try:
                    num_val = float(val)

                    if tol_type == 'absolute':
                        # Round to tolerance precision
                        if tolerance >= 1:
                            precision = 0
                        else:
                            precision = -int(np.floor(np.log10(tolerance)))
                        rounded = round(num_val, precision)
                        values.append(str(rounded))
                    else:
                        # Relative tolerance - use original value
                        values.append(str(val))

                except (ValueError, TypeError):
                    values.append(str(val) if pd.notna(val) else '')
            else:
                values.append(str(val) if pd.notna(val) else '')

        signature_string = '|'.join(values)
        return hashlib.md5(signature_string.encode('utf-8')).hexdigest()


# Preset configurations
class TolerancePresets:
    """Common tolerance configurations"""

    @staticmethod
    def financial():
        """Financial data: ±0.01 (penny) tolerance"""
        return ToleranceConfig(absolute_tolerance=0.01)

    @staticmethod
    def percentage():
        """Percentage data: ±0.1% relative tolerance"""
        return ToleranceConfig(relative_tolerance=0.001)

    @staticmethod
    def integer():
        """Integer data: ±1 tolerance"""
        return ToleranceConfig(absolute_tolerance=1.0)

    @staticmethod
    def strict():
        """Strict: no tolerance"""
        return ToleranceConfig()

    @staticmethod
    def custom(absolute: float = None, relative: float = None):
        """Custom tolerance"""
        return ToleranceConfig(
            absolute_tolerance=absolute,
            relative_tolerance=relative
        )
