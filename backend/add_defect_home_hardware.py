from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment

file_path = 'Home_Hardware_Detention_Analysis_MTD_Report_Report.xlsx'
output_path = 'Home_Hardware_MTD_WITH_DEFECT_ANALYSIS.xlsx'

print('Adding defect analysis for Home Hardware...')

wb = load_workbook(file_path, data_only=True)

# Colors
RED_FILL = PatternFill(start_color='DC143C', end_color='DC143C', fill_type='solid')
ORANGE_FILL = PatternFill(start_color='FFA500', end_color='FFA500', fill_type='solid')
YELLOW_FILL = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
GREEN_FILL = PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')
HEADER_FILL = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
WHITE_FONT = Font(color='FFFFFF', bold=True, size=12)
TITLE_FONT = Font(bold=True, size=14, color='FFFFFF')

# Create DEFECT SUMMARY sheet
ws_defect = wb.create_sheet("DEFECT SUMMARY", 0)

ws_defect.append(["ROOT CAUSE ANALYSIS & DEFECT REPORT"])
ws_defect.merge_cells('A1:F1')
ws_defect['A1'].fill = RED_FILL
ws_defect['A1'].font = TITLE_FONT
ws_defect['A1'].alignment = Alignment(horizontal='center', vertical='center')
ws_defect.row_dimensions[1].height = 25

ws_defect.append([])
ws_defect.append(["Report", "Home Hardware Detention Analysis MTD"])
ws_defect.append(["Date", "2026-07-29"])
ws_defect.append([])

# Good News First
ws_defect.append(["GOOD NEWS - SCHEMA IS PERFECT!"])
ws_defect.merge_cells('A6:F6')
ws_defect['A6'].fill = GREEN_FILL
ws_defect['A6'].font = Font(bold=True, size=12, color='006400')
ws_defect.row_dimensions[6].height = 20

ws_defect.append([])
ws_defect.append(["Finding", "All 18 columns matched between source and target"])
ws_defect.append(["Details", "Only 2 minor formatting differences (BOL No vs Bol No - case only)"])
ws_defect.append(["Conclusion", "Schema validation: PASS - No missing columns!"])
ws_defect.append([])

# But there are issues
ws_defect.append(["ISSUES FOUND - DATA QUALITY PROBLEMS"])
ws_defect.merge_cells('A12:F12')
ws_defect['A12'].fill = RED_FILL
ws_defect['A12'].font = WHITE_FONT
ws_defect.row_dimensions[12].height = 20

ws_defect.append([])
ws_defect.append(["Issue #1: DATA VALUE MISMATCHES"])
ws_defect['A14'].font = Font(bold=True, size=12, color='DC143C')
ws_defect.append([])

ws_defect.append(["Sheet", "Total Rows", "Identical", "Different", "% Different", "Severity"])
for cell in ws_defect[16]:
    cell.fill = HEADER_FILL
    cell.font = WHITE_FONT

ws_defect.append(["MTD Completed Shipments", "158", "93", "65", "41.1%", "HIGH"])
ws_defect['F17'].fill = RED_FILL
ws_defect.append(["MTD Completed Summary", "8", "3", "5", "62.5%", "HIGH"])
ws_defect['F18'].fill = RED_FILL
ws_defect.append(["MTD Incomplete Shipments", "67", "0", "67", "100.0%", "CRITICAL"])
ws_defect['F19'].fill = RED_FILL

ws_defect.append([])
ws_defect.append(["Issue #2: ROW COUNT MISMATCH"])
ws_defect['A21'].font = Font(bold=True, size=12, color='DC143C')
ws_defect.append([])

ws_defect.append(["MTD Incomplete Shipments", "Target has 10 EXTRA rows (77 vs 67)", "Investigate duplicate or incorrect data"])
ws_defect['B23'].fill = YELLOW_FILL
ws_defect.merge_cells('B23:E23')

ws_defect.append([])
ws_defect.append(["WHY DATA SHOWS AS DIFFERENT:"])
ws_defect['A25'].font = Font(bold=True, size=12, color='DC143C')
ws_defect.append([])

ws_defect.append(["Root Cause", "Explanation"])
ws_defect.merge_cells('B27:F27')
for cell in ws_defect[27]:
    cell.fill = HEADER_FILL
    cell.font = WHITE_FONT

ws_defect.append(["Data Transformation Issues", "Data values differ in common columns - indicates ETL/transformation problems"])
ws_defect.merge_cells('B28:F28')
ws_defect['B28'].alignment = Alignment(wrap_text=True)

