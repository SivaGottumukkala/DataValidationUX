"""
Row Hasher - Calculate hashes for row comparison
Enables order-independent row matching

🟢 GREEN PHASE: Minimal implementation to pass tests
"""

import hashlib
import json
from typing import Dict, Any, List, Optional
import pandas as pd


class RowHasher:
    """
    Calculate hash values for data rows to enable order-independent matching.

    Features:
    - Consistent hashing regardless of column order
    - Handle null values
    - Handle different data types
    - Support for partial column hashing
    - Batch processing for DataFrames
    """

    def __init__(self, algorithm: str = "md5"):
        """
        Initialize RowHasher

        Args:
            algorithm: Hash algorithm to use ("md5" or "sha256")
        """
        self.algorithm = algorithm.lower()

        if self.algorithm not in ["md5", "sha256"]:
            raise ValueError("Algorithm must be 'md5' or 'sha256'")

    def calculate_row_hash(
        self,
        row_data: Dict[str, Any],
        columns: Optional[List[str]] = None
    ) -> str:
        """
        Calculate hash for a single row

        Args:
            row_data: Dictionary representing a row
            columns: Optional list of columns to include in hash.
                    If None, all columns are used.

        Returns:
            Hash string (32 chars for MD5, 64 for SHA256)
        """
        # Filter columns if specified
        if columns is not None:
            filtered_data = {k: row_data[k] for k in columns if k in row_data}
        else:
            filtered_data = row_data

        # Sort keys to ensure consistent ordering
        sorted_keys = sorted(filtered_data.keys())

        # Create ordered list of values
        ordered_values = []
        for key in sorted_keys:
            value = filtered_data[key]
            # Normalize value
            normalized = self._normalize_value(value)
            ordered_values.append((key, normalized))

        # Convert to JSON string for hashing
        # Use separators to ensure consistent formatting
        hash_input = json.dumps(
            ordered_values,
            sort_keys=True,
            default=str,
            separators=(',', ':')
        )

        # Calculate hash
        if self.algorithm == "md5":
            hash_obj = hashlib.md5(hash_input.encode('utf-8'))
        else:  # sha256
            hash_obj = hashlib.sha256(hash_input.encode('utf-8'))

        return hash_obj.hexdigest()

    def _normalize_value(self, value: Any) -> Any:
        """
        Normalize value for consistent hashing

        Args:
            value: Any value

        Returns:
            Normalized value
        """
        # Handle None/null
        if value is None or pd.isna(value):
            return None

        # Handle pandas timestamps
        if isinstance(value, pd.Timestamp):
            return value.isoformat()

        # Handle datetime
        try:
            from datetime import datetime, date
            if isinstance(value, (datetime, date)):
                return value.isoformat()
        except ImportError:
            pass

        # Handle boolean (before numeric check as bool is subclass of int)
        if isinstance(value, bool):
            return value

        # Handle numeric types - keep as is (int vs float distinction matters)
        if isinstance(value, (int, float)):
            return value

        # Everything else convert to string
        return str(value)

    def calculate_dataframe_hashes(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None
    ) -> List[str]:
        """
        Calculate hashes for all rows in a DataFrame

        Args:
            df: DataFrame to hash
            columns: Optional list of columns to include in hash

        Returns:
            List of hash strings (one per row)
        """
        hashes = []

        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            hash_value = self.calculate_row_hash(row_dict, columns=columns)
            hashes.append(hash_value)

        return hashes

    def add_hash_column(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        hash_column_name: str = "_row_hash"
    ) -> pd.DataFrame:
        """
        Add hash column to DataFrame

        Args:
            df: DataFrame to add hash column to
            columns: Optional list of columns to include in hash
            hash_column_name: Name for the hash column

        Returns:
            DataFrame with hash column added
        """
        df_copy = df.copy()
        hashes = self.calculate_dataframe_hashes(df_copy, columns=columns)
        df_copy[hash_column_name] = hashes
        return df_copy
