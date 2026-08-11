"""
CLI Integration Service - Framework Version

Uses the new validation framework instead of legacy scripts.
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional

# Add backend directory to path
BACKEND_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BACKEND_DIR))


class CLIIntegrationFramework:
    """Wrapper for framework-based validation"""

    def __init__(self):
        self.backend_dir = BACKEND_DIR

    def run_excel_single_validation(
        self,
        source_path: str,
        target_path: str,
        output_name: str,
        key_column: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Run Excel validation using the new framework

        Args:
            source_path: Path to source Excel file
            target_path: Path to target Excel file
            output_name: Base name for output file
            key_column: Optional key column (not used yet, for future)
            metadata: Optional dict with category, dev_cycle, developer, qa, business_user

        Returns:
            Dict with validation results
        """
        try:
            # Import framework validator
            from validate_with_framework import validate_excel_framework

            # Extract metadata (for future use in reports)
            meta = metadata or {}

            # Run validation using framework
            result = validate_excel_framework(
                source_path,
                target_path,
                output_name,
                category=meta.get('category', ''),
                dev_cycle=meta.get('dev_cycle', ''),
                developer=meta.get('developer', ''),
                qa=meta.get('qa', ''),
                business_user=meta.get('business_user', '')
            )

            if not result['success']:
                raise Exception(result.get('error', 'Validation failed'))

            # Convert framework result to EXACT legacy format for API compatibility
            # Must match structure from _parse_excel_report in cli_integration.py

            total_compared = sum(s['summary']['source_rows'] for s in result['sheets'])
            total_identical = sum(s['summary']['identical_rows'] for s in result['sheets'])
            total_different = total_compared - total_identical

            # Convert each sheet to legacy format
            sheet_results = []
            for sheet in result['sheets']:
                summary = sheet['summary']
                compared = summary['source_rows']
                identical = summary['identical_rows']
                different = compared - identical

                sheet_results.append({
                    'name': sheet['sheet_name'],
                    'status': 'validated',
                    'source_rows': summary['source_rows'],
                    'target_rows': summary['target_rows'],
                    'total_rows': compared,
                    'identical_rows': identical,
                    'different_rows': different,
                    'missing_rows': summary['unmatched_source'],
                    'extra_rows': summary['unmatched_target'],
                    'match_percentage': (identical / compared * 100) if compared > 0 else 0.0,
                    'missing_columns': summary.get('missing_columns', []),
                    'extra_columns': summary.get('extra_columns', []),
                    'source_cols': summary.get('source_cols', 0),
                    'target_cols': summary.get('target_cols', 0),
                    'exact_match_cols': summary.get('exact_match_cols', 0),
                    'warning_match_cols': summary.get('warning_match_cols', 0),
                })

            results = {
                'sheets_validated': result['total_sheets'],
                'total_rows': total_compared,
                'identical_rows': total_identical,
                'different_rows': total_different,
                'match_percentage': (total_identical / total_compared * 100) if total_compared > 0 else 0.0,
                'missing_columns': 0,
                'extra_columns': 0,
                'sheet_results': sheet_results,
                'defect_summary': None,
            }

            # Return in legacy API format
            print(f"\n[DEBUG] Framework returning {len(sheet_results)} sheets")
            for s in sheet_results[:2]:
                print(f"[DEBUG] Sheet: {s['name']}, src_rows: {s['source_rows']}, src_cols: {s['source_cols']}, tgt_cols: {s['target_cols']}, exact: {s['exact_match_cols']}")

            return {
                'success': True,
                'report_path': result['report_path'],
                'results': results,
            }

        except Exception as e:
            import traceback
            print(f"[ERROR] Framework validation failed: {e}")
            traceback.print_exc()
            raise

    def _find_latest_report(self, output_name: str) -> Optional[str]:
        """
        Find the most recently generated report file

        Args:
            output_name: Base name of the report

        Returns:
            Path to report file or None
        """
        # Search in temp_uploads directory
        temp_uploads = self.backend_dir / "temp_uploads"

        if not temp_uploads.exists():
            return None

        # Find all matching report files
        pattern = f"{output_name}_*.xlsx"
        matching_files = list(temp_uploads.rglob(pattern))

        if not matching_files:
            return None

        # Return the most recent file
        latest_file = max(matching_files, key=lambda p: p.stat().st_mtime)
        return str(latest_file)
