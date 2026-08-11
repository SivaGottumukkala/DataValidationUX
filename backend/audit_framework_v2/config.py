"""
Enterprise Validation Configuration

All thresholds, rules, and performance settings are configurable.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum


class HashAlgorithm(Enum):
    """Hash algorithm for signature generation"""
    MD5 = "md5"  # Fast, good distribution
    SHA256 = "sha256"  # More secure, slower


class MatchingStrategy(Enum):
    """Overall matching strategy"""
    THREE_STAGE = "three_stage"  # Exact → Normalized → Fuzzy
    TWO_STAGE = "two_stage"       # Exact → Normalized only
    EXACT_ONLY = "exact_only"     # Fastest, strictest


@dataclass
class PerformanceConfig:
    """Performance and scalability settings"""

    # Chunking
    chunk_size: int = 100000  # Process 100K rows per chunk
    use_chunking: bool = True

    # Parallelization
    max_workers: int = 4  # CPU cores to use
    enable_parallel: bool = True

    # Memory
    max_memory_mb: int = 4096  # 4GB limit
    stream_large_files: bool = True

    # Partitioning
    enable_partitioning: bool = False  # Future: partition by hash bucket
    partition_key: Optional[str] = None

    # Hash algorithm
    hash_algorithm: HashAlgorithm = HashAlgorithm.MD5


@dataclass
class ColumnMappingConfig:
    """Fuzzy column name matching settings"""

    ignore_case: bool = True
    trim_spaces: bool = True
    remove_underscores: bool = True
    remove_special_chars: bool = True

    # 0.0 to 1.0 - how similar column names must be
    similarity_threshold: float = 0.50  # Very lenient - matches even loosely similar names


@dataclass
class NormalizationRules:
    """Rules for normalized hash generation"""

    # String normalization
    lowercase: bool = True
    trim_whitespace: bool = True
    collapse_whitespace: bool = True  # "New  York" → "new york"
    remove_special_chars: bool = False  # "ABC-123" → "ABC123"

    # Numeric normalization
    normalize_numeric_format: bool = True  # 100 = 100.00
    numeric_precision: int = 2  # Round to 2 decimals

    # Date normalization
    normalize_dates: bool = True  # 01/01/2025 = 2025-01-01
    date_format: str = "%Y-%m-%d"  # Target format


@dataclass
class WarningRules:
    """Rules for warning detection"""

    # What differences should be warnings vs failures?
    case_difference_is_warning: bool = True
    leading_space_is_warning: bool = True
    trailing_space_is_warning: bool = True
    whitespace_difference_is_warning: bool = True
    special_char_difference_is_warning: bool = True
    numeric_format_difference_is_warning: bool = True
    date_format_difference_is_warning: bool = True

    # Numeric tolerance
    numeric_tolerance: float = 1e-9


@dataclass
class DuplicateAnalysisConfig:
    """Duplicate detection settings"""

    enable_duplicate_analysis: bool = True
    report_all_duplicates: bool = True  # Even when counts match
    max_duplicates_to_report: int = 10000  # Limit for sanity


@dataclass
class ReportingConfig:
    """Report generation settings"""

    # Which sheets to generate
    generate_summary: bool = True
    generate_exact_matches: bool = True
    generate_warning_matches: bool = True
    generate_failed_matches: bool = True
    generate_missing_rows: bool = True
    generate_extra_rows: bool = True
    generate_duplicate_analysis: bool = True
    generate_column_mapping: bool = True
    generate_statistics: bool = True

    # Sampling for large reports
    max_rows_per_sheet: int = 100000  # Don't create 1M row sheets
    sample_large_results: bool = True  # Sample if exceeds max
    sample_strategy: str = "random"  # "random" | "first" | "stratified"


@dataclass
class ValidationConfig:
    """
    Master configuration for enterprise validation platform.

    All settings are configurable - no hardcoded business rules.
    """

    # Core settings
    matching_strategy: MatchingStrategy = MatchingStrategy.THREE_STAGE

    # Component configs
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    column_mapping: ColumnMappingConfig = field(default_factory=ColumnMappingConfig)
    normalization: NormalizationRules = field(default_factory=NormalizationRules)
    warnings: WarningRules = field(default_factory=WarningRules)
    duplicates: DuplicateAnalysisConfig = field(default_factory=DuplicateAnalysisConfig)
    reporting: ReportingConfig = field(default_factory=ReportingConfig)

    @classmethod
    def default(cls):
        """Balanced configuration for typical use cases"""
        return cls()

    @classmethod
    def high_performance(cls):
        """Optimized for speed - 1M rows in 60 seconds"""
        return cls(
            matching_strategy=MatchingStrategy.TWO_STAGE,  # Skip fuzzy
            performance=PerformanceConfig(
                chunk_size=200000,  # Larger chunks
                max_workers=8,  # More parallelism
                enable_parallel=True
            )
        )

    @classmethod
    def strict_audit(cls):
        """Maximum thoroughness - report everything"""
        return cls(
            matching_strategy=MatchingStrategy.THREE_STAGE,
            warnings=WarningRules(
                numeric_tolerance=0.0  # Zero tolerance
            ),
            duplicates=DuplicateAnalysisConfig(
                report_all_duplicates=True
            )
        )

    @classmethod
    def memory_constrained(cls):
        """For systems with limited RAM"""
        return cls(
            performance=PerformanceConfig(
                chunk_size=50000,  # Smaller chunks
                max_workers=2,
                max_memory_mb=2048
            )
        )