ws_defect.append(["Source System Mismatch", "Different source systems or different query logic producing different results"])
ws_defect.merge_cells('B29:F29')
ws_defect['B29'].alignment = Alignment(wrap_text=True)

ws_defect.append(["Data Refresh Timing", "Source and target may be refreshed at different times capturing different snapshots"])
ws_defect.merge_cells('B30:F30')
ws_defect['B30'].alignment = Alignment(wrap_text=True)

ws_defect.append([])
ws_defect.append([])

# DEFECT TO RAISE
ws_defect.append(["DEFECT TO RAISE IN TICKETING SYSTEM"])
ws_defect.merge_cells('A33:F33')
ws_defect['A33'].fill = RED_FILL
ws_defect['A33'].font = TITLE_FONT
ws_defect.row_dimensions[33].height = 20

ws_defect.append([])
ws_defect.append(["Field", "Value"])
for cell in ws_defect[35]:
    cell.fill = HEADER_FILL
    cell.font = WHITE_FONT

ws_defect.append(["Defect Title", "PBI Home Hardware Detention MTD - Data Value Mismatches and Extra Rows"])
ws_defect.merge_cells('B36:F36')
ws_defect['B36'].font = Font(bold=True)

ws_defect.append(["Severity", "HIGH - Critical Data Accuracy Issue"])
ws_defect.merge_cells('B37:F37')
ws_defect['B37'].fill = RED_FILL
ws_defect['B37'].font = WHITE_FONT

ws_defect.append(["Component", "PowerBI Home Hardware Detention Analysis MTD Report"])
ws_defect.merge_cells('B38:F38')

ws_defect.append(["Affected Sheets", "All 3 sheets (MTD Completed, Summary, Incomplete)"])
ws_defect.merge_cells('B39:F39')

ws_defect.append([])
ws_defect.append(["Description", ""])
ws_defect['A41'].font = Font(bold=True)

desc = """Significant data value mismatches found between source and target reports:
- MTD Completed Shipments: 65 out of 158 rows (41.1%) have different values
- MTD Completed Summary: 5 out of 8 rows (62.5%) have different values
- MTD Incomplete Shipments: 67 out of 67 rows (100%) have different values + 10 extra rows in target

Schema validation passed (all columns present), but data accuracy is severely compromised."""

ws_defect.append(["", desc])
ws_defect.merge_cells('B42:F47')
ws_defect['B42'].alignment = Alignment(wrap_text=True, vertical='top')

ws_defect.append([])
ws_defect.append(["Impact", ""])
ws_defect['A49'].font = Font(bold=True)

impact = """- Users making decisions based on incorrect/outdated data
- 137 rows across all sheets have wrong values (highlighted in yellow in comparison sheets)
- MTD Incomplete Shipments: 100% data mismatch - report is completely unreliable
- 10 extra rows in target may represent duplicate or phantom records
- Business metrics and KPIs may be inaccurate"""

ws_defect.append(["", impact])
ws_defect.merge_cells('B50:F54')
ws_defect['B50'].alignment = Alignment(wrap_text=True, vertical='top')
ws_defect['B50'].fill = YELLOW_FILL

ws_defect.append([])
ws_defect.append(["Action Required", ""])
ws_defect['A56'].font = Font(bold=True)

action = """1. URGENT: Investigate MTD Incomplete Shipments - 100% data mismatch
2. Review and fix data transformation/ETL logic from source to PowerBI
3. Verify source system connections - ensure both pulling from same data
4. Investigate 10 extra rows in MTD Incomplete Shipments
5. Check data refresh schedules - synchronize source and target refresh timing
6. Review all yellow-highlighted cells in comparison sheets for specific issues
7. Re-validate after fixes"""

ws_defect.append(["", action])
ws_defect.merge_cells('B57:F63')
ws_defect['B57'].alignment = Alignment(wrap_text=True, vertical='top')

ws_defect.append([])
ws_defect.append(["Evidence", "See detailed yellow highlights in: MTD Completed Shipme_Cmp, MTD Completed Summar_Cmp, MTD Incomplete Shipm_Cmp"])
ws_defect['A65'].font = Font(bold=True)
ws_defect.merge_cells('B65:F65')

# Column widths
ws_defect.column_dimensions['A'].width = 20
ws_defect.column_dimensions['B'].width = 80

wb.save(output_path)
print(f'\n[OK] Enhanced report created: {output_path}')
print(f'     - DEFECT SUMMARY sheet added')
print(f'     - Root cause: DATA QUALITY ISSUES (schema is actually perfect!)')
print(f'     - Ready to raise defect')
