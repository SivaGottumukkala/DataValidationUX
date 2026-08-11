#!/usr/bin/env python3
"""
Enterprise Validation CLI v2.0

Standalone CLI for testing the v2 validation framework with real files.

Usage:
    python validate_v2.py source.xlsx target.xlsx
    python validate_v2.py source.csv target.csv --sheet "Sheet1"
    python validate_v2.py source.xlsx target.xlsx --output report.xlsx --config strict
    python validate_v2.py source.xlsx target.xlsx --verbose --show-diffs
"""

import sys
import argparse
import pandas as pd
from pathlib import Path
from datetime import datetime
import time

from audit_framework_v2 import EnterpriseValidator, ValidationConfig
from audit_framework_v2.reporters.excel_reporter import EnterpriseExcelReporter
from audit_framework_v2.reporters.v1_format_reporter import V1FormatReporter  # NEW - V1 format
from audit_framework_v2.utils import smart_read_excel, smart_read_csv


# Global verbose flag
VERBOSE = False


def log(msg: str):
    """Log message if verbose mode enabled"""
    if VERBOSE:
        print(f"  [DEBUG] {msg}")


def is_empty_row(row) -> bool:
    """Check if a row is completely empty (nulls, blanks, underscores)"""
    for val in row:
        if pd.notna(val):
            # Convert to string and check
            val_str = str(val).strip()
            # Not empty if it has content other than underscores or whitespace
            if val_str and not all(c in ('_', ' ') for c in val_str):
                return False
    return True


def load_file(filepath: str, sheet_name: str = None) -> pd.DataFrame:
    """Load Excel or CSV file with progress"""
    path = Path(filepath)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    print(f"Loading: {filepath}")
    start = time.time()

    try:
        if path.suffix.lower() in ['.xlsx', '.xls']:
            if sheet_name:
                log(f"Reading sheet: {sheet_name}")
                df = smart_read_excel(filepath, sheet_name=sheet_name)
            else:
                # Try to read first sheet
                xl = pd.ExcelFile(filepath)
                if len(xl.sheet_names) > 1:
                    print(f"  Available sheets: {xl.sheet_names}")
                    print(f"  Using first sheet: {xl.sheet_names[0]}")
                log(f"Reading first sheet: {xl.sheet_names[0]}")
                df = smart_read_excel(filepath, sheet_name=0)

        elif path.suffix.lower() == '.csv':
            log("Reading CSV file...")
            df = smart_read_csv(filepath)

        else:
            raise ValueError(f"Unsupported file format: {path.suffix}. Use .xlsx, .xls, or .csv")

        elapsed = time.time() - start
        rows_before = len(df)

        # Filter out completely empty rows (nulls, blanks, underscores)
        mask = ~df.apply(is_empty_row, axis=1)
        df = df[mask].reset_index(drop=True)
        rows_after = len(df)

        empty_rows = rows_before - rows_after
        if empty_rows > 0:
            print(f"  Filtered {empty_rows} empty rows")

        print(f"  Loaded: {len(df):,} rows x {len(df.columns)} columns ({elapsed:.2f}s)")

        # File size info
        size_mb = path.stat().st_size / (1024 * 1024)
        log(f"File size: {size_mb:.2f} MB")

        return df

    except Exception as e:
        print(f"  [ERROR] Failed to load file: {str(e)}")
        raise


def get_config(config_name: str) -> ValidationConfig:
    """Get validation configuration by name"""
    configs = {
        'default': ValidationConfig.default,
        'strict': ValidationConfig.strict_audit,
        'fast': ValidationConfig.high_performance,
        'memory': ValidationConfig.memory_constrained
    }

    if config_name not in configs:
        print(f"Unknown config '{config_name}', using 'default'")
        config_name = 'default'

    return configs[config_name]()


