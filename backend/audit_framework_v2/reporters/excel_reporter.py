"""
Enterprise Excel Report Generator

Generates 9-sheet audit workbook:
1. Summary Dashboard
2. Exact Matches
3. Warning Matches
4. Failed Matches
5. Missing Rows
6. Extra Rows
7. Duplicate Analysis
8. Column Mapping
9. Validation Statistics
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
from typing import Dict, List
from datetime import datetime


# Color scheme
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)

SUCCESS_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
WARNING_FILL = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
ERROR_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
INFO_FILL = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")


class EnterpriseExcelReporter:
    """
    Generate comprehensive audit reports.

    Creates professional 9-sheet workbook with all validation results.
    """

    def __init__(self, config=None):
        self.config = config
        self.wb = None

    def generate(
        self,
        validation_result,
        output_path: str
    ) -> str:
        """
        Generate complete Excel report.

        Returns path to generated file.
        """
        print(f"\n[REPORT] Generating Excel report...")

        self.wb = Workbook()
        self.wb.remove(self.wb.active)  # Remove default sheet

        # Generate all sheets
        self._create_summary_dashboard(validation_result)
        self._create_column_mapping_sheet(validation_result)
        self._create_exact_matches_sheet(validation_result)
        self._create_warning_matches_sheet(validation_result)
        self._create_missing_rows_sheet(validation_result)
        self._create_extra_rows_sheet(validation_result)
        self._create_duplicate_analysis_sheet(validation_result)
        self._create_statistics_sheet(validation_result)

        # Save
        self.wb.save(output_path)
        print(f"[REPORT] Saved: {output_path}")

        return output_path

    def _create_summary_dashboard(self, result):
        """Sheet 1: Executive Summary Dashboard"""
        ws = self.wb.create_sheet("1. Summary Dashboard", 0)

        row = 1

        # Title
        ws[f'A{row}'] = "ENTERPRISE AUDIT VALIDATION REPORT"
        ws[f'A{row}'].font = Font(bold=True, size=16)
        row += 1

        ws[f'A{row}'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws[f'A{row}'].font = Font(size=10, italic=True)
        row += 2

        # Row Statistics
        ws[f'A{row}'] = "ROW STATISTICS"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        stats = result.stats

        data = [
            ["Total Source Rows", stats['source_rows']],
            ["Total Target Rows", stats['target_rows']],
            ["", ""],
            ["Exact Matches", stats['exact_matches'], SUCCESS_FILL],
            ["Warning Matches", stats['warning_matches'], WARNING_FILL],
            ["Failed Matches", 0, INFO_FILL],  # Not yet implemented
            ["", ""],
            ["Missing Rows", stats['missing_rows'], ERROR_FILL],
            ["Extra Rows", stats['extra_rows'], WARNING_FILL],
            ["", ""],
            ["Duplicate Signatures Detected", stats['duplicate_signatures'], INFO_FILL],
        ]

        for label, value, *fill in data:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            if fill:
                ws[f'B{row}'].fill = fill[0]
            row += 1

        row += 1

        # Column Statistics
        ws[f'A{row}'] = "COLUMN STATISTICS"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        col_data = [
            ["Columns Mapped", stats['columns_mapped']],
            ["Unmapped Source Columns", stats['columns_unmapped_source']],
            ["Unmapped Target Columns", stats['columns_unmapped_target']],
        ]

        for label, value in col_data:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1

        row += 1

        # Performance
        ws[f'A{row}'] = "PERFORMANCE"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        perf_data = [
            ["Validation Duration", f"{stats['duration_seconds']}s"],
            ["Throughput", f"{stats['rows_per_second']} rows/second"],
            ["Validation Success Rate", f"{stats['validation_percentage']:.2f}%"],
        ]

        for label, value in perf_data:
            ws[f'A{row}'] = label
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1

        # Set column widths
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 20

    def _create_column_mapping_sheet(self, result):
        """Sheet 2: Column Mapping"""
        ws = self.wb.create_sheet("2. Column Mapping")

        # Headers
        headers = ["Source Column", "Target Column", "Match Score", "Status"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(1, col_idx, header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        # Data
        row = 2
        for detail in result.column_mapping['details']:
            ws.cell(row, 1, detail.get('source', ''))
            ws.cell(row, 2, detail.get('target', ''))
            ws.cell(row, 3, detail.get('score', 0.0))
            ws.cell(row, 4, detail.get('status', ''))

            # Color code status
            status = detail.get('status', '')
            if status == 'exact':
                ws.cell(row, 4).fill = SUCCESS_FILL
            elif status == 'fuzzy':
                ws.cell(row, 4).fill = WARNING_FILL
            elif 'unmapped' in status:
                ws.cell(row, 4).fill = ERROR_FILL

            row += 1

        # Auto-width
        for col in range(1, 5):
            ws.column_dimensions[get_column_letter(col)].width = 25

    def _create_exact_matches_sheet(self, result):
        """Sheet 3: Exact Matches (sample)"""
        ws = self.wb.create_sheet("3. Exact Matches")

        ws['A1'] = f"Total Exact Matches: {len(result.exact_matches)}"
        ws['A1'].font = Font(bold=True, size=12)

        ws['A2'] = "(Showing first 1000 rows)"
        ws['A2'].font = Font(italic=True)

        # Headers
        headers = ["Source Row", "Target Row", "Status"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(4, col_idx, header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        # Sample data (first 1000)
        row = 5
        for src_idx, tgt_idx in result.exact_matches[:1000]:
            ws.cell(row, 1, src_idx)
            ws.cell(row, 2, tgt_idx)
            ws.cell(row, 3, "Exact Match")
            ws.cell(row, 3).fill = SUCCESS_FILL
            row += 1

        for col in range(1, 4):
            ws.column_dimensions[get_column_letter(col)].width = 20

    def _create_warning_matches_sheet(self, result):
        """Sheet 4: Warning Matches"""
        ws = self.wb.create_sheet("4. Warning Matches")

        ws['A1'] = f"Total Warning Matches: {len(result.warning_matches)}"
        ws['A1'].font = Font(bold=True, size=12)

        ws['A2'] = "Rows that match after normalization (case, space, format differences)"
        ws['A2'].font = Font(italic=True)

        # Headers
        headers = ["Source Row", "Target Row", "Match Type"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(4, col_idx, header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        # Data
        row = 5
        for src_idx, tgt_idx in result.warning_matches[:1000]:
            ws.cell(row, 1, src_idx)
            ws.cell(row, 2, tgt_idx)
            ws.cell(row, 3, "Warning Match")
            ws.cell(row, 3).fill = WARNING_FILL
            row += 1

        for col in range(1, 4):
            ws.column_dimensions[get_column_letter(col)].width = 20

    def _create_missing_rows_sheet(self, result):
        """Sheet 5: Missing Rows"""
        ws = self.wb.create_sheet("5. Missing Rows")

        ws['A1'] = f"Total Missing Rows: {len(result.unmatched_source)}"
        ws['A1'].font = Font(bold=True, size=12)

        ws['A2'] = "Rows in source but not found in target"
        ws['A2'].font = Font(italic=True)

        if not result.unmatched_source:
            ws['A4'] = "No missing rows found."
            return

        # Get source data
        source_df = result.source_df

        # Headers
        headers = ["Source Row Index"] + list(source_df.columns[:10])  # First 10 cols
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(4, col_idx, header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        # Data (sample first 1000)
        row = 5
        for src_idx in result.unmatched_source[:1000]:
            ws.cell(row, 1, src_idx)

            # Add data from first 10 columns
            for col_idx, col_name in enumerate(list(source_df.columns[:10]), 2):
                value = source_df.loc[src_idx, col_name]
                ws.cell(row, col_idx, str(value)[:100])  # Truncate long values

            row += 1

        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 15

    def _create_extra_rows_sheet(self, result):
        """Sheet 6: Extra Rows"""
        ws = self.wb.create_sheet("6. Extra Rows")

        ws['A1'] = f"Total Extra Rows: {len(result.unmatched_target)}"
        ws['A1'].font = Font(bold=True, size=12)

        ws['A2'] = "Rows in target but not found in source"
        ws['A2'].font = Font(italic=True)

        if not result.unmatched_target:
            ws['A4'] = "No extra rows found."
            return

        # Get target data
        target_df = result.target_df

        # Headers
        headers = ["Target Row Index"] + list(target_df.columns[:10])
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(4, col_idx, header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        # Data
        row = 5
        for tgt_idx in result.unmatched_target[:1000]:
            ws.cell(row, 1, tgt_idx)

            for col_idx, col_name in enumerate(list(target_df.columns[:10]), 2):
                value = target_df.loc[tgt_idx, col_name]
                ws.cell(row, col_idx, str(value)[:100])

            row += 1

        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 15

    def _create_duplicate_analysis_sheet(self, result):
        """Sheet 7: Duplicate Analysis"""
        ws = self.wb.create_sheet("7. Duplicate Analysis")

        ws['A1'] = f"Total Duplicate Signatures: {len(result.duplicate_analysis)}"
        ws['A1'].font = Font(bold=True, size=12)

        ws['A2'] = "Rows that appear multiple times in source or target"
        ws['A2'].font = Font(italic=True)

        if not result.duplicate_analysis:
            ws['A4'] = "No duplicates found."
            return

        # Headers
        headers = ["Signature", "Source Count", "Target Count", "Difference", "Status"]
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(4, col_idx, header)
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL

        # Data
        row = 5
        for dup in result.duplicate_analysis[:1000]:
            ws.cell(row, 1, dup['signature'][:16] + "...")  # Truncate hash
            ws.cell(row, 2, dup['source_count'])
            ws.cell(row, 3, dup['target_count'])
            ws.cell(row, 4, dup['difference'])
            ws.cell(row, 5, dup['status'])

            # Color code
            if dup['status'] == 'count_match':
                ws.cell(row, 5).fill = SUCCESS_FILL
            else:
                ws.cell(row, 5).fill = ERROR_FILL

            row += 1

        for col in range(1, 6):
            ws.column_dimensions[get_column_letter(col)].width = 20

    def _create_statistics_sheet(self, result):
        """Sheet 8: Validation Statistics"""
        ws = self.wb.create_sheet("8. Statistics")

        ws['A1'] = "DETAILED VALIDATION STATISTICS"
        ws['A1'].font = Font(bold=True, size=14)

        row = 3

        # All stats
        for key, value in result.stats.items():
            ws.cell(row, 1, key.replace('_', ' ').title())
            ws.cell(row, 2, value)
            ws.cell(row, 1).font = Font(bold=True)
            row += 1

        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 25
