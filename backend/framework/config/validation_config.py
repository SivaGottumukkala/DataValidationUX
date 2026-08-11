"""
Configuration classes for data validation framework.

Defines all configurable parameters for matching, normalization,
performance, and reporting.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class MatchingStrategy(Enum):
    """Available matching strategies"""
    EXACT = "exact"           # Hash-based exact matching
    FUZZY = "fuzzy"           # Similarity-based matching
    KEY_BASED = "key_based"   # Match by key columns
    POSITION = "position"     # Row-by-row position matching
    SCHEMA_ONLY = "schema"    # Structure validation only


class NullHandlingMode(Enum):
    """How to handle null/blank values"""
    STRICT = "strict"         # blank ≠ 0 ≠ null (all different)
    BLANK_EQUALS_NULL = "blank_equals_null"  # blank = null ≠ 0
    BLANK_EQUALS_ZERO = "blank_equals_zero"  # blank = 0 ≠ null
    ALL_EQUAL = "all_equal"   # blank = null = 0


@dataclass
class MatchingConfig:
    """Configuration for row matching strategy"""

    strategy: MatchingStrategy = MatchingStrategy.FUZZY
    fuzzy_threshold: float = 0.70  # 70% columns must match
    key_columns: Optional[List[str]] = None  # For KEY_BASED strategy
    case_sensitive_keys: bool = False

    def __post_init__(self):
        if not 0.0 <= self.fuzzy_threshold <= 1.0:
            raise ValueError("fuzzy_threshold must be between 0.0 and 1.0")

        if self.strategy == MatchingStrategy.KEY_BASED and not self.key_columns:
            raise ValueError("key_columns required for KEY_BASED strategy")


@dataclass
class NormalizationConfig:
    """Configuration for data normalization"""

    # Numeric handling
    numeric_as_float: bool = True  # Convert all numbers to float (45 = 45.0)
    numeric_tolerance: float = 1e-9  # Tolerance for float comparison

    # String handling
    string_case_sensitive: bool = False
    string_trim_whitespace: bool = True
    string_normalize_unicode: bool = False

    # Null/blank handling
    null_handling: NullHandlingMode = NullHandlingMode.STRICT

    # Date/time handling
    date_format: Optional[str] = None  # Parse dates with specific format
    datetime_tolerance_seconds: int = 0  # Allow time differences

    # Boolean handling
    treat_01_as_boolean: bool = True  # 0/1 same as False/True
    boolean_values: Dict[str, bool] = field(default_factory=lambda: {
        'true': True, 'false': False,
        'yes': True, 'no': False,
        '1': True, '0': False,
        't': True, 'f': False,
        'y': True, 'n': False
    })


@dataclass
class PerformanceConfig:
    """Configuration for performance optimization"""

    # Memory management
    max_rows_in_memory: int = 100000  # Chunk if larger
    chunk_size: int = 10000

    # Parallel processing
    enable_parallel: bool = True
    max_workers: Optional[int] = None  # None = auto-detect

    # Progress reporting
    show_progress: bool = True
    progress_interval: int = 1000  # Report every N rows

    # Limits
    max_differences_to_analyze: int = 1000  # Stop detailed analysis after N
    max_differences_in_report: int = 500  # Only show first N in report


@dataclass
class ReportingConfig:
    """Configuration for output reporting"""

    # Report content
    include_matched_rows: bool = False  # Show identical rows in report
    cell_level_details: bool = True  # Show cell-by-cell differences
    generate_summary: bool = True

    # Report format
    excel_highlight_differences: bool = True
    excel_max_column_width: int = 50

    # Verbosity
    console_verbosity: str = "normal"  # quiet | normal | verbose | debug


@dataclass
class ValidationConfig:
    """
    Complete configuration for data validation.

    Example:
        config = ValidationConfig(
            matching=MatchingConfig(
                strategy=MatchingStrategy.FUZZY,
                fuzzy_threshold=0.80
            ),
            normalization=NormalizationConfig(
                string_case_sensitive=False,
                null_handling=NullHandlingMode.BLANK_EQUALS_NULL
            ),
            performance=PerformanceConfig(
                chunk_size=5000,
                enable_parallel=True
            )
        )
    """

    matching: MatchingConfig = field(default_factory=MatchingConfig)
    normalization: NormalizationConfig = field(default_factory=NormalizationConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    reporting: ReportingConfig = field(default_factory=ReportingConfig)

    @classmethod
    def default(cls) -> 'ValidationConfig':
        """Get default configuration"""
        return cls()

    @classmethod
    def for_large_dataset(cls) -> 'ValidationConfig':
        """Optimized configuration for large datasets (1M+ rows)"""
        return cls(
            performance=PerformanceConfig(
                max_rows_in_memory=50000,
                chunk_size=10000,
                enable_parallel=True,
                max_differences_to_analyze=500,
                max_differences_in_report=100
            ),
            reporting=ReportingConfig(
                include_matched_rows=False,
                cell_level_details=False  # Skip for performance
            )
        )

    @classmethod
    def for_exact_comparison(cls) -> 'ValidationConfig':
        """Configuration for exact matching only"""
        return cls(
            matching=MatchingConfig(
                strategy=MatchingStrategy.EXACT
            ),
            normalization=NormalizationConfig(
                numeric_as_float=True,
                string_case_sensitive=False,
                null_handling=NullHandlingMode.STRICT
            )
        )

    @classmethod
    def for_flexible_comparison(cls) -> 'ValidationConfig':
        """Configuration for flexible fuzzy matching"""
        return cls(
            matching=MatchingConfig(
                strategy=MatchingStrategy.FUZZY,
                fuzzy_threshold=0.60  # More lenient
            ),
            normalization=NormalizationConfig(
                numeric_as_float=True,
                string_case_sensitive=False,
                null_handling=NullHandlingMode.BLANK_EQUALS_NULL
            )
        )