def print_sample_diffs(result, max_samples: int = 5):
    """Print sample differences for debugging"""
    print(f"\n[SAMPLE DIFFERENCES]")

    # Show sample warning matches
    if result.warning_matches:
        print(f"\n  Warning Match Examples (first {min(max_samples, len(result.warning_matches))}):")
        for i, (src_idx, tgt_idx) in enumerate(result.warning_matches[:max_samples]):
            print(f"    Source row {src_idx} <-> Target row {tgt_idx}")
            if VERBOSE:
                # Show actual data differences
                src_row = result.source_df.loc[src_idx]
                tgt_row = result.target_df.loc[tgt_idx]
                for col in result.source_df.columns:
                    if col.startswith('__'):
                        continue
                    src_val = src_row.get(col, '')
                    tgt_val = tgt_row.get(col, '')
                    if str(src_val) != str(tgt_val):
                        print(f"      {col}: '{src_val}' vs '{tgt_val}'")

    # Show sample missing rows
    if result.unmatched_source:
        print(f"\n  Missing Row Examples (first {min(max_samples, len(result.unmatched_source))}):")
        for src_idx in result.unmatched_source[:max_samples]:
            row_data = result.source_df.loc[src_idx].to_dict()
            # Show first 3 columns
            preview = {k: v for k, v in list(row_data.items())[:3] if not k.startswith('__')}
            print(f"    Source row {src_idx}: {preview}")

    # Show sample extra rows
    if result.unmatched_target:
        print(f"\n  Extra Row Examples (first {min(max_samples, len(result.unmatched_target))}):")
        for tgt_idx in result.unmatched_target[:max_samples]:
            row_data = result.target_df.loc[tgt_idx].to_dict()
            preview = {k: v for k, v in list(row_data.items())[:3] if not k.startswith('__')}
            print(f"    Target row {tgt_idx}: {preview}")


def print_summary(result, show_diffs: bool = False):
    """Print validation summary to console"""
    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)

    stats = result.stats

    print(f"\n[ROW STATISTICS]")
    print(f"  Source Rows:        {stats['source_rows']:>8,}")
    print(f"  Target Rows:        {stats['target_rows']:>8,}")
    print(f"  " + "-"*50)
    print(f"  [OK] Exact Matches:     {stats['exact_matches']:>8,}  (100% match)")
    print(f"  [WARN] Warning Matches: {stats['warning_matches']:>8,}  (format differences)")
    print(f"  [MISS] Missing Rows:    {stats['missing_rows']:>8,}  (in source, not target)")
    print(f"  [EXTR] Extra Rows:      {stats['extra_rows']:>8,}  (in target, not source)")
    print(f"  [DUP] Duplicates:       {stats['duplicate_signatures']:>8,}  (duplicate signatures)")

    print(f"\n[COLUMN STATISTICS]")
    print(f"  Mapped Columns:     {stats['columns_mapped']:>8,}")
    print(f"  Unmapped Source:    {stats['columns_unmapped_source']:>8,}")
    print(f"  Unmapped Target:    {stats['columns_unmapped_target']:>8,}")

    print(f"\n[PERFORMANCE]")
    print(f"  Duration:           {stats['duration_seconds']:>8.2f}s")
    print(f"  Throughput:         {stats['rows_per_second']:>8,} rows/second")

    print(f"\n[VALIDATION RESULT]")
    pct = stats['validation_percentage']
    if pct == 100.0:
        prefix = "[PASS]"
        status = "PERFECT MATCH"
    elif pct >= 95.0:
        prefix = "[PASS]"
        status = "EXCELLENT"
    elif pct >= 90.0:
        prefix = "[WARN]"
        status = "GOOD (warnings)"
    elif pct >= 80.0:
        prefix = "[WARN]"
        status = "ACCEPTABLE (some issues)"
    else:
        prefix = "[FAIL]"
        status = "NEEDS REVIEW"

    print(f"  {prefix} {pct:.1f}% matched - {status}")

    # Show sample diffs if requested
    if show_diffs and (result.warning_matches or result.unmatched_source or result.unmatched_target):
        print_sample_diffs(result, max_samples=5)

    print("\n" + "="*80)


def validate_pair(source_df, target_df, config, args):
    """Validate a source/target pair and return result"""
    # Run validation
    validator = EnterpriseValidator(source_df, target_df, config)
    result = validator.validate()

    # Print summary
    print_summary(result, show_diffs=args.show_diffs)

    return result


