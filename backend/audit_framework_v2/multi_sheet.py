"""
Multi-Sheet Workbook Validation

Validates all sheets in Excel workbooks automatically
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

from .validator import EnterpriseValidator, ValidationResult
from .config import ValidationConfig


@dataclass
class SheetValidationResult:
    """Result for single sheet validation"""
    sheet_name: str
    result: ValidationResult
    error: Optional[str] = None


class MultiSheetValidator:
    """
    Validate multiple sheets in Excel workbooks

    Usage:
        validator = MultiSheetValidator(
            source_path='source.xlsx',
            target_path='target.xlsx'
        )

        results = validator.validate_all_sheets()

        for sheet_result in results:
            print(f"{sheet_result.sheet_name}: {sheet_result.result.stats['validation_percentage']}%")
    """

    def __init__(
        self,
        source_path: str,
        target_path: str,
        config: ValidationConfig = None,
        sheet_filter: Optional[List[str]] = None,
        skip_sheets: Optional[List[str]] = None
    ):
        """
        Initialize multi-sheet validator

        Args:
            source_path: Path to source Excel file
            target_path: Path to target Excel file
            config: Validation configuration
            sheet_filter: Only validate these sheets (None = all)
            skip_sheets: Skip these sheets
        """
        self.source_path = Path(source_path)
        self.target_path = Path(target_path)
        self.config = config or ValidationConfig.default()
        self.sheet_filter = sheet_filter
        self.skip_sheets = skip_sheets or []

        # Validate files exist
        if not self.source_path.exists():
            raise FileNotFoundError(f"Source file not found: {source_path}")
        if not self.target_path.exists():
            raise FileNotFoundError(f"Target file not found: {target_path}")

    def get_sheet_names(self) -> Dict[str, List[str]]:
        """
        Get sheet names from both workbooks

        Returns:
            {'source': [sheet_names], 'target': [sheet_names]}
        """
        with pd.ExcelFile(self.source_path) as src_xl:
            source_sheets = src_xl.sheet_names

        with pd.ExcelFile(self.target_path) as tgt_xl:
            target_sheets = tgt_xl.sheet_names

        return {
            'source': source_sheets,
            'target': target_sheets
        }

    def match_sheets(self) -> List[tuple[str, str]]:
        """
        Match sheet names between source and target

        Returns list of (source_sheet, target_sheet) pairs
        """
        sheets = self.get_sheet_names()
        source_sheets = sheets['source']
        target_sheets = sheets['target']

        matched_pairs = []

        # Exact name matches
        for src_sheet in source_sheets:
            # Apply filters
            if self.sheet_filter and src_sheet not in self.sheet_filter:
                continue
            if src_sheet in self.skip_sheets:
                continue

            if src_sheet in target_sheets:
                matched_pairs.append((src_sheet, src_sheet))

        # Fuzzy matching for remaining sheets (case-insensitive, space/underscore)
        matched_src = {pair[0] for pair in matched_pairs}
        matched_tgt = {pair[1] for pair in matched_pairs}

        remaining_src = [s for s in source_sheets if s not in matched_src and s not in self.skip_sheets]
        remaining_tgt = [t for t in target_sheets if t not in matched_tgt]

        for src_sheet in remaining_src:
            if self.sheet_filter and src_sheet not in self.sheet_filter:
                continue

            src_normalized = src_sheet.lower().replace('_', ' ').replace('-', ' ').strip()

            for tgt_sheet in remaining_tgt:
                tgt_normalized = tgt_sheet.lower().replace('_', ' ').replace('-', ' ').strip()

                if src_normalized == tgt_normalized:
                    matched_pairs.append((src_sheet, tgt_sheet))
                    remaining_tgt.remove(tgt_sheet)
                    break

        return matched_pairs

    def validate_sheet(
        self,
        source_sheet: str,
        target_sheet: str
    ) -> SheetValidationResult:
        """
        Validate a single sheet pair

        Returns SheetValidationResult
        """
        try:
            # Load sheets
            source_df = pd.read_excel(self.source_path, sheet_name=source_sheet)
            target_df = pd.read_excel(self.target_path, sheet_name=target_sheet)

            # Filter empty rows
            source_df = self._filter_empty_rows(source_df)
            target_df = self._filter_empty_rows(target_df)

            # Skip if both empty
            if len(source_df) == 0 and len(target_df) == 0:
                return SheetValidationResult(
                    sheet_name=source_sheet,
                    result=None,
                    error="Both sheets are empty (skipped)"
                )

            # Validate
            validator = EnterpriseValidator(source_df, target_df, self.config)
            result = validator.validate()

            return SheetValidationResult(
                sheet_name=source_sheet,
                result=result,
                error=None
            )

        except Exception as e:
            return SheetValidationResult(
                sheet_name=source_sheet,
                result=None,
                error=str(e)
            )

    def _filter_empty_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter out completely empty rows"""
        if len(df) == 0:
            return df

        # Check if row is all null or all underscore/whitespace
        def is_empty_row(row):
            for val in row:
                if pd.notna(val):
                    val_str = str(val).strip()
                    if val_str and not all(c in ('_', ' ') for c in val_str):
                        return False
            return True

        mask = ~df.apply(is_empty_row, axis=1)
        return df[mask].reset_index(drop=True)

    def validate_all_sheets(
        self,
        verbose: bool = True
    ) -> List[SheetValidationResult]:
        """
        Validate all matched sheets

        Returns list of SheetValidationResult
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"MULTI-SHEET VALIDATION")
            print(f"{'='*80}")
            print(f"Source: {self.source_path.name}")
            print(f"Target: {self.target_path.name}")

        # Match sheets
        sheet_pairs = self.match_sheets()

        if verbose:
            print(f"\nMatched {len(sheet_pairs)} sheet pairs:")
            for src, tgt in sheet_pairs:
                match_type = "exact" if src == tgt else "fuzzy"
                print(f"  '{src}' <-> '{tgt}' ({match_type})")

        # Validate each sheet
        results = []

        for i, (src_sheet, tgt_sheet) in enumerate(sheet_pairs, 1):
            if verbose:
                print(f"\n{'-'*80}")
                print(f"[{i}/{len(sheet_pairs)}] Validating: {src_sheet}")
                print(f"{'-'*80}")

            result = self.validate_sheet(src_sheet, tgt_sheet)
            results.append(result)

            if verbose and result.error:
                print(f"[ERROR] {result.error}")
            elif verbose and result.result:
                stats = result.result.stats
                print(f"[RESULT] {stats['validation_percentage']:.1f}% validated")
                print(f"  Exact: {stats['exact_matches']}, Warnings: {stats['warning_matches']}")
                print(f"  Missing: {stats['missing_rows']}, Extra: {stats['extra_rows']}")

        if verbose:
            self._print_summary(results)

        return results

    def _print_summary(self, results: List[SheetValidationResult]):
        """Print validation summary"""
        print(f"\n{'='*80}")
        print(f"MULTI-SHEET SUMMARY")
        print(f"{'='*80}")

        total_sheets = len(results)
        successful = sum(1 for r in results if r.result is not None and r.error is None)
        failed = sum(1 for r in results if r.error is not None)

        print(f"\nSheets validated: {total_sheets}")
        print(f"Successful: {successful}")
        print(f"Failed/Skipped: {failed}")

        if successful > 0:
            avg_validation = sum(
                r.result.stats['validation_percentage']
                for r in results if r.result is not None
            ) / successful

            print(f"\nAverage validation: {avg_validation:.1f}%")

        print(f"\n{'Sheet':<30} {'Validation':<15} {'Exact':<10} {'Warnings':<10} {'Status'}")
        print(f"{'-'*80}")

        for result in results:
            if result.error:
                print(f"{result.sheet_name:<30} {'N/A':<15} {'N/A':<10} {'N/A':<10} ERROR")
            elif result.result is None:
                print(f"{result.sheet_name:<30} {'N/A':<15} {'N/A':<10} {'N/A':<10} SKIPPED")
            else:
                stats = result.result.stats
                pct = stats['validation_percentage']
                status = "PASS" if pct >= 90 else "WARN" if pct >= 80 else "FAIL"

                print(
                    f"{result.sheet_name:<30} "
                    f"{pct:>6.1f}%{'':<8} "
                    f"{stats['exact_matches']:<10} "
                    f"{stats['warning_matches']:<10} "
                    f"{status}"
                )

        print(f"{'='*80}")

    def generate_multi_sheet_report(
        self,
        results: List[SheetValidationResult],
        output_path: str
    ) -> str:
        """
        Generate consolidated multi-sheet report

        Creates one workbook with:
        - Summary sheet (all sheets overview)
        - Individual sheet results (one set of 8 sheets per validated sheet)
        """
        from .reporters.excel_reporter import EnterpriseExcelReporter
        from openpyxl import Workbook

        wb = Workbook()
        wb.remove(wb.active)

        # TODO: Implement consolidated report generation

        raise NotImplementedError("Multi-sheet report generation coming soon")
