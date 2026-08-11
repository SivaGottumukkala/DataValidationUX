"""
CPKC Automation Framework
End-to-end validation automation for BOBJ to Power BI migration
"""

__version__ = "1.0.0"
__author__ = "CPKC Migration Team"

from .metadata_registry import MetadataRegistry
from .orchestrator import AutomationOrchestrator
from .coverage_tracker import CoverageTracker

__all__ = [
    'MetadataRegistry',
    'AutomationOrchestrator',
    'CoverageTracker',
]
