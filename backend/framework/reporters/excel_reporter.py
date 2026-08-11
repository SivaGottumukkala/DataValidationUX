"""
Excel Reporter - Generates validation reports in Excel format.

Compatible with existing UI expectations.
"""

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

from ..validator import ValidationResult


# Style constants
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
GREEN_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
RED_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
ORANGE_FILL = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")


class ExcelReporter:
    """
    Generate Excel validation reports.

    Creates reports with:
    - Source sheet
    - Target sheet
    - Comparison sheet (with highlighting)
    - Overview sheet (summary statistics)
    """

    def __init__(self):
        self.wb = None

    def generate(
        self,
        result: ValidationResult,
        output_path: str,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        sheet_name: str = "Sheet1"
    ) -> str:
        """
        Generate Excel report from validation result.

        Args:
            result: ValidationResult object
            output_path: Path to save Excel file
            source_df: Source dataframe
            target_df: Target dataframe
            sheet_name: Name of sheet being validated

        Returns:
            Path to generated file
        """
        self.wb = Workbook()
        self.wb.remove(self.wb.active)  # Remove default sheet

        # Generate sheets
        base_name = self._get_base_name(sheet_name)

        self._create_source_sheet(source_df, f"{base_name}_Src")
        self._create_target_sheet(target_df, f"{base_name}_Tgt")
        self._create_comparison_sheet(
            result, source_df, target_df, f"{base_name}_Cmp"
        )

        # Save workbook
        self.wb.save(output_path)
        return output_path

    def _get_base_name(self, sheet_name: str, max_length: int = 20) -> str:
        """Get shortened base name for sheet"""
        if len(sheet_name) <= max_length:
            return sheet_name
        return sheet_name[:max_length]

    def _create_source_sheet(self, df: pd.DataFrame, sheet_name: str):
        """Create source data sheet"""
        ws = self.wb.create_sheet(sheet_name)

        # Title
        ws.append([f"SOURCE: {sheet_name}"])
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(df.columns), 1))
        title_cell = ws.cell(1, 1)
        title_cell.font = Font(bold=True, size=14)
        title_cell.alignment = Alignment(horizontal="center")
        ws.append([])

        # Headers
        headers = list(df.columns)
        ws.append(headers)
        header_row = ws.max_row
        for cell in ws[header_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Data
        for row in df.values:
            safe_row = [self._safe_value(v) for v in row]
            ws.append(safe_row)

        # Set column widths
        for col_idx in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 15

    def _create_target_sheet(self, df: pd.DataFrame, sheet_name: str):
        """Create target data sheet"""
        ws = self.wb.create_sheet(sheet_name)

        # Title
        ws.append([f"TARGET: {sheet_name}"])
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(len(df.columns), 1))
        title_cell = ws.cell(1, 1)
        title_cell.font = Font(bold=True, size=14)
        title_cell.alignment = Alignment(horizontal="center")
        ws.append([])

        # Headers
        headers = list(df.columns)
        ws.append(headers)
        header_row = ws.max_row
        for cell in ws[header_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Data
        for row in df.values:
            safe_row = [self._safe_value(v) for v in row]
            ws.append(safe_row)

        # Set column widths
        for col_idx in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 15

    def _create_comparison_sheet(
        self,
        result: ValidationResult,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        sheet_name: str
    ):
        """Create comparison sheet with differences highlighted"""
        ws = self.wb.create_sheet(sheet_name)

        # Title
        ws.append([f"COMPARISON: {sheet_name}"])
        ws.append([])

        # Summary metrics
        ws.append(["Metric", "Count", "Explanation"])
        ws.append(["Source Rows", len(source_df), "Total rows in source file"])
        ws.append(["Target Rows", len(target_df), "Total rows in target file"])
        ws.append(["Compared Rows", result.summary['source_rows'], "Rows compared"])
        ws.append([])

        ws.append(["Identical", result.summary['identical_rows'], "Rows with ALL data exactly the same"])
        ws.cell(ws.max_row, 1).fill = GREEN_FILL

        ws.append(["Different Data", result.summary['rows_with_differences'], "Rows with SOME columns different"])
        ws.cell(ws.max_row, 1).fill = YELLOW_FILL

        ws.append(["Missing", result.summary['unmatched_source'], "Extra rows in source (not in target)"])
        ws.cell(ws.max_row, 1).fill = RED_FILL

        ws.append(["Extra", result.summary['unmatched_target'], "Extra rows in target (not in source)"])
        ws.cell(ws.max_row, 1).fill = GREEN_FILL

        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 50
        ws.append([])

        # Schema comparison
        ws.append(["COLUMN MATCHING ANALYSIS"])
        ws.cell(ws.max_row, 1).font = Font(bold=True, size=12)
        ws.append([])

        schema = result.schema_comparison

        ws.append(["Exact Matches", len(schema['exact_matches']), "Columns with identical names"])
        ws.cell(ws.max_row, 1).fill = GREEN_FILL

        if schema['case_mismatch']:
            ws.append(["Matched with WARNINGS", len(schema['case_mismatch']), "Column NAMES differ (case/space) BUT row DATA is compared correctly"])
            ws.cell(ws.max_row, 1).fill = ORANGE_FILL

            for src, tgt in schema['case_mismatch']:
                ws.append([f"  '{src}' vs '{tgt}'", "Case/spacing difference", "[OK] Values in these columns ARE matched"])
                ws.cell(ws.max_row, 2).fill = YELLOW_FILL

        if schema['missing_from_target']:
            ws.append(["Truly MISSING from Target", len(schema['missing_from_target']), "Columns not found in target"])
            ws.cell(ws.max_row, 1).fill = RED_FILL
            for col in schema['missing_from_target']:
                ws.append([f"  {col}", "", ""])

        if schema['extra_in_target']:
            ws.append(["Extra in Target", len(schema['extra_in_target']), "Columns only in target"])
            ws.cell(ws.max_row, 1).fill = GREEN_FILL
            for col in schema['extra_in_target']:
                ws.append([f"  {col}", "", ""])

        ws.append([])

        # Row-by-row differences
        if result.summary['rows_with_differences'] > 0:
            self._add_row_differences(ws, result, source_df, target_df)

    def _add_row_differences(
        self,
        ws,
        result: ValidationResult,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame
    ):
        """Add row-by-row difference details to comparison sheet"""

        ws.append(["ROW-BY-ROW DATA MISMATCHES (Yellow = Different Value)"])
        ws.merge_cells(start_row=ws.max_row, start_column=1, end_row=ws.max_row, end_column=5)
        ws.cell(ws.max_row, 1).font = Font(bold=True, size=12, color="FF0000")
        ws.append([])

        # Get columns to display
        compare_cols = list(source_df.columns)
        headers = ["Row #", "Type"] + compare_cols
        ws.append(headers)
        header_row = ws.max_row
        for cell in ws[header_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Limit to first 500 differences for performance
        max_diffs = 500
        comparison_results = [
            r for r in result.comparison_results
            if not r['is_identical']
        ][:max_diffs]

        if len(result.comparison_results) > max_diffs:
            ws.append([f"Showing first {max_diffs} of {len(result.comparison_results)} differences (for performance)"])
            ws.merge_cells(start_row=ws.max_row, start_column=1, end_row=ws.max_row, end_column=5)
            ws.cell(ws.max_row, 1).font = Font(italic=True, color="FF0000")
            ws.append([])

        # Collect cells to highlight
        cells_to_highlight = []

        # Get column mapping
        column_mapping = result.schema_comparison['column_mapping']

        for comparison in comparison_results:
            src_idx = comparison['source_index']
            tgt_idx = comparison['target_index']
            differences = comparison['differences']

            # SOURCE row
            src_values = [f"Src:{src_idx}", "SOURCE"]
            src_row_data = source_df.iloc[src_idx]
            for col in compare_cols:
                src_values.append(self._safe_value(src_row_data.get(col, "")))
            ws.append(src_values)
            src_row = ws.max_row

            # Mark different cells
            for diff in differences:
                col_name = diff['column']
                if col_name in compare_cols:
                    col_idx = compare_cols.index(col_name) + 3  # +3 for Row#, Type
                    cells_to_highlight.append((src_row, col_idx))

            # TARGET row
            tgt_values = [f"Tgt:{tgt_idx}", "TARGET"]
            tgt_row_data = target_df.iloc[tgt_idx]
            for col in compare_cols:
                tgt_col = column_mapping.get(col, col)
                if tgt_col in tgt_row_data.index:
                    tgt_values.append(self._safe_value(tgt_row_data[tgt_col]))
                else:
                    tgt_values.append("COLUMN MISSING")
            ws.append(tgt_values)
            tgt_row = ws.max_row

            # Mark different cells
            for diff in differences:
                col_name = diff['column']
                if col_name in compare_cols:
                    col_idx = compare_cols.index(col_name) + 3
                    cells_to_highlight.append((tgt_row, col_idx))

            ws.append([])  # Blank row between pairs

        # Apply highlighting in batch
        for row_num, col_num in cells_to_highlight:
            cell = ws.cell(row_num, col_num)
            cell.fill = YELLOW_FILL
            cell.font = Font(bold=True)

        # Set column widths
        for col_idx in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 15

    def _safe_value(self, val) -> Any:
        """Convert value to Excel-safe format"""
        if pd.isna(val):
            return ""
        elif isinstance(val, (int, float)):
            if pd.isna(val):
                return ""
            return val
        elif isinstance(val, (pd.Timestamp, datetime)):
            return val.strftime("%Y-%m-%d %H:%M:%S")
        else:
            str_val = str(val)
            # Prevent Excel from treating strings as formulas
            if str_val and str_val[0] in ('=', '+', '-', '@'):
                return "'" + str_val
            return str_val


class MultiSheetExcelReporter(ExcelReporter):
    """
    Extended reporter for multi-sheet Excel validation.

    Validates multiple sheets and creates comprehensive report.
    """

    def generate_multi_sheet(
        self,
        source_path: str,
        target_path: str,
        output_path: str,
        config = None
    ) -> Dict:
        """
        Validate all sheets in Excel files and generate report.

        Args:
            source_path: Path to source Excel file
            target_path: Path to target Excel file
            output_path: Path to save report
            config: ValidationConfig (optional)

        Returns:
            Summary dict with results for all sheets
        """
        from ..validator import DataValidator
        from ..config.validation_config import ValidationConfig

        if config is None:
            config = ValidationConfig.default()

        # Load all sheets
        source_xl = pd.ExcelFile(source_path)
        target_xl = pd.ExcelFile(target_path)

        # Find common sheets
        source_sheets = set(source_xl.sheet_names)
        target_sheets = set(target_xl.sheet_names)
        common_sheets = source_sheets & target_sheets

        if not common_sheets:
            raise ValueError("No common sheets found between source and target files")

        # Create workbook
        self.wb = Workbook()
        self.wb.remove(self.wb.active)

        # Validate each sheet
        sheet_results = []

        for sheet_name in sorted(common_sheets):
            print(f"\n[{sheet_name}] Validating...")

            # Use smart loader to auto-detect header row
            from ..adapters.excel_loader import load_excel_sheet
            source_df = load_excel_sheet(source_path, sheet_name, auto_detect_header=True)
            target_df = load_excel_sheet(target_path, sheet_name, auto_detect_header=True)

            # Remove empty rows (already done by smart loader, but keep for safety)
            source_df = source_df.dropna(how='all').reset_index(drop=True)
            target_df = target_df.dropna(how='all').reset_index(drop=True)

            # Validate
            validator = DataValidator(source_df, target_df, config=config)
            result = validator.validate()

            # Add to report
            base_name = self._get_base_name(sheet_name)
            self._create_source_sheet(source_df, f"{base_name}_Src")
            self._create_target_sheet(target_df, f"{base_name}_Tgt")
            self._create_comparison_sheet(result, source_df, target_df, f"{base_name}_Cmp")

            sheet_results.append({
                'sheet_name': sheet_name,
                'summary': result.summary,
                'is_identical': result.is_identical
            })

        # Create overview sheet
        self._create_overview_sheet(sheet_results)

        # Save
        self.wb.save(output_path)

        # Return summary
        return {
            'status': 'success',
            'total_sheets': len(common_sheets),
            'sheets': sheet_results,
            'output_file': output_path
        }

    def _create_overview_sheet(self, sheet_results: List[Dict]):
        """Create overview summary sheet"""
        ws = self.wb.create_sheet("Overview", 0)  # Insert at beginning

        # Title
        ws.append(["VALIDATION OVERVIEW"])
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=6)
        title_cell = ws.cell(1, 1)
        title_cell.font = Font(bold=True, size=16)
        title_cell.alignment = Alignment(horizontal="center")
        ws.append([])

        # Summary
        ws.append([f"Total Sheets Validated: {len(sheet_results)}"])
        ws.append([f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"])
        ws.append([])

        # Headers
        headers = ["Sheet Name", "Source Rows", "Target Rows", "Identical", "Different", "Status"]
        ws.append(headers)
        header_row = ws.max_row
        for cell in ws[header_row]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Sheet summaries
        for result in sheet_results:
            summary = result['summary']
            status = "MATCH" if result['is_identical'] else "DIFF"

            ws.append([
                result['sheet_name'],
                summary['source_rows'],
                summary['target_rows'],
                summary['identical_rows'],
                summary['rows_with_differences'],
                status
            ])

            # Color code status
            status_cell = ws.cell(ws.max_row, 6)
            if result['is_identical']:
                status_cell.fill = GREEN_FILL
                status_cell.font = Font(bold=True, color="006100")
            else:
                status_cell.fill = YELLOW_FILL
                status_cell.font = Font(bold=True, color="9C5700")

        # Set column widths
        ws.column_dimensions['A'].width = 30
        for col in ['B', 'C', 'D', 'E', 'F']:
            ws.column_dimensions[col].width = 15
