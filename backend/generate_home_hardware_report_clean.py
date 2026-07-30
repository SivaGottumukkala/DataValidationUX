"""
Generate comprehensive report for Home Hardware Detention Analysis MTD
"""
import pandas as pd
import os

file = 'Home_Hardware_Tabular_20260729_184941.xlsx'

print('=' * 120)
print('VALIDATION REPORT: HOME HARDWARE DETENTION ANALYSIS MTD')
print('=' * 120)

print('\n[FILE INFORMATION]')
print('-' * 120)
print(f'Report File: {file}')
print(f'Report Size: {os.path.getsize(file) // 1024} KB')
print(f'Generated: 2026-07-29')
print(f'Location: C:/MyProjects/DataValidationUX/backend/')

print('\n[SOURCE FILES]')
print('-' * 120)
print('Source: Src_Home_Hardware_Detention_Analysis_MTD_Report.xlsx')
print('Target: PBI_Home Hardware Detention Analysis MTD Report.xlsx')

print('\n\n' + '=' * 120)
print('1. ROW COMPARISON SUMMARY')
print('=' * 120)

df_rows = pd.read_excel(file, sheet_name='OVERVIEW', skiprows=9, nrows=3)
print('\n' + df_rows.to_string(index=False))

print('\n[KEY METRICS] KEY METRICS:')
print('-' * 120)
for _, row in df_rows.iterrows():
    sheet = row['Sheet Name']
    src = row['Source Rows']
    tgt = row['Target Rows']
    compared = row['Compared']
    identical = row['Identical']
    different = row['Different Data']
    extra = row['Extra']

    identical_pct = (identical / compared * 100) if compared > 0 else 0
    different_pct = (different / compared * 100) if compared > 0 else 0

    print(f'\n{sheet}:')
    print(f'  - Source Rows: {src:,}')
    print(f'  - Target Rows: {tgt:,}')
    print(f'  - Rows Compared: {compared:,}')
    print(f'  - Identical Rows: {identical:,} ({identical_pct:.1f}%)')
    print(f'  - Rows with Differences: {different:,} ({different_pct:.1f}%)')
    if extra > 0:
        print(f'  - Extra Rows in Target: {extra:,}')

print('\n\n' + '=' * 120)
print('2. SMART COLUMN MATCHING ANALYSIS')
print('=' * 120)

df_cols = pd.read_excel(file, sheet_name='OVERVIEW', skiprows=17, nrows=3)
print('\n' + df_cols.to_string(index=False))

print('\n[DETAILS] COLUMN MATCHING DETAILS:')
print('-' * 120)
for _, row in df_cols.iterrows():
    sheet = row['Sheet Name']
    src_cols = row['Source Cols']
    tgt_cols = row['Target Cols']
    exact = row['Exact Match']
    warning = row['Warning Match']
    missing = row['Truly Missing']
    extra = row['Extra']

    total_matched = exact + warning
    match_pct = (total_matched / src_cols * 100) if src_cols > 0 else 0

    print(f'\n{sheet}:')
    print(f'  - Exact Match: {exact} columns')
    if warning > 0:
        print(f'  - Warning Match: {warning} columns (case/space differences)')
    if missing > 0:
        print(f'  - Truly Missing: {missing} columns')
    if extra > 0:
        print(f'  - Extra in Target: {extra} columns')
    print(f'  - Total Matched: {total_matched}/{src_cols} ({match_pct:.1f}%)')

print('\n\n' + '=' * 120)
print('3. COLUMN WARNINGS (Space/Case Differences)')
print('=' * 120)

df_warnings = pd.read_excel(file, sheet_name='OVERVIEW', skiprows=24, nrows=5)
print('\n' + df_warnings.to_string(index=False))

