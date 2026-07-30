"""
Column Case Validator - Case-Sensitive Column Name Validation
Detects case mismatches with WARNING level for developer clarification

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import Dict, Any, List


class ColumnCaseValidator:
    """
    Validate column names with case sensitivity.

    By default, detects case mismatches (e.g., "EmpId" vs "empid") and
    reports them as WARNINGs requiring developer clarification.

    Use case: Ensure column name changes are intentional, not data quality issues.
    """

    def __init__(self, case_sensitive: bool = True):
        """
        Initialize ColumnCaseValidator

        Args:
            case_sensitive: If True (default), column names must match exactly.
                           If False, case is ignored.
        """
        self.case_sensitive = case_sensitive

    def validate(
        self,
        source_columns: List[str],
        target_columns: List[str]
    ) -> Dict[str, Any]:
        """
        Validate column names between source and target

        Args:
            source_columns: List of source column names
            target_columns: List of target column names

        Returns:
            Dictionary containing validation results:
            {
                "status": "PASS" | "WARNING",
                "total_mismatches": int,
                "mismatches": [
                    {
                        "severity": "WARNING",
                        "source_column": str,
                        "target_column": str,
                        "message": str,
                        "recommendation": str,
                        "action": str
                    }
                ],
                "column_mapping": dict
            }
        """
        mismatches = []
        column_mapping = {}

        if not self.case_sensitive:
            # Case-insensitive mode: normalize to lowercase for comparison
            source_lower_map = {col.lower(): col for col in source_columns}
            target_lower_map = {col.lower(): col for col in target_columns}

            # All matches are exact (case-insensitive)
            for col_lower, source_col in source_lower_map.items():
                if col_lower in target_lower_map:
                    target_col = target_lower_map[col_lower]
                    column_mapping[source_col] = target_col

            status = "PASS"
            total_mismatches = 0

        else:
            # Case-sensitive mode: detect case mismatches
            # Build lowercase → original mapping for fuzzy matching
            source_lower_map = {col.lower(): col for col in source_columns}
            target_lower_map = {col.lower(): col for col in target_columns}

            for source_col in source_columns:
                source_lower = source_col.lower()

                # Check for exact match first
                if source_col in target_columns:
                    column_mapping[source_col] = source_col
                    continue

                # Check for case-insensitive match (but not exact)
                if source_lower in target_lower_map:
                    target_col = target_lower_map[source_lower]

                    # Case mismatch detected!
                    mismatches.append({
                        "severity": "WARNING",
                        "issue_type": "column_name_case_mismatch",
                        "source_column": source_col,
                        "target_column": target_col,
                        "message": (
                            f"Column name case mismatch detected: '{source_col}' vs '{target_col}'. "
                            "Developer clarification required."
                        ),
                        "recommendation": (
                            f"Confirm if '{source_col}' → '{target_col}' is an intentional change "
                            "or a data quality issue."
                        ),
                        "action": "Create defect ticket for developer review"
                    })

                    column_mapping[source_col] = target_col

            status = "WARNING" if mismatches else "PASS"
            total_mismatches = len(mismatches)

        return {
            "status": status,
            "total_mismatches": total_mismatches,
            "mismatches": mismatches,
            "column_mapping": column_mapping
        }
