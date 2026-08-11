"""
Data Validation Framework

A robust, scalable framework for comparing datasets across various formats.
Supports multiple matching strategies, configurable normalization, and handles
datasets from small (1K rows) to very large (10M+ rows).

Usage:
    from framework import DataValidator, ValidationConfig

    validator = DataValidator(source, target)
    result = validator.validate()
"""

__version__ = "1.0.0"
__author__ = "Data Validation Team"

from .validator import DataValidator
from .config.validation_config import ValidationConfig

__all__ = ['DataValidator', 'ValidationConfig']