def batch_validate(source_file, target_files, args):
    """Batch validate source against multiple targets"""
    print("="*80)
    print(f"BATCH VALIDATION MODE - {len(target_files)} targets")
    print("="*80)

    # Load source once
    source_df = load_file(args.source, args.source_sheet)
    config = get_config(args.config)

    results = []

    for i, target_file in enumerate(target_files, 1):
        print(f"\n{'='*80}")
        print(f"BATCH {i}/{len(target_files)}: {Path(target_file).name}")
        print(f"{'='*80}")

        try:
            target_df = load_file(target_file, args.target_sheet)
            result = validate_pair(source_df, target_df, config, args)

            # Generate report if requested
            if not args.no_report:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                source_name = Path(args.source).stem
                target_name = Path(target_file).stem
                output_path = f"validation_report_{source_name}_vs_{target_name}_{timestamp}.xlsx"

                print(f"\n[REPORT] Generating Excel report...")
                reporter = EnterpriseExcelReporter(config)
                reporter.generate(result, output_path)
                print(f"[REPORT] Saved: {output_path}")

            results.append({
                'target': target_file,
                'result': result,
                'success': result.stats['validation_percentage'] >= 90.0
            })

        except Exception as e:
            print(f"[ERROR] Failed to validate {target_file}: {str(e)}")
            results.append({
                'target': target_file,
                'result': None,
                'success': False,
                'error': str(e)
            })

    # Summary of batch
    print("\n" + "="*80)
    print("BATCH SUMMARY")
    print("="*80)

    for i, res in enumerate(results, 1):
        target_name = Path(res['target']).name
        if res['success']:
            pct = res['result'].stats['validation_percentage']
            print(f"  [{i}] [PASS] {target_name}: {pct:.1f}%")
        elif res['result']:
            pct = res['result'].stats['validation_percentage']
            print(f"  [{i}] [WARN] {target_name}: {pct:.1f}%")
        else:
            print(f"  [{i}] [ERROR] {target_name}: {res.get('error', 'Unknown error')}")

    success_count = sum(1 for r in results if r['success'])
    print(f"\n  Total: {len(results)}, Success: {success_count}, Failed: {len(results) - success_count}")
    print("="*80)

    return all(r['success'] for r in results)


