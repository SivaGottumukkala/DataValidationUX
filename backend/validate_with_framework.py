"""
Framework-based validator - Drop-in replacement for validate_row_by_row_smart.py

Uses the new modular framework while maintaining API compatibility.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime

from framework import DataValidator, ValidationConfig
from framework.config.validation_config import MatchingStrategy, NullHandlingMode
from framework.reporters.excel_reporter import MultiSheetExcelReporter


def validate_excel_framework(
    source_file: str,
    target_file: str,
    output_name: str = None,
    category: str = "",
    dev_cycle: str = "",
    developer: str = "",
    qa: str = "",
    business_user: str = ""
) -> dict:
    """
    Validate Excel files using framework.

    Drop-in replacement for validate_smart() function.

    Args:
        source_file: Path to source Excel file
        target_file: Path to target Excel file
        output_name: Base name for output file (optional)
        category: Category/type of validation (optional)
        dev_cycle: Development cycle/sprint (optional)
        developer: Developer name (optional)
        qa: QA tester name (optional)
        business_user: Business user name (optional)

    Returns:
        dict with validation results compatible with existing API
    """

    # Generate output filename
    if output_name is None:
        output_name = Path(source_file).stem

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_name = f"{output_name}_{timestamp}.xlsx"

    # Determine output directory
    output_dir = Path(source_file).parent
    output_path = str(output_dir / report_name)

    print("\n" + "="*100)
    print("FRAMEWORK-BASED VALIDATION")
    print("="*100)
    print(f"\nSource: {Path(source_file).name}")
    print(f"Target: {Path(target_file).name}")
    print(f"Report: {report_name}")
    print()

    # Configure framework
    config = ValidationConfig(
        matching=ValidationConfig.default().matching,
        normalization=ValidationConfig.default().normalization
    )

    # Use EXACT matching for performance (hash-based, very fast)
    # The ExactMatcher still handles reordering and normalizes 45 = 45.0
    config.matching.strategy = MatchingStrategy.EXACT
    config.matching.fuzzy_threshold = 0.70  # Not used for EXACT, but kept for future

    # Strict null handling (blank ≠ 0)
    config.normalization.null_handling = NullHandlingMode.STRICT

    # Numeric normalization (45 = 45.0)
    config.normalization.numeric_as_float = True

    try:
        # Use multi-sheet reporter
        reporter = MultiSheetExcelReporter()
        result = reporter.generate_multi_sheet(
            source_file,
            target_file,
            output_path,
            config=config
        )

        # Print summary
        print("\n" + "="*100)
        print("VALIDATION COMPLETE")
        print("="*100)
        print(f"\nValidated {result['total_sheets']} sheet(s)")
        print(f"Report saved: {output_path}")
        print()

        for sheet in result['sheets']:
            summary = sheet['summary']
            status = "[OK]" if sheet['is_identical'] else "[DIFF]"
            print(f"{status} {sheet['sheet_name']}: {summary['identical_rows']}/{summary['source_rows']} identical")

        print()

        # Return in format compatible with existing API
        return {
            'success': True,
            'report_path': output_path,
            'report_name': report_name,
            'sheets': result['sheets'],
            'total_sheets': result['total_sheets']
        }

    except Exception as e:
        import traceback
        print(f"\n[ERROR] Validation failed: {e}")
        traceback.print_exc()

        return {
            'success': False,
            'error': str(e),
            'report_path': None
        }


def validate_single_sheet_framework(
    source_df: pd.DataFrame,
    target_df: pd.DataFrame,
    output_path: str,
    sheet_name: str = "Data"
) -> dict:
    """
    Validate single sheet/dataframe using framework.

    Args:
        source_df: Source dataframe
        target_df: Target dataframe
        output_path: Path to save report
        sheet_name: Name of sheet

    Returns:
        dict with validation results
    """

    # Configure framework
    config = ValidationConfig(
        matching=ValidationConfig.default().matching,
        normalization=ValidationConfig.default().normalization
    )

    config.matching.strategy = MatchingStrategy.FUZZY
    config.matching.fuzzy_threshold = 0.70
    config.normalization.null_handling = NullHandlingMode.STRICT
    config.normalization.numeric_as_float = True

    # Validate
    validator = DataValidator(source_df, target_df, config=config)
    result = validator.validate()

    # Generate Excel report
    from framework.reporters.excel_reporter import ExcelReporter
    reporter = ExcelReporter()
    reporter.generate(result, output_path, source_df, target_df, sheet_name)

    return {
        'success': True,
        'summary': result.summary,
        'is_identical': result.is_identical,
        'patterns': result.patterns,
        'report_path': output_path
    }


# Backwards compatibility - can still call as module
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python validate_with_framework.py <source.xlsx> <target.xlsx>")
        sys.exit(1)

    source = sys.argv[1]
    target = sys.argv[2]

    result = validate_excel_framework(source, target)

    if result['success']:
        print(f"\n[OK] Validation complete: {result['report_name']}")
        sys.exit(0)
    else:
        print(f"\n[ERROR] Validation failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)
