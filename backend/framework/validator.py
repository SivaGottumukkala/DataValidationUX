"""
Main DataValidator class - orchestrates the entire validation process.

This is the primary entry point for the framework.
"""

import pandas as pd
import time
from typing import Union, Optional, Dict, List
from pathlib import Path

from .config.validation_config import (
    ValidationConfig,
    MatchingStrategy
)
from .core.matchers import (
    ExactMatcher,
    FuzzyMatcher,
    KeyBasedMatcher,
    PositionMatcher
)
from .core.normalizers import create_normalizers_from_config
from .core.comparators import RowComparator, ColumnComparator
from .core.detector import DifferenceDetector


class ValidationResult:
    """
    Container for validation results.
    """

    def __init__(
        self,
        source_rows: int,
        target_rows: int,
        matched_pairs: List,
        unmatched_source: List,
        unmatched_target: List,
        comparison_results: List,
        schema_comparison: Dict,
        analysis: Dict,
        patterns: List[Dict],
        config: ValidationConfig,
        duration: float
    ):
        self.source_rows = source_rows
        self.target_rows = target_rows
        self.matched_pairs = matched_pairs
        self.unmatched_source = unmatched_source
        self.unmatched_target = unmatched_target
        self.comparison_results = comparison_results
        self.schema_comparison = schema_comparison
        self.analysis = analysis
        self.patterns = patterns
        self.config = config
        self.duration = duration

    @property
    def is_identical(self) -> bool:
        """Are the datasets identical?"""
        return (
            self.analysis['identical_rows'] == self.source_rows == self.target_rows
            and len(self.unmatched_source) == 0
            and len(self.unmatched_target) == 0
        )

    @property
    def summary(self) -> Dict:
        """Get summary statistics"""
        # Extract column counts from schema_comparison
        # schema_comparison has: exact_matches, case_mismatch, missing_from_target, extra_in_target
        exact_matches = self.schema_comparison.get('exact_matches', [])
        case_mismatch = self.schema_comparison.get('case_mismatch', [])
        missing_cols = self.schema_comparison.get('missing_from_target', [])
        extra_cols = self.schema_comparison.get('extra_in_target', [])

        # Calculate column counts
        source_cols = len(exact_matches) + len(case_mismatch) + len(missing_cols)
        target_cols = len(exact_matches) + len(case_mismatch) + len(extra_cols)
        exact_cols = len(exact_matches)

        return {
            'source_rows': self.source_rows,
            'target_rows': self.target_rows,
            'identical_rows': self.analysis['identical_rows'],
            'rows_with_differences': self.analysis['rows_with_differences'],
            'unmatched_source': len(self.unmatched_source),
            'unmatched_target': len(self.unmatched_target),
            'total_cell_differences': self.analysis['total_cell_differences'],
            'duration_seconds': round(self.duration, 2),
            'is_identical': self.is_identical,
            # Column information for UI
            'source_cols': source_cols,
            'target_cols': target_cols,
            'exact_match_cols': exact_cols,
            'warning_match_cols': 0,  # Framework doesn't have warning columns concept
            'missing_columns': missing_cols,
            'extra_columns': extra_cols,
        }

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'summary': self.summary,
            'analysis': self.analysis,
            'patterns': self.patterns,
            'schema_comparison': self.schema_comparison,
            'config': {
                'matching_strategy': self.config.matching.strategy.value,
                'fuzzy_threshold': self.config.matching.fuzzy_threshold,
                'null_handling': self.config.normalization.null_handling.value
            }
        }


