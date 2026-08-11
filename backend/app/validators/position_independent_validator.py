"""
Position Independent Row Validator - Unordered Row Comparison

Validates data based on row content, not row position/order.
Supports File-to-File, DB-to-DB, DB-to-File, File-to-DB validations.

Use Cases:
- SAP BOBJ to Power BI migration validation
- Report reconciliation where sorting differs
- Database migration testing
- Any scenario where row order doesn't matter

Performance:
- Handles millions of records
- Memory-efficient hashing approach
- O(n) complexity using hash sets
"""

import pandas as pd
import numpy as np
import hashlib
from dataclasses import dataclass
from typing import List, Dict, Set, Tuple, Optional, Any
from datetime import datetime
from collections import Counter
import logging

logger = logging.getLogger(__name__)


@dataclass
class RowValidationResult:
    """Result of position-independent validation"""
    validation_type: str = "Position Independent (Unordered)"
    source_records: int = 0
    target_records: int = 0
    matched_rows: int = 0
    missing_rows: int = 0  # In source but not in target
    extra_rows: int = 0    # In target but not in source
    duplicate_mismatches: int = 0
    status: str = "UNKNOWN"
    execution_time_seconds: float = 0.0

    # Detailed information
    missing_row_details: List[Dict] = None
    extra_row_details: List[Dict] = None
    duplicate_mismatch_details: List[Dict] = None

    def __post_init__(self):
        if self.missing_row_details is None:
            self.missing_row_details = []
        if self.extra_row_details is None:
            self.extra_row_details = []
        if self.duplicate_mismatch_details is None:
            self.duplicate_mismatch_details = []