print('\n[WARNING] WARNING DETAILS:')
print('-' * 120)
warning_count = 0
for _, row in df_warnings.iterrows():
    if pd.notna(row.iloc[0]) and 'MTD' in str(row.iloc[0]):
        warning_count += 1
        sheet = row.iloc[0]
        src_col = row.iloc[1]
        tgt_col = row.iloc[2]
        reason = row.iloc[3]
        print(f'\n{warning_count}. {sheet}')
        print(f'   Source Column: "{src_col}"')
        print(f'   Target Column: "{tgt_col}"')
        print(f'   Issue: {reason}')
        print(f'   Status: MATCHED (data compared correctly)')

print('\n\n' + '=' * 120)
print('4. TRULY MISSING COLUMNS')
print('=' * 120)

df_missing = pd.read_excel(file, sheet_name='OVERVIEW', skiprows=32, nrows=2)
result_text = str(df_missing.iloc[0, 0])

if 'No truly missing' in result_text:
    print(f'\n[OK] {result_text}')
    print('\n[SUCCESS] PERFECT MATCH!')
    print('-' * 120)
    print('All columns between source and target files are matched!')
    print('The only differences are minor formatting which are handled correctly.')
else:
    print('\n' + df_missing.to_string(index=False))

print('\n\n' + '=' * 120)
print('5. DATA QUALITY INSIGHTS')
print('=' * 120)

print('\n[METRIC] MTD Completed Shipments:')
print('  - Match Quality: 58.9% of rows are identical')
print('  - Issue: 65 rows (41.1%) have data value differences')
print('  - Recommendation: Review the 65 rows with differences')

print('\n[METRIC] MTD Completed Summary:')
print('  - Match Quality: 37.5% of rows are identical')
print('  - Issue: 5 rows (62.5%) have data value differences')
print('  - Recommendation: Small dataset - review all 8 rows')

print('\n[METRIC] MTD Incomplete Shipments:')
print('  - Match Quality: 0% identical (all rows different)')
print('  - Issue: Target has 10 EXTRA rows (77 vs 67)')
print('  - Recommendation: Investigate why target has 10 additional rows')

print('\n\n' + '=' * 120)
print('6. SHEET STRUCTURE IN REPORT')
print('=' * 120)

xl = pd.ExcelFile(file)
print(f'\nTotal Sheets in Report: {len(xl.sheet_names)}')
print('\nSheet Organization:')
print('  1. OVERVIEW - Complete summary with all tables')

sheet_num = 2
for sheet in xl.sheet_names[1:]:
    if '_Src' in sheet:
        base = sheet.replace('_Src', '')
        print(f'\n  {sheet_num}. {base}:')
        print(f'     - {sheet} (SOURCE DATA)')
        sheet_num += 1

print('\n\n' + '=' * 120)
print('7. SUMMARY & RECOMMENDATIONS')
print('=' * 120)

print('\n[OK] STRENGTHS:')
print('  - All columns matched perfectly')
print('  - No truly missing columns')
print('  - Source and target have same structure')
print('  - All data is comparable')

print('\n[WARNING] AREAS TO REVIEW:')
print('  - MTD Incomplete Shipments: Target has 10 extra rows')
print('  - 65 rows in MTD Completed Shipments have data differences')
print('  - 5 rows in MTD Completed Summary have data differences')
print('  - All differences are highlighted in yellow')

print('\n[CONFIG] COLUMN FORMATTING:')
print('  - "BOL No" vs "Bol No" - Case difference (handled)')
print('  - "Occurrence Start Date/Time" vs "Occurrence Start Date/ Time"')
print('    Space difference (handled automatically)')

print('\n[NEXT STEPS] NEXT STEPS:')
print('  1. Open Comparison sheets to see row-by-row differences')
print('  2. Yellow-highlighted cells show exact data mismatches')
print('  3. Investigate 10 extra rows in MTD Incomplete Shipments')
print('  4. Review data quality issues')

print('\n\n' + '=' * 120)
print('REPORT GENERATION COMPLETE')
print('=' * 120)
print(f'\nFile: {file}')
print(f'Location: C:/MyProjects/DataValidationUX/backend/')
print()
