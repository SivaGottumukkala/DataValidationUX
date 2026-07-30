"""
Enhanced Validation Orchestrator
Integrates all validators: Row Matcher, Column Validator, Text Processor

🟢 GREEN PHASE: Implementation to pass tests
"""

import pandas as pd
from typing import Dict, Any, List, Optional, Union
from pathlib import Path

from app.validators.row_matcher import RowMatcher
from app.validators.column_case_validator import ColumnCaseValidator
from app.utils.text_file_processor import TextFileProcessor


class ValidationOrchestrator:
    """
    Orchestrates all validation operations.

    Routes validation to appropriate validator based on input type:
    - DataFrames -> Column + Row validation
    - Text files -> Text file comparison
    - Mixed scenarios -> Combined validation

    Returns comprehensive validation report with overall status.
    """

    def __init__(self):
        """Initialize orchestrator with all validators"""
        self.row_matcher = RowMatcher()
        self.column_validator = ColumnCaseValidator(case_sensitive=True)
        self.text_processor = TextFileProcessor()

    def validate(
        self,
        source: Union[pd.DataFrame, str],
        target: Union[pd.DataFrame, str],
        key_columns: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Validate source vs target (DataFrames)

        Args:
            source: Source DataFrame
            target: Target DataFrame
            key_columns: Optional list of key columns for row matching

        Returns:
            Comprehensive validation report with:
            {
                "status": "PASS" | "WARNING" | "FAIL",
                "column_validation": {...},
                "row_validation": {...},
                "summary": {...},
                "metadata": {...}
            }
        """
        # Extract metadata
        metadata = {
            "source_row_count": len(source),
            "target_row_count": len(target),
            "source_column_count": len(source.columns),
            "target_column_count": len(target.columns)
        }

        # Step 1: Column Validation
        source_columns = source.columns.tolist()
        target_columns = target.columns.tolist()
        column_result = self.column_validator.validate(source_columns, target_columns)

        # Step 2: Align DataFrames if column case mismatches exist
        # This ensures row matching works even with case differences
        if column_result.get("column_mapping"):
            target_aligned = target.copy()
            # Rename target columns to match source (for comparison purposes)
            reverse_mapping = {v: k for k, v in column_result["column_mapping"].items()}
            target_aligned = target_aligned.rename(columns=reverse_mapping)
        else:
            target_aligned = target

        # Step 3: Row Validation
        row_result = self.row_matcher.match_rows(source, target_aligned, key_columns=key_columns)

        # Step 4: Determine Overall Status
        overall_status = self._determine_status(column_result, row_result)

        # Step 5: Generate Summary
        summary = self._generate_summary(column_result, row_result)

        return {
            "status": overall_status,
            "column_validation": column_result,
            "row_validation": row_result,
            "summary": summary,
            "metadata": metadata
        }

    def validate_files(
        self,
        source_file: str,
        target_file: str,
        diff_level: str = 'line'
    ) -> Dict[str, Any]:
        """
        Validate text files (notepad to notepad)

        Args:
            source_file: Path to source text file
            target_file: Path to target text file
            diff_level: 'line', 'word', or 'character'

        Returns:
            Validation report with text comparison results
        """
        # Text file comparison
        text_result = self.text_processor.compare_files(
            source_file,
            target_file,
            diff_level=diff_level
        )

        overall_status = "PASS" if text_result["status"] == "IDENTICAL" else "FAIL"

        return {
            "status": overall_status,
            "text_validation": text_result,
            "summary": {
                "total_validations": 1,
                "passed": 1 if text_result["status"] == "IDENTICAL" else 0,
                "failed": 0 if text_result["status"] == "IDENTICAL" else 1,
                "warnings": 0
            }
        }

    def _determine_status(
        self,
        column_result: Dict[str, Any],
        row_result: Dict[str, Any]
    ) -> str:
        """
        Determine overall validation status

        Priority:
        1. FAIL - if row validation fails (missing/extra rows)
        2. WARNING - if only column case mismatches
        3. PASS - if everything matches

        Args:
            column_result: Column validation results
            row_result: Row validation results

        Returns:
            "PASS" | "WARNING" | "FAIL"
        """
        # Check row validation first (higher priority)
        if row_result["missing_rows"] > 0 or row_result["extra_rows"] > 0:
            return "FAIL"

        # Check for data differences in matched rows
        if row_result.get("matched_with_differences", 0) > 0:
            return "WARNING"

        # Check column validation
        if column_result["status"] == "WARNING":
            return "WARNING"

        # Everything passed
        return "PASS"

    def _generate_summary(
        self,
        column_result: Dict[str, Any],
        row_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate validation summary

        Args:
            column_result: Column validation results
            row_result: Row validation results

        Returns:
            Summary dictionary with counts
        """
        total_validations = 2  # Column + Row
        passed = 0
        failed = 0
        warnings = 0

        # Column validation
        if column_result["status"] == "PASS":
            passed += 1
        elif column_result["status"] == "WARNING":
            warnings += 1
        else:
            failed += 1

        # Row validation
        if row_result["missing_rows"] == 0 and row_result["extra_rows"] == 0:
            if row_result.get("matched_with_differences", 0) == 0:
                passed += 1
            else:
                warnings += 1
        else:
            failed += 1

        return {
            "total_validations": total_validations,
            "passed": passed,
            "failed": failed,
            "warnings": warnings
        }
