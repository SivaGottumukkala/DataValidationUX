"""
CLI Integration Service
Wraps existing CLI validation scripts for use in FastAPI
"""

import subprocess
import sys
import os
import re
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, List
import pandas as pd
from openpyxl import load_workbook

# Add backend directory to path so we can import CLI scripts
BACKEND_DIR = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BACKEND_DIR))


class CLIIntegration:
    """Wrapper for CLI validation scripts"""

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
        Run Excel single file validation using validate_row_by_row_smart.py

        Args:
            metadata: Optional dict with category, dev_cycle, developer, qa, business_user

        Returns:
            Dict with validation results
        """
        try:
            # Import the CLI module
            import validate_row_by_row_smart as validator

            # Extract metadata
            meta = metadata or {}

            # Run validation with metadata
            validator.validate_smart(
                source_path,
                target_path,
                output_name,
                category=meta.get('category', ''),
                dev_cycle=meta.get('dev_cycle', ''),
                developer=meta.get('developer', ''),
                qa=meta.get('qa', ''),
                business_user=meta.get('business_user', '')
            )

            # Find generated report
            report_path = self._find_latest_report(output_name)

            if not report_path:
                raise Exception("Report file not generated")

            # Skip formula cleaning for large files (performance optimization)
            # PERFORMANCE: Skip formula cleaning - validation reports don't use formulas
            # Formula cleaning was taking 30+ seconds by iterating through every cell
            # Our reports use raw values only, so this step is unnecessary
            file_size = os.path.getsize(report_path)

            # Only clean if file is suspiciously large (might have formulas from template)
            max_size_for_cleaning = 2 * 1024 * 1024  # Only clean if > 2MB

            if file_size > max_size_for_cleaning:
                try:
                    from openpyxl import load_workbook
                    import shutil

                    print(f"Large report detected ({file_size / 1024:.1f}KB), checking for formulas...")

                    # Create backup
                    backup_path = report_path + '.bak'
                    shutil.copy2(report_path, backup_path)

                    try:
                        # Quick check: just load and save to optimize file
                        wb = load_workbook(report_path)

                        # Only clean first 1000 rows per sheet (optimization)
                        for sheet_name in wb.sheetnames:
                            ws = wb[sheet_name]
                            formula_count = 0

                            # Check only first 1000 rows
                            for row in ws.iter_rows(max_row=min(1000, ws.max_row)):
                                for cell in row:
                                    if cell.data_type == 'f':
                                        formula_count += 1
                                        cell.value = cell.value  # Force calculation

                            if formula_count > 0:
                                print(f"  Cleaned {formula_count} formulas in {sheet_name}")

                        # Save optimized workbook
                        wb.save(report_path)
                        wb.close()

                        # Remove backup if successful
                        os.remove(backup_path)
                        print(f"Successfully optimized {report_path}")

                    except Exception as e:
                        print(f"Error cleaning formulas: {e}")
                        # Restore backup
                        if os.path.exists(backup_path):
                            shutil.copy2(backup_path, report_path)
                            os.remove(backup_path)
                        raise

                except Exception as e:
                    print(f"Warning: Could not clean Excel file: {e}")
                    # Continue anyway - original file might still work
            else:
                print(f"Skipping formula cleaning for large file (size: {file_size / 1024 / 1024:.1f}MB)")

            # Parse results from report
            results = self._parse_excel_report(report_path)

            return {
                'success': True,
                'report_path': report_path,
                'results': results,
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
            }

    def run_excel_batch_validation(
        self,
        folder_path: str,
        pattern: Optional[str] = None,
        working_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run Excel batch validation using batch_validate_folder.py

        Returns:
            Dict with batch validation results
        """
        # Change to working directory if specified
        original_dir = os.getcwd()
        if working_dir:
            os.chdir(working_dir)

        try:
            # Build command
            cmd = [
                sys.executable,
                str(self.backend_dir / "batch_validate_folder.py"),
                folder_path,
            ]

            if pattern:
                cmd.extend(["--pattern", pattern])

            # Run in non-interactive mode - we'll handle confirmation programmatically
            # For now, we'll import and call directly

            import batch_validate_folder as batch_validator

            # Find file pairs
            source_patterns = None
            target_patterns = None
            if pattern:
                parts = pattern.split(',')
                if len(parts) >= 2:
                    source_patterns = [parts[0].strip()]
                    target_patterns = [parts[1].strip()]

            pairs = batch_validator.find_file_pairs(
                folder_path,
                source_patterns,
                target_patterns
            )

            if not pairs:
                # Get list of files found for better error message
                all_files = [f.name for f in Path(folder_path).glob('*.xlsx')]
                file_list = ', '.join(all_files[:5]) + ('...' if len(all_files) > 5 else '')

                return {
                    'success': False,
                    'error': f'No file pairs found with pattern "{pattern}". Files must have matching suffixes after the prefix. Example: BOBJ_report.xlsx and PBI_report.xlsx. Found files: {file_list or "none"}',
                    'pairs_detected': 0,
                }

            # Validate each pair
            results = []
            for source_file, target_file, report_name in pairs:
                success, output_file, error = batch_validator.validate_pair(
                    source_file,
                    target_file,
                    report_name,
                    key_columns=None
                )

                results.append({
                    'source': Path(source_file).name,
                    'target': Path(target_file).name,
                    'report_name': report_name,
                    'success': success,
                    'output_file': output_file if success else None,
                    'error': error,
                })

            # Generate index report
            index_file = batch_validator.generate_index_report(
                [{'success': r['success'],
                  'report_name': r['report_name'],
                  'source_file': r['source'],
                  'target_file': r['target'],
                  'output_file': r['output_file'],
                  'error': r['error']} for r in results],
                os.getcwd()
            )

            return {
                'success': True,
                'pairs_detected': len(pairs),
                'results': results,
                'index_report': index_file,
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'pairs_detected': 0,
            }
        finally:
            # Change back to original directory
            if working_dir:
                os.chdir(original_dir)

    def run_pdf_single_validation(
        self,
        source_path: str,
        target_path: str,
        output_name: str,
    ) -> Dict[str, Any]:
        """
        Run PDF single file validation using validate_pdf_reports.py
        """
        try:
            import validate_pdf_reports as pdf_validator

            # Run validation
            report_path = pdf_validator.validate_pdfs(
                source_path,
                target_path,
                output_name
            )

            if not report_path or not os.path.exists(report_path):
                raise Exception("PDF report not generated")

            # Parse results
            results = self._parse_excel_report(report_path)

            return {
                'success': True,
                'report_path': report_path,
                'results': results,
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
            }

    def run_pdf_batch_validation(
        self,
        folder_path: str,
        pattern: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run PDF batch validation using batch_validate_pdf_folder.py
        """
        try:
            import batch_validate_pdf_folder as pdf_batch

            # Find PDF pairs
            source_patterns = None
            target_patterns = None
            if pattern:
                parts = pattern.split(',')
                if len(parts) >= 2:
                    source_patterns = [parts[0].strip()]
                    target_patterns = [parts[1].strip()]

            pairs = pdf_batch.find_pdf_pairs(
                folder_path,
                source_patterns,
                target_patterns
            )

            if not pairs:
                return {
                    'success': False,
                    'error': 'No PDF pairs found',
                    'pairs_detected': 0,
                }

            # Validate each pair
            results = []
            for source_file, target_file, report_name in pairs:
                success, output_file, error = pdf_batch.validate_pdf_pair(
                    source_file,
                    target_file,
                    report_name
                )

                results.append({
                    'source': Path(source_file).name,
                    'target': Path(target_file).name,
                    'report_name': report_name,
                    'success': success,
                    'output_file': output_file if success else None,
                    'error': error,
                })

            # Generate index
            index_file = pdf_batch.generate_index_report(
                [{'success': r['success'],
                  'report_name': r['report_name'],
                  'source_file': r['source'],
                  'target_file': r['target'],
                  'output_file': r['output_file'],
                  'error': r['error']} for r in results],
                os.getcwd()
            )

            return {
                'success': True,
                'pairs_detected': len(pairs),
                'results': results,
                'index_report': index_file,
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'pairs_detected': 0,
            }

    def _find_latest_report(self, output_name: str) -> Optional[str]:
        """Find the latest generated report file"""
        import glob
        from datetime import datetime

        # Look for files matching pattern
        patterns = [
            f"{output_name}_Report.xlsx",
            f"{output_name}_*.xlsx",
        ]

        for pattern in patterns:
            files = glob.glob(pattern)
            if files:
                # Return most recent
                return max(files, key=os.path.getctime)

        return None

    def _parse_excel_report(self, report_path: str) -> Dict[str, Any]:
        """
        Parse validation results from generated Excel report
        Extracts ALL data: rows, columns, defects, etc.
        """
        try:
            wb = load_workbook(report_path, data_only=True)

            results = {
                'sheets_validated': 0,
                'total_rows': 0,
                'identical_rows': 0,
                'different_rows': 0,
                'match_percentage': 0.0,
                'missing_columns': 0,
                'extra_columns': 0,
                'sheet_results': [],
                'defect_summary': None,
            }

            # Try to parse OVERVIEW sheet
            if 'OVERVIEW' in wb.sheetnames:
                ws = wb['OVERVIEW']

                # Get all rows for comprehensive parsing
                all_rows = list(ws.iter_rows(min_row=1, max_row=100, values_only=True))

                # Parse Total Sheets
                for row in all_rows[:20]:
                    if not row or not row[0]:
                        continue
                    row_str = str(row[0]).lower()
                    if 'total sheets' in row_str and len(row) > 1:
                        try:
                            results['sheets_validated'] = int(row[1] or 0)
                        except:
                            pass

                # Parse ROW COMPARISON SUMMARY table
                sheet_data_map = {}  # Store sheet data by name for later enrichment
                in_row_comparison = False
                for idx, row in enumerate(all_rows):
                    if not row or not row[0]:
                        continue

                    row_str = str(row[0])

                    # Check if we're at the row comparison header
                    if 'ROW COMPARISON SUMMARY' in row_str:
                        in_row_comparison = True
                        continue

                    # Check for table header
                    if in_row_comparison and 'Sheet Name' in row_str:
                        continue

                    # Parse data rows
                    if in_row_comparison and row[0] and not str(row[0]).isupper():
                        try:
                            sheet_name = row[0]
                            source_rows = int(row[1] or 0) if len(row) > 1 else 0
                            target_rows = int(row[2] or 0) if len(row) > 2 else 0
                            compared = int(row[3] or 0) if len(row) > 3 else 0
                            identical = int(row[4] or 0) if len(row) > 4 else 0
                            different = int(row[5] or 0) if len(row) > 5 else 0
                            missing = int(row[6] or 0) if len(row) > 6 else 0
                            extra = int(row[7] or 0) if len(row) > 7 else 0

                            # Calculate match percentage FIRST
                            if compared > 0:
                                match_pct = (identical / compared) * 100
                            else:
                                match_pct = 0.0

                            # Add to totals
                            results['total_rows'] += compared
                            results['identical_rows'] += identical
                            results['different_rows'] += different
                            print(f"[Parser] Sheet '{sheet_name}': compared={compared}, identical={identical}, different={different}, match={match_pct:.1f}%")

                            # Store sheet data
                            sheet_data_map[sheet_name] = {
                                'name': sheet_name,
                                'status': 'validated',
                                'source_rows': source_rows,
                                'target_rows': target_rows,
                                'total_rows': compared,
                                'identical_rows': identical,
                                'different_rows': different,
                                'missing_rows': missing,
                                'extra_rows': extra,
                                'match_percentage': match_pct,
                                'missing_columns': [],
                                'extra_columns': [],
                                'source_cols': 0,
                                'target_cols': 0,
                                'exact_match_cols': 0,
                                'warning_match_cols': 0,
                            }
                        except Exception as e:
                            print(f"Error parsing row comparison: {e}")
                            continue

                    # Stop if we hit another section
                    if in_row_comparison and row[0] and str(row[0]).isupper() and 'Sheet Name' not in str(row[0]):
                        break

                # Parse SMART COLUMN MATCHING ANALYSIS table
                in_column_analysis = False
                for idx, row in enumerate(all_rows):
                    if not row or not row[0]:
                        continue

                    row_str = str(row[0])

                    # Check if we're at the column analysis header
                    if 'SMART COLUMN MATCHING' in row_str or 'COLUMN ANALYSIS' in row_str:
                        in_column_analysis = True
                        continue

                    # Check for table header
                    if in_column_analysis and 'Sheet Name' in row_str:
                        continue

                    # Parse column data rows
                    if in_column_analysis and row[0] and not str(row[0]).isupper():
                        try:
                            sheet_name = row[0]
                            if sheet_name in sheet_data_map:
                                # Check if row[1] is numeric to avoid parsing header/text rows
                                if len(row) > 1 and str(row[1]).strip().isdigit():
                                    sheet_data_map[sheet_name]['source_cols'] = int(row[1] or 0)
                                    sheet_data_map[sheet_name]['target_cols'] = int(row[2] or 0) if len(row) > 2 else 0
                                    sheet_data_map[sheet_name]['exact_match_cols'] = int(row[3] or 0) if len(row) > 3 else 0
                                    sheet_data_map[sheet_name]['warning_match_cols'] = int(row[4] or 0) if len(row) > 4 else 0
                                    truly_missing = int(row[5] or 0) if len(row) > 5 else 0
                                    extra_cols = int(row[6] or 0) if len(row) > 6 else 0

                                    results['missing_columns'] += truly_missing
                                    results['extra_columns'] += extra_cols
                        except Exception as e:
                            # Skip rows that can't be parsed (text or notes)
                            continue

                    # Stop if we hit another section
                    if in_column_analysis and row[0] and str(row[0]).isupper() and 'TRULY MISSING' in str(row[0]).upper():
                        break

                # Parse TRULY MISSING COLUMNS section
                in_missing_section = False
                for idx, row in enumerate(all_rows):
                    if not row or not row[0]:
                        continue

                    row_str = str(row[0])

                    # Check if we're at the TRULY MISSING COLUMNS header
                    if 'TRULY MISSING' in row_str.upper():
                        in_missing_section = True
                        continue

                    # Check for table header
                    if in_missing_section and 'Sheet Name' in row_str:
                        continue

                    # Parse missing/extra column data rows
                    if in_missing_section and row[0] and not str(row[0]).isupper():
                        try:
                            sheet_name = row[0]
                            column_name = row[1] if len(row) > 1 else None
                            status = row[2] if len(row) > 2 else None

                            if sheet_name in sheet_data_map and column_name and status:
                                if 'Missing from Target' in str(status):
                                    if 'missing_columns' not in sheet_data_map[sheet_name]:
                                        sheet_data_map[sheet_name]['missing_columns'] = []
                                    sheet_data_map[sheet_name]['missing_columns'].append(str(column_name))
                                    print(f"[Column Parser] Added missing column '{column_name}' to sheet '{sheet_name}'")
                                elif 'Extra in Target' in str(status):
                                    if 'extra_columns' not in sheet_data_map[sheet_name]:
                                        sheet_data_map[sheet_name]['extra_columns'] = []
                                    sheet_data_map[sheet_name]['extra_columns'].append(str(column_name))
                                    print(f"[Column Parser] Added extra column '{column_name}' to sheet '{sheet_name}'")
                        except Exception as e:
                            print(f"Error parsing missing columns: {e}")
                            continue

                    # Stop if we hit DEFECT SUMMARY section
                    if in_missing_section and row[0] and 'DEFECT' in str(row[0]).upper():
                        break

                # Parse DEFECT SUMMARY section (now auto-generated by CLI)
                defect_summary = {}
                in_defect_section = False
                in_root_cause = False
                in_actions = False
                in_template = False
                action_items = []
                mismatch_reasons = []
                defect_template = ""

                for idx, row in enumerate(all_rows):
                    if not row or not row[0]:
                        continue
                    row_str = str(row[0]).strip()

                    # Check for DEFECT SUMMARY section start
                    if 'DEFECT SUMMARY' in row_str.upper() and 'ROOT CAUSE' in row_str.upper():
                        in_defect_section = True
                        continue

                    # Check for READY-TO-USE DEFECT TEMPLATE section
                    if in_defect_section and 'READY-TO-USE' in row_str.upper() and 'DEFECT' in row_str.upper():
                        in_template = True
                        continue

                    # Parse defect template (single merged cell with full text)
                    if in_template and row[0] and len(str(row[0])) > 50:
                        defect_template = str(row[0])
                        break  # Template is the last section

                    # Stop at template or next major section
                    if in_defect_section and not in_template and row_str and len(row_str) > 10 and row_str.isupper():
                        if 'READY' in row_str or 'TEMPLATE' in row_str:
                            in_template = True
                            continue

                    if in_defect_section and row[0]:
                        # Extract key-value pairs
                        if 'primary issue:' in row_str.lower() and len(row) > 1:
                            defect_summary['primary_issue'] = str(row[1] or '')
                        elif 'severity:' in row_str.lower() and len(row) > 1:
                            defect_summary['severity'] = str(row[1] or 'Medium')
                        elif 'impact:' in row_str.lower() and len(row) > 1:
                            defect_summary['impact'] = str(row[1] or '')
                        elif 'affected sheet' in row_str.lower() and len(row) > 1:
                            defect_summary['affected_sheets'] = str(row[1] or '')

                        # Check for Root Cause Analysis section
                        elif 'root cause analysis:' in row_str.lower():
                            in_root_cause = True
                            in_actions = False
                            continue

                        # Check for Recommended Actions section
                        elif 'recommended action' in row_str.lower():
                            in_root_cause = False
                            in_actions = True
                            continue

                        # Parse mismatch reasons (bullet points in Root Cause section)
                        elif in_root_cause and row_str.startswith('•'):
                            mismatch_reasons.append(row_str.lstrip('• '))

                        # Parse action items (numbered list in Actions section)
                        elif in_actions:
                            # Match numbered items (1., 2., etc.) or sub-items (->)
                            if row_str and (row_str[0].isdigit() or row_str.startswith('->') or row_str.startswith('[OK]')):
                                action_items.append(row_str.lstrip('0123456789. ->[OK]'))

                # Only add defect_summary if we found actual data
                if defect_summary and defect_summary.get('primary_issue'):
                    defect_summary['mismatch_reasons'] = mismatch_reasons if mismatch_reasons else []
                    defect_summary['action_items'] = action_items if action_items else []
                    defect_summary['missing_columns'] = []  # Will be populated from sheet results
                    if defect_template:
                        defect_summary['defect_template'] = defect_template
                    results['defect_summary'] = defect_summary

                # Parse sample differences from comparison sheets
                for sheet_name in sheet_data_map.keys():
                    # Look for comparison sheet (usually named Sheet_Cmp)
                    comp_sheet_name = None
                    for ws_name in wb.sheetnames:
                        if sheet_name.replace(' ', '_')[:20] in ws_name and '_Cmp' in ws_name:
                            comp_sheet_name = ws_name
                            break

                    if comp_sheet_name and comp_sheet_name in wb.sheetnames:
                        comp_ws = wb[comp_sheet_name]
                        sample_diffs = []

                        # Find the ROW-BY-ROW DIFFERENCES section
                        in_differences_section = False
                        column_headers = []
                        current_diff = None

                        for row_idx, row in enumerate(comp_ws.iter_rows(min_row=1, max_row=200, values_only=True)):
                            if len(sample_diffs) >= 10:
                                break

                            if not row or not any(row):
                                continue

                            row_str = str(row[0] or '').strip()

                            # Check if we're at ROW-BY-ROW DIFFERENCES section
                            if 'ROW-BY-ROW' in row_str.upper() and 'DIFF' in row_str.upper():
                                in_differences_section = True
                                continue

                            # Parse header row (Row, Type, Col1, Col2, ...)
                            if in_differences_section and not column_headers and row[1] and ('TYPE' in str(row[1]).upper() or 'SOURCE' in str(row[1]).upper()):
                                column_headers = [str(cell) for cell in row[2:] if cell]  # Skip Row# and Type columns
                                continue

                            # Parse data rows (alternating SOURCE/TARGET pairs)
                            if in_differences_section and column_headers and len(row) >= 3:
                                try:
                                    row_num = row[0]
                                    row_type = str(row[1] or '').upper()

                                    if 'SOURCE' in row_type:
                                        # Start new difference record
                                        if current_diff and 'target' in current_diff:
                                            sample_diffs.append(current_diff)
                                        current_diff = {
                                            'row_number': int(row_num) if str(row_num).isdigit() else 0,
                                            'source_vals': list(row[2:]),
                                            'column_headers': column_headers
                                        }
                                    elif 'TARGET' in row_type and current_diff:
                                        # Complete the difference record
                                        current_diff['target_vals'] = list(row[2:])

                                        # Find which columns actually differ
                                        for col_idx, col_name in enumerate(column_headers):
                                            src_val = current_diff['source_vals'][col_idx] if col_idx < len(current_diff['source_vals']) else ''
                                            tgt_val = current_diff['target_vals'][col_idx] if col_idx < len(current_diff['target_vals']) else ''

                                            if str(src_val).strip() != str(tgt_val).strip():
                                                sample_diffs.append({
                                                    'row_number': current_diff['row_number'],
                                                    'column': col_name,
                                                    'source_value': str(src_val)[:100],
                                                    'target_value': str(tgt_val)[:100],
                                                    'difference_type': 'data_diff'
                                                })
                                                if len(sample_diffs) >= 10:
                                                    break

                                        current_diff = None
                                except Exception as e:
                                    print(f"Error parsing difference row: {e}")
                                    continue

                        if sample_diffs:
                            sheet_data_map[sheet_name]['sample_differences'] = sample_diffs

                # Convert sheet_data_map to list
                results['sheet_results'] = list(sheet_data_map.values())

                # Calculate totals for missing/extra rows and column names
                total_missing_rows = 0
                total_extra_rows = 0
                total_missing_col_count = 0
                total_extra_col_count = 0
                all_missing_columns = []
                all_extra_columns = []

                for sheet in results['sheet_results']:
                    total_missing_rows += sheet.get('missing_rows', 0)
                    total_extra_rows += sheet.get('extra_rows', 0)

                    missing_cols = sheet.get('missing_columns', [])
                    extra_cols = sheet.get('extra_columns', [])

                    total_missing_col_count += len(missing_cols)
                    total_extra_col_count += len(extra_cols)

                    all_missing_columns.extend(missing_cols)
                    all_extra_columns.extend(extra_cols)

                # Add totals to results
                results['total_missing_rows'] = total_missing_rows
                results['total_extra_rows'] = total_extra_rows
                results['total_missing_columns'] = total_missing_col_count
                results['total_extra_columns'] = total_extra_col_count
                results['all_missing_column_names'] = all_missing_columns
                results['all_extra_column_names'] = all_extra_columns

                # Calculate overall match percentage
                if results['total_rows'] > 0:
                    results['match_percentage'] = (results['identical_rows'] / results['total_rows']) * 100
                else:
                    results['match_percentage'] = 0.0

            wb.close()

            return results

        except Exception as e:
            print(f"Error parsing Excel report: {e}")
            return {
                'sheets_validated': 0,
                'total_rows': 0,
                'identical_rows': 0,
                'different_rows': 0,
                'match_percentage': 0.0,
                'sheet_results': [],
            }
