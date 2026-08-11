"""
V1 Format Reporter for V2 Validation

Uses V2 validation logic (smart matching, position-independent)
but generates V1-style reports (Source/Target/Compare sheets with highlighting)
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
import pandas as pd
from typing import Dict, List
from datetime import datetime
from pathlib import Path


# Color scheme (V1 style)
HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
YELLOW_FILL = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")  # Differences
RED_FILL = PatternFill(start_color="FFB6C1", end_color="FFB6C1", fill_type="solid")  # Missing
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")  # Extra
BLUE_FILL = PatternFill(start_color="ADD8E6", end_color="ADD8E6", fill_type="solid")  # Warning

THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)


class V1FormatReporter:
    """
    Generate V1-style reports from V2 validation results.

    Creates sheets:
    - Overview
    - <SheetName>_Src (source data)
    - <SheetName>_Tgt (target data)
    - <SheetName>_Cmp (comparison with highlighting)
    """

    def __init__(self, config=None):
        self.config = config
        self.wb = None

    def safe_value(self, val):
        """Convert value to Excel-safe format"""
        if pd.isna(val):
            return ""
        elif isinstance(val, (int, float)):
            return val
        elif isinstance(val, (pd.Timestamp, datetime)):
            return val.strftime("%Y-%m-%d %H:%M:%S")
        else:
            str_val = str(val)
            # Escape formula characters
            if str_val and str_val[0] in ('=', '+', '-', '@'):
                return "'" + str_val
            return str_val

    def safe_sheet_name(self, name: str, suffix: str = "", max_length: int = 31) -> str:
        """Create a safe Excel sheet name"""
        invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
        for char in invalid_chars:
            name = name.replace(char, '_')

        full_name = f"{name}_{suffix}" if suffix else name

        if len(full_name) > max_length:
            if suffix:
                name_space = max_length - len(suffix) - 1
                full_name = f"{name[:name_space]}_{suffix}"
            else:
                full_name = name[:max_length]

        return full_name

    def add_dataframe_to_sheet(self, ws, df, title, start_row=1):
        """Add DataFrame to worksheet with formatting"""
        # Add title
        ws.cell(start_row, 1, title)
        ws.merge_cells(start_row=start_row, start_column=1, end_row=start_row, end_column=max(len(df.columns), 1))
        title_cell = ws.cell(start_row, 1)
        title_cell.font = Font(bold=True, size=14)
        title_cell.alignment = Alignment(horizontal="center")

        start_row += 2

        # Add headers
        for col_idx, col_name in enumerate(df.columns, 1):
            cell = ws.cell(start_row, col_idx, str(col_name))
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = Alignment(horizontal="center", wrap_text=True)
            cell.border = THIN_BORDER

        # Add data
        for row_idx, (_, row) in enumerate(df.iterrows(), start_row + 1):
            for col_idx, val in enumerate(row, 1):
                cell = ws.cell(row_idx, col_idx, self.safe_value(val))
                cell.border = THIN_BORDER

        # Auto-size columns
        for col_idx in range(1, len(df.columns) + 1):
            col_letter = get_column_letter(col_idx)
            max_length = len(str(df.columns[col_idx - 1]))
            for cell in ws[col_letter]:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            ws.column_dimensions[col_letter].width = min(max_length + 2, 40)

        return start_row + len(df)

    def generate(self, validation_result, output_path: str, source_path: str = None, target_path: str = None):
        """
        Generate V1-style report from V2 validation results.

        Args:
            validation_result: V2 ValidationResult object
            output_path: Path for output Excel file
            source_path: Path to source file (for re-reading sheets)
            target_path: Path to target file (for re-reading sheets)
        """
        print(f"\n[V1Reporter] Generating V1-format report...")

        self.wb = Workbook()
        self.wb.remove(self.wb.active)

        # Create Overview sheet
        ws_overview = self.wb.create_sheet("Overview")

        # Overview header
        ws_overview.append(["SMART VALIDATION REPORT"])
        ws_overview.merge_cells('A1:H1')
        ws_overview['A1'].font = Font(bold=True, size=16)
        ws_overview['A1'].alignment = Alignment(horizontal="center")
        ws_overview.append([])

        # Metadata
        ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        ws_overview.append(["Source File", Path(source_path).name if source_path else "N/A"])
        ws_overview.append(["Target File", Path(target_path).name if target_path else "N/A"])
        ws_overview.append(["Comparison Mode", "Smart Row-by-Row (Case/Space Aware)"])
        ws_overview.append(["Total Sheets", "1"])  # V2 validates single sheet
        ws_overview.append([])

        # Row comparison summary header
        ws_overview.append(["ROW COMPARISON SUMMARY"])
        ws_overview.append(["Sheet Name", "Source Rows", "Target Rows", "Compared", "Identical", "Different Data", "Missing", "Extra", "Src Dups", "Tgt Dups"])

        # Header formatting
        for cell in ws_overview[9]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Add summary stats
        stats = validation_result.stats
        ws_overview.append([
            "Data",
            stats['source_rows'],
            stats['target_rows'],
            stats['exact_matches'] + stats['warning_matches'],
            stats['exact_matches'],
            stats['warning_matches'],
            stats['missing_rows'],
            stats['extra_rows']
        ])

        # Column widths
        ws_overview.column_dimensions['A'].width = 30
        for col in ['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']:
            ws_overview.column_dimensions[col].width = 12

        # Now create Source/Target/Comparison sheets
        # Get original dataframes (without signature columns)
        source_df = validation_result.source_df.copy()
        target_df = validation_result.target_df.copy()

        # Remove internal signature columns
        sig_cols = [col for col in source_df.columns if col.startswith('__') and col.endswith('__')]
        for col in sig_cols:
            if col in source_df.columns:
                source_df = source_df.drop(columns=[col])
            if col in target_df.columns:
                target_df = target_df.drop(columns=[col])

        sheet_name = "Data"  # Default name since V2 validates single sheet

        # Source sheet - NO TITLE, just data with headers
        print(f"[V1Reporter] Creating Source sheet...")
        ws_src = self.wb.create_sheet(self.safe_sheet_name(sheet_name, "Src"))
        for r_idx, row in enumerate(dataframe_to_rows(source_df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                ws_src.cell(r_idx, c_idx, value)
        # Format header row
        for cell in ws_src[1]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.border = THIN_BORDER

        # Target sheet - NO TITLE, just data with headers
        print(f"[V1Reporter] Creating Target sheet...")
        ws_tgt = self.wb.create_sheet(self.safe_sheet_name(sheet_name, "Tgt"))
        for r_idx, row in enumerate(dataframe_to_rows(target_df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                ws_tgt.cell(r_idx, c_idx, value)
        # Format header row
        for cell in ws_tgt[1]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.border = THIN_BORDER

        # Comparison sheet with highlighting - NO TITLE, just data
        print(f"[V1Reporter] Creating Comparison sheet...")
        ws_cmp = self.wb.create_sheet(self.safe_sheet_name(sheet_name, "Cmp"))

        # Build comparison data
        cmp_df = source_df.copy()
        cmp_df['__match_status__'] = 'MISSING'  # Default

        # Mark exact matches
        for src_idx, tgt_idx in validation_result.exact_matches:
            if src_idx in cmp_df.index:
                cmp_df.loc[src_idx, '__match_status__'] = 'EXACT'

        # Mark warning matches
        for src_idx, tgt_idx in validation_result.warning_matches:
            if src_idx in cmp_df.index:
                cmp_df.loc[src_idx, '__match_status__'] = 'WARNING'

        # Add extra rows from target
        for tgt_idx in validation_result.unmatched_target:
            if tgt_idx in target_df.index:
                row_data = target_df.loc[tgt_idx].to_dict()
                row_data['__match_status__'] = 'EXTRA'
                cmp_df = pd.concat([cmp_df, pd.DataFrame([row_data])], ignore_index=False)

        # Remove status column from display
        display_df = cmp_df.drop(columns=['__match_status__'])

        # Write data WITHOUT title row
        for r_idx, row in enumerate(dataframe_to_rows(display_df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                ws_cmp.cell(r_idx, c_idx, value)

        # Format header row
        for cell in ws_cmp[1]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.border = THIN_BORDER

        # Apply highlighting based on match status
        data_start_row = 2  # Row 1 is header, data starts at row 2
        for idx, (df_idx, row) in enumerate(cmp_df.iterrows(), data_start_row):
            status = row['__match_status__']

            if status == 'EXACT':
                # No highlighting for exact matches
                pass
            elif status == 'WARNING':
                # Yellow highlight for warning matches
                for col_idx in range(1, len(display_df.columns) + 1):
                    ws_cmp.cell(idx, col_idx).fill = YELLOW_FILL
            elif status == 'MISSING':
                # Red highlight for missing rows
                for col_idx in range(1, len(display_df.columns) + 1):
                    ws_cmp.cell(idx, col_idx).fill = RED_FILL
            elif status == 'EXTRA':
                # Green highlight for extra rows
                for col_idx in range(1, len(display_df.columns) + 1):
                    ws_cmp.cell(idx, col_idx).fill = GREEN_FILL

        # Save workbook
        self.wb.save(output_path)
        print(f"[V1Reporter] Report saved: {output_path}")

        return output_path

    def generate_multi_sheet(self, all_results, output_path: str, source_path: str = None, target_path: str = None):
        """
        Generate V1-style report for multiple sheets.

        Args:
            all_results: List of {'sheet_name': str, 'result': ValidationResult}
            output_path: Path for output Excel file
            source_path: Path to source file
            target_path: Path to target file
        """
        print(f"\n[V1Reporter] Generating multi-sheet V1-format report...")

        self.wb = Workbook()
        self.wb.remove(self.wb.active)

        # Create Overview sheet
        ws_overview = self.wb.create_sheet("Overview")

        # Overview header
        ws_overview.append(["SMART VALIDATION REPORT"])
        ws_overview.merge_cells('A1:H1')
        ws_overview['A1'].font = Font(bold=True, size=16)
        ws_overview['A1'].alignment = Alignment(horizontal="center")
        ws_overview.append([])

        # Metadata
        ws_overview.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        ws_overview.append(["Source File", Path(source_path).name if source_path else "N/A"])
        ws_overview.append(["Target File", Path(target_path).name if target_path else "N/A"])
        ws_overview.append(["Validation Mode", "POSITION-INDEPENDENT"])
        ws_overview.append(["Business Rule", "Column position ignored. Content-based validation only."])
        ws_overview.append(["Total Sheets", len(all_results)])
        ws_overview.append([])

        # Row comparison summary header
        ws_overview.append(["ROW COMPARISON SUMMARY"])
        ws_overview.append(["Sheet Name", "Source Rows", "Target Rows", "Compared", "Identical", "Different Data", "Missing", "Extra", "Src Cols", "Tgt Cols", "Col Mismatches"])

        # Header formatting
        for cell in ws_overview[9]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT

        # Add summary stats for each sheet
        for sheet_result in all_results:
            sheet_name = sheet_result['sheet_name']
            result = sheet_result['result']
            stats = result.stats

            ws_overview.append([
                sheet_name,
                stats['source_rows'],
                stats['target_rows'],
                stats['exact_matches'] + stats['warning_matches'],
                stats['exact_matches'],
                stats['warning_matches'],
                stats['missing_rows'],
                stats['extra_rows'],
                len(result.source_df.columns) - len([c for c in result.source_df.columns if c.startswith('__')]),  # Source columns (excluding signature columns)
                len(result.target_df.columns) - len([c for c in result.target_df.columns if c.startswith('__')]),  # Target columns
                stats.get('column_name_mismatches', 0)  # Column name mismatches
            ])

        # Column widths
        ws_overview.column_dimensions['A'].width = 30
        for col in ['B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']:
            ws_overview.column_dimensions[col].width = 12

        # Add note about position-independent validation
        ws_overview.append([])
        ws_overview.append(["VALIDATION NOTES:"])
        ws_overview.merge_cells(start_row=ws_overview.max_row, start_column=1, end_row=ws_overview.max_row, end_column=8)
        ws_overview.cell(ws_overview.max_row, 1).font = Font(bold=True, size=11)

        ws_overview.append(["• Empty leading/trailing columns automatically removed"])
        ws_overview.append(["• Column position differences ignored (Position-Independent Mode)"])
        ws_overview.append(["• Validation based on business data content only"])
        ws_overview.append(["• Blank rows excluded from comparison"])

        # Now create Source/Target/Comparison sheets for each sheet
        for sheet_result in all_results:
            sheet_name = sheet_result['sheet_name']
            result = sheet_result['result']

            print(f"[V1Reporter] Processing sheet: {sheet_name}")

            # Get original dataframes (without signature columns)
            source_df = result.source_df.copy()
            target_df = result.target_df.copy()

            # Remove internal signature columns
            sig_cols = [col for col in source_df.columns if col.startswith('__') and col.endswith('__')]
            for col in sig_cols:
                if col in source_df.columns:
                    source_df = source_df.drop(columns=[col])
                if col in target_df.columns:
                    target_df = target_df.drop(columns=[col])

            # Source sheet
            ws_src = self.wb.create_sheet(self.safe_sheet_name(sheet_name, "Src"))
            for r_idx, row in enumerate(dataframe_to_rows(source_df, index=False, header=True), 1):
                for c_idx, value in enumerate(row, 1):
                    ws_src.cell(r_idx, c_idx, value)
            for cell in ws_src[1]:
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT
                cell.border = THIN_BORDER

            # Target sheet
            ws_tgt = self.wb.create_sheet(self.safe_sheet_name(sheet_name, "Tgt"))
            for r_idx, row in enumerate(dataframe_to_rows(target_df, index=False, header=True), 1):
                for c_idx, value in enumerate(row, 1):
                    ws_tgt.cell(r_idx, c_idx, value)
            for cell in ws_tgt[1]:
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT
                cell.border = THIN_BORDER

            # Comparison sheet with CELL-LEVEL highlighting
            ws_cmp = self.wb.create_sheet(self.safe_sheet_name(sheet_name, "Cmp"))

            # Add summary statistics at the top
            ws_cmp.append([f"COMPARISON SHEET: {sheet_name}"])
            ws_cmp['A1'].font = Font(bold=True, size=14)
            ws_cmp.append([])

            # Row statistics
            ws_cmp.append(["ROW STATISTICS:"])
            ws_cmp['A3'].font = Font(bold=True, size=11)
            ws_cmp.append(["Source Rows:", len(source_df)])
            ws_cmp.append(["Target Rows:", len(target_df)])
            ws_cmp.append(["Identical (Exact Match):", len(result.exact_matches)])
            ws_cmp.append(["Different (Warning - format diff):", len(result.warning_matches)])
            ws_cmp.append(["Missing (in source, not target):", len(result.unmatched_source)])
            ws_cmp.append(["Extra (in target, not source):", len(result.unmatched_target)])

            # Column statistics
            ws_cmp.append([])
            ws_cmp.append(["COLUMN STATISTICS:"])
            ws_cmp['A11'].font = Font(bold=True, size=11)
            # Use original column counts before any modifications
            source_col_count = getattr(result, 'original_source_column_count', len(source_df.columns))
            target_col_count = getattr(result, 'original_target_column_count', len(target_df.columns))
            ws_cmp.append(["Source Columns:", source_col_count])
            ws_cmp.append(["Target Columns:", target_col_count])
            ws_cmp.append(["Column Name Mismatches:", len(result.column_name_mismatches) if hasattr(result, 'column_name_mismatches') else 0])

            # List column mismatches if any
            if hasattr(result, 'column_name_mismatches') and result.column_name_mismatches:
                ws_cmp.append(["Column Name Differences:"])
                for src_col, tgt_col in result.column_name_mismatches[:5]:  # Show first 5
                    ws_cmp.append([f"  '{src_col}' vs '{tgt_col}'"])

            ws_cmp.append([])

            # Add legend
            ws_cmp.append(["FORMAT LEGEND:"])
            ws_cmp[f'A{ws_cmp.max_row}'].font = Font(bold=True, size=11)
            ws_cmp.append(["Format:", "Source row followed by Target row (side-by-side pairs)"])
            ws_cmp.append(["Yellow Cell", "Specific cell value differs"])
            ws_cmp.append(["Red Row", "Complete mismatch - no matching target row found"])
            ws_cmp.append(["Green Row", "Extra row - exists in Target but not in Source"])
            ws_cmp.append([])
            legend_end_row = ws_cmp.max_row

            # Build aligned comparison with cell-level tracking
            comparison_data = []

            # Create mapping of matched rows
            exact_map = {src: tgt for src, tgt in result.exact_matches}
            warning_map = {src: tgt for src, tgt in result.warning_matches}
            all_matched_src = set(exact_map.keys()) | set(warning_map.keys())
            all_matched_tgt = set(exact_map.values()) | set(warning_map.values())

            # Process all source rows in order
            for src_idx in source_df.index:
                if src_idx in exact_map:
                    # Exact match - SKIP IT (user doesn't want to see matched rows)
                    pass
                elif src_idx in warning_map:
                    # Warning match - compare cell by cell
                    tgt_idx = warning_map[src_idx]
                    src_row = source_df.loc[src_idx]
                    tgt_row = target_df.loc[tgt_idx]

                    # Find which cells differ
                    cell_diffs = {}
                    for col in source_df.columns:
                        if col in target_df.columns:
                            src_val = str(src_row[col]) if pd.notna(src_row[col]) else ''
                            tgt_val = str(tgt_row[col]) if pd.notna(tgt_row[col]) else ''
                            if src_val != tgt_val:
                                cell_diffs[col] = True

                    comparison_data.append({
                        'data': src_row.to_dict(),
                        'status': 'WARNING',
                        'src_idx': src_idx,
                        'tgt_idx': tgt_idx,
                        'cell_diffs': cell_diffs
                    })
                else:
                    # Missing row
                    comparison_data.append({
                        'data': source_df.loc[src_idx].to_dict(),
                        'status': 'MISSING',
                        'src_idx': src_idx,
                        'tgt_idx': None,
                        'cell_diffs': {}
                    })

            # Add unmatched target rows (extras)
            for tgt_idx in result.unmatched_target:
                if tgt_idx in target_df.index:
                    comparison_data.append({
                        'data': target_df.loc[tgt_idx].to_dict(),
                        'status': 'EXTRA',
                        'src_idx': None,
                        'tgt_idx': tgt_idx,
                        'cell_diffs': {}
                    })

            # Write headers
            start_row = legend_end_row + 1
            for col_idx, col_name in enumerate(source_df.columns, 1):
                cell = ws_cmp.cell(start_row, col_idx, col_name)
                cell.fill = HEADER_FILL
                cell.font = HEADER_FONT
                cell.border = THIN_BORDER

            # Write data with SIDE-BY-SIDE comparison for matched pairs
            data_start_row = start_row + 1
            current_row = data_start_row

            for item in comparison_data:
                if item['status'] == 'WARNING':
                    # Write SOURCE row first
                    for col_idx, col_name in enumerate(source_df.columns, 1):
                        value = item['data'].get(col_name)
                        if pd.isna(value):
                            value = ""
                        cell = ws_cmp.cell(current_row, col_idx, value)
                        cell.border = THIN_BORDER
                        # Highlight differing cells in yellow
                        if col_name in item['cell_diffs']:
                            cell.fill = YELLOW_FILL

                    current_row += 1

                    # Write TARGET row second
                    tgt_idx = item['tgt_idx']
                    if tgt_idx in target_df.index:
                        tgt_row = target_df.loc[tgt_idx]
                        for col_idx, col_name in enumerate(source_df.columns, 1):
                            if col_name in target_df.columns:
                                value = tgt_row.get(col_name)
                            else:
                                value = ""
                            if pd.isna(value):
                                value = ""
                            cell = ws_cmp.cell(current_row, col_idx, value)
                            cell.border = THIN_BORDER
                            # Highlight differing cells in yellow
                            if col_name in item['cell_diffs']:
                                cell.fill = YELLOW_FILL

                    current_row += 1

                elif item['status'] == 'MISSING':
                    # Entire row red (no match found)
                    for col_idx, col_name in enumerate(source_df.columns, 1):
                        value = item['data'].get(col_name)
                        if pd.isna(value):
                            value = ""
                        cell = ws_cmp.cell(current_row, col_idx, value)
                        cell.border = THIN_BORDER
                        cell.fill = RED_FILL
                    current_row += 1

                elif item['status'] == 'EXTRA':
                    # Entire row green (extra in target)
                    for col_idx, col_name in enumerate(source_df.columns, 1):
                        value = item['data'].get(col_name)
                        if pd.isna(value):
                            value = ""
                        cell = ws_cmp.cell(current_row, col_idx, value)
                        cell.border = THIN_BORDER
                        cell.fill = GREEN_FILL
                    current_row += 1

        # Save workbook
        self.wb.save(output_path)
        print(f"[V1Reporter] Multi-sheet report saved: {output_path}")

        return output_path
