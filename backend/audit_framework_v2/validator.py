"""
Enterprise Validation Orchestrator

Position-independent, multi-stage validation for 1M+ records.
"""

import pandas as pd
import time
from typing import Dict, Any

from .config import ValidationConfig
from .engines.signature_engine import SignatureEngine, ColumnMapper
from .engines.matching_engine import MultiStageMatchingEngine, DuplicateAnalyzer


class ValidationResult:
    """Container for all validation results"""

    def __init__(self):
        self.column_mapping = None
        self.exact_matches = []
        self.warning_matches = []
        self.unmatched_source = []
        self.unmatched_target = []
        self.duplicate_analysis = []
        self.stats = {}
        self.duration = 0.0
        self.original_source_column_count = 0  # Store original column count before any modifications
        self.original_target_column_count = 0  # Store original column count before any modifications


class EnterpriseValidator:
    """
    Enterprise-grade position-independent validation.

    Architecture:
    1. Map columns (fuzzy)
    2. Generate signatures (raw + normalized)
    3. Multi-stage matching (exact → normalized)
    4. Duplicate analysis
    5. Statistics

    Performance: O(n) for datasets up to 1M+ rows
    """

    def __init__(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        config: ValidationConfig = None
    ):
        self.source_df = source_df.copy()
        self.target_df = target_df.copy()
        self.config = config or ValidationConfig.default()

        # Initialize engines
        self.signature_engine = SignatureEngine(self.config)
        self.column_mapper = ColumnMapper(self.config)
        self.matching_engine = MultiStageMatchingEngine(self.config)
        self.duplicate_analyzer = DuplicateAnalyzer()

    def validate(self) -> ValidationResult:
        """
        Run full enterprise validation.

        Returns ValidationResult with all analysis.
        """
        print("\n" + "="*80)
        print("ENTERPRISE AUDIT VALIDATION PLATFORM v2.0")
        print("="*80)
        print(f"Source: {len(self.source_df)} rows x {len(self.source_df.columns)} columns")
        print(f"Target: {len(self.target_df)} rows x {len(self.target_df.columns)} columns")
        print(f"Strategy: {self.config.matching_strategy.value}")
        print("="*80)

        start_time = time.time()
        result = ValidationResult()

        # Store original column counts BEFORE any modifications
        result.original_source_column_count = len(self.source_df.columns)
        result.original_target_column_count = len(self.target_df.columns)

        # STEP 1: Column Mapping
        print("\n[STEP 1] Column mapping...")

        column_map_result = self.column_mapper.map_columns(
            list(self.source_df.columns),
            list(self.target_df.columns)
        )

        result.column_mapping = column_map_result

        print(f"  Mapped: {len(column_map_result['mapping'])} columns")
        print(f"  Unmapped source: {len(column_map_result['unmapped_source'])}")
        print(f"  Unmapped target: {len(column_map_result['unmapped_target'])}")

        # Track column name mismatches separately
        result.column_name_mismatches = []

        if not column_map_result['mapping']:
            raise ValueError("No columns could be mapped between source and target")

        # Get columns to compare
        # CRITICAL: Only use EXACT column name matches for row validation
        # Fuzzy matches (Year→booked_year) are COLUMN warnings, not ROW failures
        exact_match_columns = []
        fuzzy_match_columns = []

        for src_col, tgt_col in column_map_result['mapping'].items():
            if src_col == tgt_col:
                exact_match_columns.append(src_col)
            else:
                fuzzy_match_columns.append((src_col, tgt_col))

        # Maintain source column order
        source_col_order = list(self.source_df.columns)
        compare_columns = [col for col in source_col_order if col in exact_match_columns]

        print(f"  Exact match columns: {len(exact_match_columns)}")
        print(f"  Fuzzy match columns (column name warnings): {len(fuzzy_match_columns)}")
        if fuzzy_match_columns:
            for src, tgt in fuzzy_match_columns[:5]:
                print(f"    '{src}' != '{tgt}' (column name mismatch)")

        # Store for stats
        result.column_name_mismatches = fuzzy_match_columns

        # Create target dataframe with only exact-match columns
        target_mapped = self.target_df[compare_columns].copy()

        print(f"  Columns used for row validation: {len(compare_columns)}")

        # STEP 2: Generate Signatures
        print(f"\n[STEP 2] Generating signatures for {len(self.source_df)} + {len(target_mapped)} rows...")

        sig_start = time.time()

        source_with_sigs = self.signature_engine.generate_signatures_batch(
            self.source_df,
            compare_columns,
            signature_types=['raw', 'normalized']
        )

        target_with_sigs = self.signature_engine.generate_signatures_batch(
            target_mapped,
            compare_columns,
            signature_types=['raw', 'normalized']
        )

        sig_duration = time.time() - sig_start
        print(f"  Signatures generated in {sig_duration:.2f}s")

        # STEP 3: Multi-Stage Matching
        match_result = self.matching_engine.match_rows(
            source_with_sigs,
            target_with_sigs,
            column_map_result['mapping']
        )

        result.exact_matches = match_result['exact_matches']
        result.warning_matches = match_result['warning_matches']
        result.unmatched_source = match_result['unmatched_source']
        result.unmatched_target = match_result['unmatched_target']

        # STEP 4: Duplicate Analysis
        print(f"\n[STEP 4] Analyzing duplicates...")

        dup_start = time.time()

        if self.config.duplicates.enable_duplicate_analysis:
            result.duplicate_analysis = self.duplicate_analyzer.analyze(
                source_with_sigs,
                target_with_sigs,
                signature_column='__raw_sig__'
            )

            print(f"  Duplicate signatures: {len(result.duplicate_analysis)}")
            print(f"  Analysis completed in {time.time() - dup_start:.2f}s")
        else:
            print(f"  Skipped (disabled in config)")

        # STEP 5: Statistics
        result.duration = time.time() - start_time

        total_matched = len(result.exact_matches) + len(result.warning_matches)
        total_source = len(self.source_df)

        validation_pct = (total_matched / total_source * 100) if total_source > 0 else 0.0

        result.stats = {
            'source_rows': len(self.source_df),
            'target_rows': len(self.target_df),
            'exact_matches': len(result.exact_matches),
            'warning_matches': len(result.warning_matches),
            'total_matched': total_matched,
            'unmatched_source': len(result.unmatched_source),
            'unmatched_target': len(result.unmatched_target),
            # Missing = rows in source that have no match in target
            # Extra = rows in target that have no match in source
            # These represent actual data differences, not just row count differences
            'missing_rows': len(result.unmatched_source),
            'extra_rows': len(result.unmatched_target),
            'duplicate_signatures': len(result.duplicate_analysis),
            'column_name_mismatches': len(result.column_name_mismatches),
            'columns_mapped': len(column_map_result['mapping']),
            'columns_unmapped_source': len(column_map_result['unmapped_source']),
            'columns_unmapped_target': len(column_map_result['unmapped_target']),
            'validation_percentage': validation_pct,
            'duration_seconds': round(result.duration, 2),
            'rows_per_second': round(total_source / result.duration) if result.duration > 0 else 0
        }

        # Store dataframes for later use (report generation)
        result.source_df = source_with_sigs
        result.target_df = target_with_sigs

        print("\n" + "="*80)
        print("VALIDATION COMPLETE")
        print("="*80)
        print(f"Duration: {result.stats['duration_seconds']}s")
        print(f"Throughput: {result.stats['rows_per_second']} rows/second")
        print(f"Validation Success: {result.stats['validation_percentage']:.1f}%")
        print("="*80 + "\n")

        return result