class DataValidator:
    """
    Main validation orchestrator.

    Coordinates matching, comparison, and reporting for dataset validation.

    Usage:
        validator = DataValidator(source_df, target_df)
        result = validator.validate()

        # Or with custom config
        config = ValidationConfig.for_large_dataset()
        validator = DataValidator(source_df, target_df, config=config)
        result = validator.validate()
    """

    def __init__(
        self,
        source: Union[pd.DataFrame, str, Path],
        target: Union[pd.DataFrame, str, Path],
        config: Optional[ValidationConfig] = None
    ):
        """
        Initialize validator.

        Args:
            source: Source dataframe or file path
            target: Target dataframe or file path
            config: Validation configuration (uses defaults if None)
        """
        self.config = config or ValidationConfig.default()

        # Load dataframes
        self.source_df = self._load_data(source)
        self.target_df = self._load_data(target)

        # Initialize components
        self.normalizers = create_normalizers_from_config(self.config.normalization)
        self.matcher = self._create_matcher()
        self.row_comparator = RowComparator(normalizers=self.normalizers)
        self.column_comparator = ColumnComparator()
        self.detector = DifferenceDetector()

    def _load_data(self, data: Union[pd.DataFrame, str, Path]) -> pd.DataFrame:
        """Load data from dataframe or file"""
        if isinstance(data, pd.DataFrame):
            return data

        path = Path(data)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        # Load based on extension
        ext = path.suffix.lower()
        if ext == '.csv':
            return pd.read_csv(path)
        elif ext in ['.xlsx', '.xls']:
            return pd.read_excel(path)
        elif ext == '.parquet':
            return pd.read_parquet(path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")

    def _create_matcher(self):
        """Create appropriate matcher based on config"""
        strategy = self.config.matching.strategy

        if strategy == MatchingStrategy.EXACT:
            return ExactMatcher(normalizers=self.normalizers)

        elif strategy == MatchingStrategy.FUZZY:
            return FuzzyMatcher(
                threshold=self.config.matching.fuzzy_threshold,
                normalizers=self.normalizers
            )

        elif strategy == MatchingStrategy.KEY_BASED:
            return KeyBasedMatcher(
                key_columns=self.config.matching.key_columns,
                case_sensitive=self.config.matching.case_sensitive_keys,
                normalizers=self.normalizers
            )

        elif strategy == MatchingStrategy.POSITION:
            return PositionMatcher()

        else:
            raise ValueError(f"Unknown matching strategy: {strategy}")

    def validate(self) -> ValidationResult:
        """
        Run validation and return results.

        Returns:
            ValidationResult object with complete analysis
        """
        start_time = time.time()

        if self.config.reporting.console_verbosity != "quiet":
            print("\n" + "=" * 80)
            print("DATA VALIDATION FRAMEWORK")
            print("=" * 80)
            print(f"Strategy: {self.config.matching.strategy.value}")
            print(f"Source rows: {len(self.source_df)}")
            print(f"Target rows: {len(self.target_df)}")
            print()

        # Step 1: Schema comparison
        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            print("Step 1: Comparing schemas...")

        schema_comparison = self.column_comparator.compare_schemas(
            self.source_df,
            self.target_df,
            case_sensitive=self.config.normalization.string_case_sensitive
        )

        column_mapping = schema_comparison['column_mapping']
        compare_columns = [col for col, _ in schema_comparison['exact_matches'] + schema_comparison['case_mismatch']]

        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            print(f"  Exact matches: {len(schema_comparison['exact_matches'])}")
            print(f"  Case mismatches: {len(schema_comparison['case_mismatch'])}")
            print(f"  Missing from target: {len(schema_comparison['missing_from_target'])}")
            print(f"  Extra in target: {len(schema_comparison['extra_in_target'])}")
            print()

        # Step 2: Match rows
        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            print("Step 2: Matching rows...")

        matching_result = self.matcher.match(
            self.source_df,
            self.target_df,
            compare_columns,
            column_mapping
        )

        matched_pairs = matching_result['matched_pairs']
        unmatched_source = matching_result['unmatched_source']
        unmatched_target = matching_result['unmatched_target']

        if self.config.reporting.console_verbosity != "quiet":
            print(f"  Matched pairs: {len(matched_pairs)}")
            print(f"  Unmatched source: {len(unmatched_source)}")
            print(f"  Unmatched target: {len(unmatched_target)}")
            print()

        # Step 3: Compare matched rows
        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            print("Step 3: Comparing matched rows...")

        comparison_results = self.row_comparator.compare_dataframes(
            self.source_df,
            self.target_df,
            matched_pairs,
            compare_columns,
            column_mapping
        )

        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            identical_count = sum(1 for r in comparison_results if r['is_identical'])
            print(f"  Identical: {identical_count}")
            print(f"  With differences: {len(comparison_results) - identical_count}")
            print()

        # Step 4: Analyze differences
        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            print("Step 4: Analyzing differences...")

        analysis = self.detector.analyze_differences(comparison_results)

        # Extract all differences for pattern analysis
        all_differences = []
        for result in comparison_results:
            all_differences.extend(result.get('differences', []))

        patterns = self.detector.group_similar_differences(all_differences)

        if self.config.reporting.console_verbosity in ["verbose", "debug"]:
            print(f"  Total cell differences: {analysis['total_cell_differences']}")
            print(f"  Unique patterns: {len(patterns)}")
            print()

        duration = time.time() - start_time

        # Create result object
        result = ValidationResult(
            source_rows=len(self.source_df),
            target_rows=len(self.target_df),
            matched_pairs=matched_pairs,
            unmatched_source=unmatched_source,
            unmatched_target=unmatched_target,
            comparison_results=comparison_results,
            schema_comparison=schema_comparison,
            analysis=analysis,
            patterns=patterns,
            config=self.config,
            duration=duration
        )

        # Print summary
        if self.config.reporting.console_verbosity != "quiet":
            if self.config.reporting.console_verbosity == "verbose":
                summary_text = self.detector.generate_summary(analysis, patterns)
                print(summary_text)
            else:
                print("=" * 80)
                print(f"RESULT: {result.analysis['identical_rows']}/{result.source_rows} rows identical")
                print(f"Duration: {duration:.2f}s")
                print("=" * 80)
            print()

        return result
