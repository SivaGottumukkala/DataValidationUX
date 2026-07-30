"""
Flexible Validation Script - Works with YOUR files and column names
Usage: python validate_your_files.py <source_file> <target_file>
"""

import sys
import pandas as pd
from pathlib import Path
from app.utils.row_hasher import RowHasher
from app.validators.row_matcher import RowMatcher
from app.validators.column_case_validator import ColumnCaseValidator
from app.utils.text_file_processor import TextFileProcessor


def load_file(file_path: str) -> pd.DataFrame:
    """
    Load any file format (CSV, Excel, TXT) into a DataFrame
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == '.csv':
        return pd.read_csv(file_path)
    elif extension in ['.xlsx', '.xls']:
        return pd.read_excel(file_path)
    elif extension == '.txt':
        # Try reading as delimited text
        try:
            return pd.read_csv(file_path, delimiter='\t')
        except:
            return pd.read_csv(file_path, delimiter='|')
    else:
        raise ValueError(f"Unsupported file format: {extension}")


def validate_files(source_file: str, target_file: str, key_columns: list = None):
    """
    Validate two files with ANY column names

    Args:
        source_file: Path to source file
        target_file: Path to target file
        key_columns: Optional list of key columns (e.g., ['id', 'employee_id'])
                    If None, uses full row hash
    """
    print("\n" + "="*80)
    print("DATA VALIDATION - YOUR FILES")
    print("="*80)

    print(f"\nSource File: {source_file}")
    print(f"Target File: {target_file}")

    # Detect if files are text files (notepad)
    source_ext = Path(source_file).suffix.lower()
    target_ext = Path(target_file).suffix.lower()

    if source_ext == '.txt' and target_ext == '.txt':
        print("\nDetected: Text files (notepad comparison)")
        validate_text_files(source_file, target_file)
        return

    # Load data files (CSV, Excel, etc.)
    print("\nLoading files...")
    source_df = load_file(source_file)
    target_df = load_file(target_file)

    print(f"Source: {len(source_df)} rows, {len(source_df.columns)} columns")
    print(f"Target: {len(target_df)} rows, {len(target_df.columns)} columns")

    # Step 1: Column Name Validation (Case-Sensitive)
    print("\n" + "-"*80)
    print("STEP 1: COLUMN NAME VALIDATION (Case-Sensitive)")
    print("-"*80)

    source_columns = source_df.columns.tolist()
    target_columns = target_df.columns.tolist()

    print(f"\nSource Columns: {source_columns}")
    print(f"Target Columns: {target_columns}")

    validator = ColumnCaseValidator(case_sensitive=True)
    column_result = validator.validate(source_columns, target_columns)

    print(f"\nStatus: {column_result['status']}")
    print(f"Total Case Mismatches: {column_result['total_mismatches']}")

    if column_result['mismatches']:
        print("\n[WARNING] Column name case mismatches detected:")
        for mismatch in column_result['mismatches']:
            print(f"\n  Column: '{mismatch['source_column']}' vs '{mismatch['target_column']}'")
            print(f"  Severity: {mismatch['severity']}")
            print(f"  Action: {mismatch['action']}")
    else:
        print("\n[PASS] All column names match exactly")

    # Step 2: Row Matching (Order-Independent)
    print("\n" + "-"*80)
    print("STEP 2: ROW MATCHING (Order-Independent)")
    print("-"*80)

    if key_columns:
        print(f"\nUsing Key Columns: {key_columns}")
    else:
        print("\nUsing Full Row Hash (all columns)")

    matcher = RowMatcher()
    match_result = matcher.match_rows(source_df, target_df, key_columns=key_columns)

    print(f"\nResults:")
    print(f"  Total Source Rows: {match_result['total_source_rows']}")
    print(f"  Total Target Rows: {match_result['total_target_rows']}")
    print(f"  [OK] Matched Rows: {match_result['matched_rows']}")
    print(f"  [MISSING] Missing Rows: {match_result['missing_rows']}")
    print(f"  [EXTRA] Extra Rows: {match_result['extra_rows']}")
    print(f"  Match Rate: {match_result['match_rate_percent']}%")

    if match_result['matched_with_differences'] > 0:
        print(f"  [WARNING] Matched with Differences: {match_result['matched_with_differences']}")

    # Show missing rows (if any)
    if match_result['missing_rows'] > 0:
        print(f"\n[MISSING] Rows in source but NOT in target:")
        for detail in match_result['missing_row_details'][:5]:  # Show first 5
            print(f"  Row {detail['row_index']}: {detail['data']}")
        if match_result['missing_rows'] > 5:
            print(f"  ... and {match_result['missing_rows'] - 5} more")

    # Show extra rows (if any)
    if match_result['extra_rows'] > 0:
        print(f"\n[EXTRA] Rows in target but NOT in source:")
        for detail in match_result['extra_row_details'][:5]:  # Show first 5
            print(f"  Row {detail['row_index']}: {detail['data']}")
        if match_result['extra_rows'] > 5:
            print(f"  ... and {match_result['extra_rows'] - 5} more")

    # Show data differences (if any)
    if match_result['matched_with_differences'] > 0:
        print(f"\n[WARNING] Data differences in matched rows:")
        for diff in match_result['difference_details'][:5]:  # Show first 5
            print(f"\n  Source Row {diff['source_row']} <-> Target Row {diff['target_row']}:")
            for col, values in diff['differences'].items():
                print(f"    {col}: {values['source']} -> {values['target']}")
        if match_result['matched_with_differences'] > 5:
            print(f"  ... and {match_result['matched_with_differences'] - 5} more")

    # Step 3: Position Mapping (Sample)
    if match_result['matched_rows'] > 0:
        print("\n" + "-"*80)
        print("STEP 3: POSITION MAPPING (Sample - First 10 matches)")
        print("-"*80)

        print("\nSource Row -> Target Row:")
        count = 0
        for src_idx, tgt_idx in sorted(match_result['position_mapping'].items()):
            if count >= 10:
                print(f"  ... and {match_result['matched_rows'] - 10} more matches")
                break
            print(f"  Row {src_idx} -> Row {tgt_idx}")
            count += 1

    # Final Summary
    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)

    if column_result['status'] == 'WARNING':
        print(f"\n[WARNING] Column name case mismatches: {column_result['total_mismatches']}")
    else:
        print(f"\n[PASS] Column names validated")

    if match_result['match_rate_percent'] == 100.0:
        print("[PASS] All rows matched")
    else:
        print(f"[FAIL] Row match rate: {match_result['match_rate_percent']}%")
        print(f"  Missing: {match_result['missing_rows']}")
        print(f"  Extra: {match_result['extra_rows']}")

    if match_result['matched_with_differences'] > 0:
        print(f"[WARNING] {match_result['matched_with_differences']} rows matched but have data differences")

    print()


def validate_text_files(source_file: str, target_file: str):
    """
    Validate text files (notepad to notepad)
    """
    print("\n" + "-"*80)
    print("TEXT FILE COMPARISON (Word-Level & Character-Level)")
    print("-"*80)

    processor = TextFileProcessor()

    # Line-level comparison
    print("\n1. Line-Level Comparison:")
    result_line = processor.compare_files(source_file, target_file, diff_level='line')

    print(f"   Status: {result_line['status']}")
    if result_line['status'] == 'DIFFERENT':
        print(f"   Total Differences: {result_line['total_differences']}")
        print(f"   Lines Added: {result_line['lines_added']}")
        print(f"   Lines Removed: {result_line['lines_removed']}")

        if result_line['differences']:
            print("\n   First 5 differences:")
            for diff in result_line['differences'][:5]:
                if diff['type'] == 'removed':
                    print(f"     [-] {diff['content']}")
                elif diff['type'] == 'added':
                    print(f"     [+] {diff['content']}")

    # Word-level comparison
    print("\n2. Word-Level Comparison:")
    with open(source_file, 'r', encoding='utf-8') as f:
        source_text = f.read()
    with open(target_file, 'r', encoding='utf-8') as f:
        target_text = f.read()

    result_word = processor.compare_text(source_text, target_text, diff_level='word')
    print(f"   Status: {result_word['status']}")
    if result_word['status'] == 'DIFFERENT':
        print(f"   Total Word Changes: {result_word['total_differences']}")

        if result_word['differences']:
            print("\n   First 5 word changes:")
            for diff in result_word['differences'][:5]:
                if diff['type'] == 'changed':
                    print(f"     Changed: '{diff.get('source_words', '')}' -> '{diff.get('target_words', '')}'")

    print()


def main():
    if len(sys.argv) < 3:
        print("\nUsage: python validate_your_files.py <source_file> <target_file> [key_columns]")
        print("\nExamples:")
        print("  python validate_your_files.py source.csv target.csv")
        print("  python validate_your_files.py source.xlsx target.xlsx")
        print("  python validate_your_files.py source.txt target.txt")
        print("  python validate_your_files.py source.csv target.csv id,employee_id")
        print("\nSupported formats: CSV, Excel (.xlsx, .xls), Text (.txt)")
        print("\nKey columns (optional): Comma-separated list of column names to use as keys")
        print("  If not provided, uses full row hash (all columns)")
        sys.exit(1)

    source_file = sys.argv[1]
    target_file = sys.argv[2]

    # Optional: key columns
    key_columns = None
    if len(sys.argv) > 3:
        key_columns = [col.strip() for col in sys.argv[3].split(',')]

    try:
        validate_files(source_file, target_file, key_columns)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