def main():
    global VERBOSE

    parser = argparse.ArgumentParser(
        description='Enterprise Validation CLI v2.0 - Position-independent row validation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic validation
  python validate_v2.py source.xlsx target.xlsx

  # Specify output file
  python validate_v2.py source.xlsx target.xlsx --output my_report.xlsx

  # Use specific sheet
  python validate_v2.py source.xlsx target.xlsx --source-sheet "Data" --target-sheet "Results"

  # Use strict configuration
  python validate_v2.py source.xlsx target.xlsx --config strict

  # High performance mode
  python validate_v2.py source.csv target.csv --config fast

  # Verbose mode with sample differences
  python validate_v2.py source.xlsx target.xlsx --verbose --show-diffs

  # Batch mode: validate source against multiple targets
  python validate_v2.py source.xlsx --batch target1.xlsx target2.xlsx target3.xlsx

Available configs:
  default - Balanced validation (recommended)
  strict  - Strict audit mode (catches all differences)
  fast    - High performance mode (for large files)
  memory  - Memory constrained mode (for limited RAM)
        """
    )

    parser.add_argument('source', help='Source file (Excel or CSV)')
    parser.add_argument('target', help='Target file (Excel or CSV)')
    parser.add_argument('--output', '-o', help='Output Excel report path (default: auto-generated)')
    parser.add_argument('--source-sheet', help='Source Excel sheet name (default: first sheet)')
    parser.add_argument('--target-sheet', help='Target Excel sheet name (default: first sheet)')
    parser.add_argument('--config', '-c', default='default',
                       choices=['default', 'strict', 'fast', 'memory'],
                       help='Validation configuration (default: default)')
    parser.add_argument('--no-report', action='store_true',
                       help='Skip Excel report generation (only show summary)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output (detailed logging)')
    parser.add_argument('--show-diffs', action='store_true',
                       help='Show sample differences in console output')
    parser.add_argument('--batch', nargs='+', metavar='FILE',
                       help='Batch mode: validate multiple target files against same source')

    args = parser.parse_args()

    # Set global verbose flag
    VERBOSE = args.verbose

    # Batch mode
    if args.batch:
        success = batch_validate(args.source, args.batch, args)
        sys.exit(0 if success else 1)

    # Single validation mode
    print("="*80)
    print("ENTERPRISE VALIDATION CLI v2.0 - MULTI-SHEET")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Config: {args.config}")
    if args.verbose:
        print(f"Verbose: ON")
    if args.show_diffs:
        print(f"Show Diffs: ON")
    print("="*80 + "\n")

    try:
        # Check if files are Excel (multi-sheet support)
        source_path = Path(args.source)
        target_path = Path(args.target)

        if source_path.suffix.lower() in ['.xlsx', '.xls'] and target_path.suffix.lower() in ['.xlsx', '.xls']:
            # Multi-sheet validation
            print("[MULTI-SHEET MODE] Detecting common sheets...")

            xl_source = pd.ExcelFile(args.source)
            xl_target = pd.ExcelFile(args.target)

            common_sheets = set(xl_source.sheet_names) & set(xl_target.sheet_names)

            if not common_sheets:
                print(f"[ERROR] No common sheets found!")
                print(f"  Source sheets: {xl_source.sheet_names}")
                print(f"  Target sheets: {xl_target.sheet_names}")
                sys.exit(1)

            print(f"  Found {len(common_sheets)} common sheets: {sorted(common_sheets)}")
            print()

            # Get configuration
            config = get_config(args.config)

            # Validate each sheet
            all_results = []
            for i, sheet_name in enumerate(sorted(common_sheets), 1):
                print(f"\n{'='*80}")
                print(f"SHEET {i}/{len(common_sheets)}: {sheet_name}")
                print(f"{'='*80}")

                # Load sheet data
                source_df = smart_read_excel(args.source, sheet_name=sheet_name)
                target_df = smart_read_excel(args.target, sheet_name=sheet_name)

                # Filter empty rows
                source_df = source_df[~source_df.apply(is_empty_row, axis=1)].reset_index(drop=True)
                target_df = target_df[~target_df.apply(is_empty_row, axis=1)].reset_index(drop=True)

                print(f"  Source: {len(source_df):,} rows x {len(source_df.columns)} columns")
                print(f"  Target: {len(target_df):,} rows x {len(target_df.columns)} columns")

                # Run validation
                result = validate_pair(source_df, target_df, config, args)

                # Store result with sheet name
                all_results.append({
                    'sheet_name': sheet_name,
                    'result': result
                })

            # Generate multi-sheet Excel report
            if not args.no_report:
                if args.output:
                    output_path = args.output
                else:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    source_name = Path(args.source).stem
                    target_name = Path(args.target).stem
                    output_path = f"validation_report_{source_name}_vs_{target_name}_{timestamp}.xlsx"

                print(f"\n[REPORT] Generating V1-format multi-sheet Excel report...")
                reporter = V1FormatReporter(config)
                reporter.generate_multi_sheet(all_results, output_path, source_path=args.source, target_path=args.target)

                print(f"\n[SUCCESS] Report saved: {output_path}")
                print(f"\n   The report contains:")
                print(f"     - Overview (summary of all sheets)")
                for sheet_result in all_results:
                    sheet_name = sheet_result['sheet_name']
                    print(f"     - {sheet_name}_Src, {sheet_name}_Tgt, {sheet_name}_Cmp")

        else:
            # Single CSV/single sheet mode
            print("[SINGLE-SHEET MODE]")
            source_df = load_file(args.source, args.source_sheet)
            target_df = load_file(args.target, args.target_sheet)

            print()

            # Get configuration
            config = get_config(args.config)

            # Run validation
            result = validate_pair(source_df, target_df, config, args)

            # Generate Excel report
            if not args.no_report:
                if args.output:
                    output_path = args.output
                else:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    source_name = Path(args.source).stem
                    target_name = Path(args.target).stem
                    output_path = f"validation_report_{source_name}_vs_{target_name}_{timestamp}.xlsx"

                print(f"\n[REPORT] Generating V1-format Excel report...")
                reporter = V1FormatReporter(config)
                reporter.generate(result, output_path, source_path=args.source, target_path=args.target)

                print(f"\n[SUCCESS] Report saved: {output_path}")

        print("\n" + "="*80)

        # Exit code based on validation percentage
        if result.stats['validation_percentage'] == 100.0:
            sys.exit(0)  # Perfect match
        elif result.stats['validation_percentage'] >= 90.0:
            sys.exit(0)  # Good enough
        else:
            sys.exit(1)  # Issues found

    except Exception as e:
        print(f"\n[ERROR] {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(2)


if __name__ == '__main__':
    main()