class PositionIndependentValidator:
    """
    Validates rows by content, ignoring position/order

    Algorithm:
    1. Generate row signature (hash) for each row
    2. Build signature sets for source and target
    3. Compare sets: Missing = Source - Target, Extra = Target - Source
    4. Compare duplicate counts for matching signatures

    Benefits:
    - O(n) complexity (much faster than O(n²) nested loops)
    - Memory efficient using hashes
    - Handles millions of records
    - Accurate duplicate detection
    """

    def __init__(self,
                 hash_algorithm: str = 'md5',
                 normalize_data: bool = True,
                 trim_strings: bool = True,
                 case_sensitive: bool = False):
        """
        Initialize validator

        Args:
            hash_algorithm: 'md5' or 'sha256' (md5 is faster)
            normalize_data: Apply data standardization
            trim_strings: Remove leading/trailing spaces
            case_sensitive: Case-sensitive string comparison
        """
        self.hash_algorithm = hash_algorithm
        self.normalize_data = normalize_data
        self.trim_strings = trim_strings
        self.case_sensitive = case_sensitive

    def validate(self,
                 source_df: pd.DataFrame,
                 target_df: pd.DataFrame,
                 columns: Optional[List[str]] = None) -> RowValidationResult:
        """
        Perform position-independent validation

        Args:
            source_df: Source DataFrame
            target_df: Target DataFrame
            columns: Columns to compare (None = all common columns)

        Returns:
            RowValidationResult with detailed comparison
        """
        start_time = datetime.now()

        logger.info("="*80)
        logger.info("POSITION INDEPENDENT VALIDATION")
        logger.info("="*80)
        logger.info(f"Source rows: {len(source_df)}")
        logger.info(f"Target rows: {len(target_df)}")

        # Determine columns to compare
        if columns is None:
            columns = list(set(source_df.columns) & set(target_df.columns))
            logger.info(f"Using {len(columns)} common columns")
        else:
            logger.info(f"Using {len(columns)} specified columns")

        # Generate row signatures
        logger.info("Generating row signatures...")
        source_signatures = self._generate_signatures(source_df, columns)
        target_signatures = self._generate_signatures(target_df, columns)

        logger.info(f"Source unique signatures: {len(set(source_signatures))}")
        logger.info(f"Target unique signatures: {len(set(target_signatures))}")

        # Compare signatures
        logger.info("Comparing signatures...")
        result = self._compare_signatures(
            source_df, target_df, source_signatures, target_signatures, columns
        )

        # Calculate execution time
        execution_time = (datetime.now() - start_time).total_seconds()
        result.execution_time_seconds = execution_time

        # Determine status
        if result.missing_rows == 0 and result.extra_rows == 0 and result.duplicate_mismatches == 0:
            result.status = "PASS"
        else:
            result.status = "FAIL"

        logger.info("="*80)
        logger.info(f"RESULT: {result.status}")
        logger.info(f"Matched: {result.matched_rows}, Missing: {result.missing_rows}, "
                   f"Extra: {result.extra_rows}, Duplicate Mismatches: {result.duplicate_mismatches}")
        logger.info(f"Execution time: {execution_time:.2f}s")
        logger.info("="*80)

        return result

    def _normalize_value(self, value) -> str:
        """
        Normalize a single value for comparison

        Standardization rules:
        - NULL/NaN → empty string
        - Trim spaces (if enabled)
        - Convert to string
        - Lowercase (if case-insensitive)
        """
        # Handle NaN/None
        if pd.isna(value):
            return ""

        # Convert to string
        str_val = str(value)

        # Trim spaces
        if self.trim_strings:
            str_val = str_val.strip()

        # Case sensitivity
        if not self.case_sensitive:
            str_val = str_val.lower()

        return str_val

    def _generate_row_signature(self, row: pd.Series, columns: List[str]) -> str:
        """
        Generate unique signature for a row

        Creates: "value1|value2|value3" format, then hashes

        Example:
            Row: ID=1, Name=John, Salary=1000
            Signature: "1|john|1000"
            Hash: md5("1|john|1000") = "a1b2c3..."
        """
        # Extract values for specified columns
        values = []
        for col in columns:
            if col in row.index:
                value = row[col]
                normalized = self._normalize_value(value)
                values.append(normalized)
            else:
                values.append("")  # Missing column

        # Create signature string
        signature_str = "|".join(values)

        # Hash the signature for efficiency
        if self.hash_algorithm == 'sha256':
            return hashlib.sha256(signature_str.encode()).hexdigest()
        else:  # md5 (faster)
            return hashlib.md5(signature_str.encode()).hexdigest()

    def _generate_signatures(self, df: pd.DataFrame, columns: List[str]) -> List[str]:
        """
        Generate signatures for all rows in DataFrame

        Returns:
            List of signature hashes (one per row)
        """
        signatures = []
        for idx, row in df.iterrows():
            signature = self._generate_row_signature(row, columns)
            signatures.append(signature)

        return signatures

    def _compare_signatures(self,
                           source_df: pd.DataFrame,
                           target_df: pd.DataFrame,
                           source_signatures: List[str],
                           target_signatures: List[str],
                           columns: List[str]) -> RowValidationResult:
        """
        Compare signature lists and detect differences

        Algorithm:
        1. Count occurrences of each signature
        2. Missing = signatures in source but not in target
        3. Extra = signatures in target but not in source
        4. Duplicate mismatches = same signature but different counts
        """
        result = RowValidationResult()
        result.source_records = len(source_df)
        result.target_records = len(target_df)

        # Count signature occurrences
        source_counter = Counter(source_signatures)
        target_counter = Counter(target_signatures)

        # Get unique signatures
        source_set = set(source_counter.keys())
        target_set = set(target_counter.keys())

        # Find missing signatures (in source but not in target)
        missing_sigs = source_set - target_set

        # Find extra signatures (in target but not in source)
        extra_sigs = target_set - source_set

        # Find signatures with duplicate count mismatches
        duplicate_mismatch_sigs = set()
        for sig in source_set & target_set:
            if source_counter[sig] != target_counter[sig]:
                duplicate_mismatch_sigs.add(sig)

        # Count matched rows (signatures that exist in both with same count)
        matched_sigs = (source_set & target_set) - duplicate_mismatch_sigs
        matched_rows = sum(source_counter[sig] for sig in matched_sigs)

        result.matched_rows = matched_rows
        result.missing_rows = sum(source_counter[sig] for sig in missing_sigs)
        result.extra_rows = sum(target_counter[sig] for sig in extra_sigs)
        result.duplicate_mismatches = len(duplicate_mismatch_sigs)

        # Generate detailed reports (limited to first 100 for performance)
        logger.info("Generating detailed reports...")

        # Missing rows details
        if missing_sigs:
            result.missing_row_details = self._get_row_details(
                source_df, source_signatures, missing_sigs, columns, limit=100
            )

        # Extra rows details
        if extra_sigs:
            result.extra_row_details = self._get_row_details(
                target_df, target_signatures, extra_sigs, columns, limit=100
            )

        # Duplicate mismatch details
        if duplicate_mismatch_sigs:
            result.duplicate_mismatch_details = []
            for sig in list(duplicate_mismatch_sigs)[:100]:
                # Find sample row
                sample_row = self._find_row_by_signature(source_df, source_signatures, sig, columns)
                result.duplicate_mismatch_details.append({
                    'row_content': sample_row,
                    'source_count': source_counter[sig],
                    'target_count': target_counter[sig]
                })

        return result

    def _get_row_details(self,
                        df: pd.DataFrame,
                        signatures: List[str],
                        sig_set: Set[str],
                        columns: List[str],
                        limit: int = 100) -> List[Dict]:
        """
        Get row details for given signatures

        Returns first occurrence of each signature (up to limit)
        """
        details = []
        sig_to_row = {}

        for idx, sig in enumerate(signatures):
            if sig in sig_set and sig not in sig_to_row:
                row = df.iloc[idx]
                row_dict = {col: row[col] if col in row.index else None for col in columns}
                sig_to_row[sig] = row_dict
                details.append(row_dict)

                if len(details) >= limit:
                    break

        return details

    def _find_row_by_signature(self,
                               df: pd.DataFrame,
                               signatures: List[str],
                               target_sig: str,
                               columns: List[str]) -> Dict:
        """Find first row matching given signature"""
        for idx, sig in enumerate(signatures):
            if sig == target_sig:
                row = df.iloc[idx]
                return {col: row[col] if col in row.index else None for col in columns}
        return {}


def validate_dataframes_unordered(source_df: pd.DataFrame,
                                  target_df: pd.DataFrame,
                                  columns: Optional[List[str]] = None,
                                  case_sensitive: bool = False) -> RowValidationResult:
    """
    Convenience function for position-independent validation

    Example:
        result = validate_dataframes_unordered(source_df, target_df)
        if result.status == "PASS":
            print("All rows match!")
        else:
            print(f"Missing: {result.missing_rows}, Extra: {result.extra_rows}")
    """
    validator = PositionIndependentValidator(case_sensitive=case_sensitive)
    return validator.validate(source_df, target_df, columns)
