"""
Enterprise Audit Validation Platform v2.0

Multi-stage hash-based validation for 1M+ records.

Architecture:
- O(n) complexity through hash-based matching
- Multi-signature strategy (raw, normalized, business key)
- Chunked processing for memory efficiency
- Partition-ready for parallel execution
"""

__version__ = "2.0.0"

from .validator import EnterpriseValidator
from .config import ValidationConfig

__all__ = ['EnterpriseValidator', 'ValidationConfig']
