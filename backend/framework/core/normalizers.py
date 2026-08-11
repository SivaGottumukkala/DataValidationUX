"""
Data normalizers for consistent comparison.

Normalizers transform values to a standard format so that semantically
equivalent values (like 45 and 45.0) are treated as identical.
"""

import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from typing import Any, Dict
from datetime import datetime, date
from ..config.validation_config import NullHandlingMode


class BaseNormalizer(ABC):
    """Abstract base class for normalizers"""

    @abstractmethod
    def normalize(self, value: Any) -> Any:
        """Normalize a value to standard format"""
        pass


class NumericNormalizer(BaseNormalizer):
    """
    Normalize numeric values.

    Converts all numeric types (int, float) to float for comparison.
    This ensures 45 == 45.0
    """

    def __init__(self, as_float: bool = True, tolerance: float = 1e-9):
        self.as_float = as_float
        self.tolerance = tolerance

    def normalize(self, value: Any) -> Any:
        """Convert numeric values to float"""
        if pd.isna(value):
            return value

        if isinstance(value, (int, float, np.integer, np.floating)):
            if self.as_float:
                return float(value)
            return value

        # Try parsing string as number
        if isinstance(value, str):
            try:
                # Try float first
                num_val = float(value)
                return num_val if self.as_float else num_val
            except (ValueError, TypeError):
                pass

        return value


class StringNormalizer(BaseNormalizer):
    """
    Normalize string values.

    Handles case sensitivity, whitespace trimming, and unicode normalization.
    """

    def __init__(
        self,
        case_sensitive: bool = False,
        trim_whitespace: bool = True,
        normalize_unicode: bool = False
    ):
        self.case_sensitive = case_sensitive
        self.trim_whitespace = trim_whitespace
        self.normalize_unicode = normalize_unicode

    def normalize(self, value: Any) -> Any:
        """Normalize string values"""
        if pd.isna(value):
            return value

        if not isinstance(value, str):
            value = str(value)

        if self.trim_whitespace:
            value = value.strip()

        if not self.case_sensitive:
            value = value.lower()

        if self.normalize_unicode:
            import unicodedata
            value = unicodedata.normalize('NFKC', value)

        return value


class NullNormalizer(BaseNormalizer):
    """
    Normalize null/blank/zero values according to configuration.

    Handles the complex logic of when blank == null == 0.
    """

    def __init__(self, mode: NullHandlingMode = NullHandlingMode.STRICT):
        self.mode = mode

    def normalize(self, value: Any) -> Any:
        """Normalize null-like values according to mode"""

        # Determine what type of "empty" this is
        is_none = value is None or pd.isna(value)
        is_blank = isinstance(value, str) and value.strip() == ""
        is_zero = value == 0 or value == 0.0

        if self.mode == NullHandlingMode.STRICT:
            # Keep all distinct
            return value

        elif self.mode == NullHandlingMode.BLANK_EQUALS_NULL:
            # Treat blank strings same as None
            if is_blank:
                return None
            return value

        elif self.mode == NullHandlingMode.BLANK_EQUALS_ZERO:
            # Treat blank strings same as 0
            if is_blank:
                return 0
            return value

        elif self.mode == NullHandlingMode.ALL_EQUAL:
            # Treat blank, null, and 0 all as equivalent
            if is_none or is_blank or is_zero:
                return None  # Normalize all to None
            return value

        return value


class BooleanNormalizer(BaseNormalizer):
    """
    Normalize boolean values.

    Converts various representations (0/1, true/false, yes/no) to standard boolean.
    """

    def __init__(
        self,
        treat_01_as_boolean: bool = True,
        boolean_map: Dict[str, bool] = None
    ):
        self.treat_01_as_boolean = treat_01_as_boolean
        self.boolean_map = boolean_map or {
            'true': True, 'false': False,
            'yes': True, 'no': False,
            '1': True, '0': False,
            't': True, 'f': False,
            'y': True, 'n': False
        }

    def normalize(self, value: Any) -> Any:
        """Normalize boolean-like values"""
        if pd.isna(value):
            return value

        # Already boolean
        if isinstance(value, bool):
            return value

        # Numeric 0/1
        if self.treat_01_as_boolean and value in (0, 1):
            return bool(value)

        # String representations
        if isinstance(value, str):
            lower_val = value.strip().lower()
            if lower_val in self.boolean_map:
                return self.boolean_map[lower_val]

        return value


class DateTimeNormalizer(BaseNormalizer):
    """
    Normalize date/datetime values.

    Converts various date formats to standard datetime objects.
    """

    def __init__(
        self,
        date_format: str = None,
        tolerance_seconds: int = 0
    ):
        self.date_format = date_format
        self.tolerance_seconds = tolerance_seconds

    def normalize(self, value: Any) -> Any:
        """Normalize date/datetime values"""
        if pd.isna(value):
            return value

        # Already datetime
        if isinstance(value, (datetime, date, pd.Timestamp)):
            return pd.Timestamp(value)

        # Parse string
        if isinstance(value, str):
            try:
                if self.date_format:
                    dt = datetime.strptime(value, self.date_format)
                else:
                    dt = pd.to_datetime(value)
                return pd.Timestamp(dt)
            except (ValueError, TypeError):
                pass

        return value


class CompositeNormalizer(BaseNormalizer):
    """
    Apply multiple normalizers in sequence.

    Useful for applying a chain of normalizations.
    """

    def __init__(self, normalizers: list):
        self.normalizers = normalizers

    def normalize(self, value: Any) -> Any:
        """Apply all normalizers in sequence"""
        for normalizer in self.normalizers:
            value = normalizer.normalize(value)
        return value


def create_normalizers_from_config(config):
    """
    Factory function to create normalizers from configuration.

    Args:
        config: NormalizationConfig instance

    Returns:
        List of normalizer instances
    """
    normalizers = []

    # Null normalizer (apply first)
    normalizers.append(NullNormalizer(mode=config.null_handling))

    # Numeric normalizer
    normalizers.append(NumericNormalizer(
        as_float=config.numeric_as_float,
        tolerance=config.numeric_tolerance
    ))

    # String normalizer
    normalizers.append(StringNormalizer(
        case_sensitive=config.string_case_sensitive,
        trim_whitespace=config.string_trim_whitespace,
        normalize_unicode=config.string_normalize_unicode
    ))

    # Boolean normalizer
    normalizers.append(BooleanNormalizer(
        treat_01_as_boolean=config.treat_01_as_boolean,
        boolean_map=config.boolean_values
    ))

    # DateTime normalizer
    normalizers.append(DateTimeNormalizer(
        date_format=config.date_format,
        tolerance_seconds=config.datetime_tolerance_seconds
    ))

    return normalizers
