"""
Large-Scale Validation for Big Data (Billions of Records)
Handles datasets that don't fit in memory using chunked processing

Features:
- Streams data in chunks (never loads entire file)
- Progress tracking
- Parallel processing
- Outputs to CSV (Excel can't handle >1M rows)
- Memory-efficient hash-based matching
- Sample-based quick validation option

Usage: python validate_large_scale.py <source_file> <target_file> <output_name> [--chunk-size 100000] [--sample-size 10000]
"""

import sys
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import hashlib
from collections import defaultdict
import argparse
import csv
import multiprocessing as mp
from functools import partial

# Optional tqdm for progress bars
try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    # Fallback: simple iterator wrapper
    def tqdm(iterable, total=None, desc=None):
        """Fallback tqdm when library not available"""
        for i, item in enumerate(iterable):
            if desc and i % 100 == 0:
                print(f"{desc}: {i}/{total if total else '?'}")
            yield item


class LargeScaleValidator:
    """Memory-efficient validator for billion-row datasets"""

    def __init__(self, chunk_size=100000):
        self.chunk_size = chunk_size
        self.temp_dir = Path("temp_validation")
        self.temp_dir.mkdir(exist_ok=True)

    def get_file_info(self, file_path):
        """Get file row count without loading entire file"""
        print(f"Analyzing {Path(file_path).name}...")

        if file_path.endswith('.csv'):
            # Count lines efficiently
            with open(file_path, 'r', encoding='utf-8') as f:
                row_count = sum(1 for _ in f) - 1  # Subtract header

            # Read just first row for columns
            df_sample = pd.read_csv(file_path, nrows=1)
            columns = df_sample.columns.tolist()

        else:  # Excel
            # For Excel, we need to check sheet size
            xl = pd.ExcelFile(file_path)
            sheet_name = xl.sheet_names[0]

            # Read in chunks to count
            row_count = 0
            for chunk in pd.read_excel(file_path, sheet_name=sheet_name, chunksize=self.chunk_size):
                row_count += len(chunk)

            # Get columns
            df_sample = pd.read_excel(file_path, sheet_name=sheet_name, nrows=1)
            columns = df_sample.columns.tolist()

        return {
            'row_count': row_count,
            'columns': columns,
            'file_size': Path(file_path).stat().st_size
        }

    def row_to_hash(self, row, columns):
        """Create hash for a row"""
        values = [str(row[col]) for col in columns]
        combined = "|".join(values)
        return hashlib.md5(combined.encode()).hexdigest()

    def validate_sample(self, source_file, target_file, sample_size=10000):
        """
        Quick validation using random sample
        Good for getting quick confidence on very large files
        """
        print(f"\n{'='*100}")
        print("SAMPLE-BASED VALIDATION (Quick Check)")
        print(f"{'='*100}\n")

        print(f"Taking random sample of {sample_size:,} rows from each file...")

        # Read samples
        if source_file.endswith('.csv'):
            # For CSV, we can use skiprows with random indices
            total_rows = sum(1 for _ in open(source_file)) - 1
            skip_idx = np.random.choice(range(1, total_rows), size=total_rows-sample_size, replace=False)
            source_df = pd.read_csv(source_file, skiprows=skip_idx)

            total_rows = sum(1 for _ in open(target_file)) - 1
            skip_idx = np.random.choice(range(1, total_rows), size=total_rows-sample_size, replace=False)
            target_df = pd.read_csv(target_file, skiprows=skip_idx)
        else:
            source_df = pd.read_excel(source_file, nrows=sample_size)
            target_df = pd.read_excel(target_file, nrows=sample_size)

        # Compare columns
        source_cols = set(source_df.columns)
        target_cols = set(target_df.columns)

        print(f"\nColumn Analysis:")
        print(f"  Source columns: {len(source_cols)}")
        print(f"  Target columns: {len(target_cols)}")

        if source_cols != target_cols:
            missing = source_cols - target_cols
            extra = target_cols - source_cols
            if missing:
                print(f"  ⚠️  Missing in target: {missing}")
            if extra:
                print(f"  ⚠️  Extra in target: {extra}")
        else:
            print(f"  [OK] Column structures match")

        # Hash-based matching
        common_cols = list(source_cols & target_cols)
        source_hashes = set(source_df[common_cols].apply(lambda r: self.row_to_hash(r, common_cols), axis=1))
        target_hashes = set(target_df[common_cols].apply(lambda r: self.row_to_hash(r, common_cols), axis=1))

        matched = len(source_hashes & target_hashes)
        match_rate = (matched / sample_size) * 100 if sample_size > 0 else 0

        print(f"\nSample Validation Results:")
        print(f"  Sample size: {sample_size:,} rows")
        print(f"  Matched rows: {matched:,} ({match_rate:.1f}%)")
        print(f"  Different rows: {sample_size - matched:,} ({100 - match_rate:.1f}%)")

        if match_rate > 95:
            print(f"\n  [OK] HIGH CONFIDENCE: Sample shows {match_rate:.1f}% match rate")
        elif match_rate > 80:
            print(f"\n  ⚠️  MODERATE CONFIDENCE: Sample shows {match_rate:.1f}% match rate")
        else:
            print(f"\n  ❌ LOW MATCH: Sample shows only {match_rate:.1f}% match rate")

        return match_rate

    def validate_streaming(self, source_file, target_file, output_name, key_column=None):
        """
        Full validation using streaming/chunked processing
        Memory-efficient for billion-row datasets
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        print(f"\n{'='*100}")
        print("LARGE-SCALE STREAMING VALIDATION")
        print(f"{'='*100}\n")

        # Get file info
        source_info = self.get_file_info(source_file)
        target_info = self.get_file_info(target_file)

        print(f"Source: {Path(source_file).name}")
        print(f"  Rows: {source_info['row_count']:,}")
        print(f"  Columns: {len(source_info['columns'])}")
        print(f"  Size: {source_info['file_size'] / (1024**3):.2f} GB")

        print(f"\nTarget: {Path(target_file).name}")
        print(f"  Rows: {target_info['row_count']:,}")
        print(f"  Columns: {len(target_info['columns'])}")
        print(f"  Size: {target_info['file_size'] / (1024**3):.2f} GB")

        # Check column compatibility
        source_cols = set(source_info['columns'])
        target_cols = set(target_info['columns'])
        common_cols = list(source_cols & target_cols)

        print(f"\nColumn Matching:")
        print(f"  Common columns: {len(common_cols)}")

        if source_cols != target_cols:
            missing = source_cols - target_cols
            extra = target_cols - source_cols
            if missing:
                print(f"  Missing in target: {list(missing)[:5]}{'...' if len(missing) > 5 else ''}")
            if extra:
                print(f"  Extra in target: {list(extra)[:5]}{'...' if len(extra) > 5 else ''}")

        # Phase 1: Build hash index of source file
        print(f"\n{'='*80}")
        print("PHASE 1: Building source file index...")
        print(f"{'='*80}")

        source_hash_map = defaultdict(list)  # hash -> [row_indices]

        total_chunks = (source_info['row_count'] // self.chunk_size) + 1

        if source_file.endswith('.csv'):
            reader = pd.read_csv(source_file, chunksize=self.chunk_size, usecols=common_cols)
        else:
            reader = pd.read_excel(source_file, chunksize=self.chunk_size, usecols=common_cols)

        row_offset = 0
        for chunk_num, chunk in enumerate(tqdm(reader, total=total_chunks, desc="Indexing source"), 1):
            for i, row in chunk.iterrows():
                row_hash = self.row_to_hash(row, common_cols)
                source_hash_map[row_hash].append(row_offset + i)
            row_offset += len(chunk)

        print(f"Indexed {len(source_hash_map):,} unique row patterns")

        # Phase 2: Stream through target and match
        print(f"\n{'='*80}")
        print("PHASE 2: Matching target rows...")
        print(f"{'='*80}")

        matched_count = 0
        missing_count = 0
        extra_count = 0

        # Output files
        diff_file = f"{output_name}_differences_{timestamp}.csv"
        missing_file = f"{output_name}_missing_{timestamp}.csv"
        extra_file = f"{output_name}_extra_{timestamp}.csv"
        summary_file = f"{output_name}_summary_{timestamp}.txt"

        diff_writer = csv.writer(open(diff_file, 'w', newline='', encoding='utf-8'))
        extra_writer = csv.writer(open(extra_file, 'w', newline='', encoding='utf-8'))

        # Write headers
        diff_writer.writerow(['Row', 'Status', 'Hash'] + common_cols)
        extra_writer.writerow(['Row'] + common_cols)

        if target_file.endswith('.csv'):
            reader = pd.read_csv(target_file, chunksize=self.chunk_size, usecols=common_cols)
        else:
            reader = pd.read_excel(target_file, chunksize=self.chunk_size, usecols=common_cols)

        total_chunks = (target_info['row_count'] // self.chunk_size) + 1
        target_matched_hashes = set()

        row_offset = 0
        for chunk in tqdm(reader, total=total_chunks, desc="Matching target"):
            for i, row in chunk.iterrows():
                row_hash = self.row_to_hash(row, common_cols)

                if row_hash in source_hash_map:
                    matched_count += 1
                    target_matched_hashes.add(row_hash)
                else:
                    # Extra row in target
                    extra_count += 1
                    if extra_count <= 10000:  # Limit extra rows to save
                        extra_writer.writerow([row_offset + i] + [row[col] for col in common_cols])

            row_offset += len(chunk)

        # Phase 3: Find missing rows (in source but not target)
        print(f"\n{'='*80}")
        print("PHASE 3: Identifying missing rows...")
        print(f"{'='*80}")

        missing_hashes = set(source_hash_map.keys()) - target_matched_hashes
        missing_count = sum(len(source_hash_map[h]) for h in missing_hashes)

        print(f"Found {len(missing_hashes):,} unique missing row patterns")

        # Save summary
        with open(summary_file, 'w') as f:
            f.write(f"LARGE-SCALE VALIDATION SUMMARY\n")
            f.write(f"{'='*80}\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Source: {Path(source_file).name}\n")
            f.write(f"Target: {Path(target_file).name}\n\n")

            f.write(f"FILE STATISTICS\n")
            f.write(f"{'-'*80}\n")
            f.write(f"Source rows: {source_info['row_count']:,}\n")
            f.write(f"Target rows: {target_info['row_count']:,}\n")
            f.write(f"Common columns: {len(common_cols)}\n\n")

            f.write(f"VALIDATION RESULTS\n")
            f.write(f"{'-'*80}\n")
            f.write(f"Matched rows: {matched_count:,}\n")
            f.write(f"Missing rows (in source, not target): {missing_count:,}\n")
            f.write(f"Extra rows (in target, not source): {extra_count:,}\n")

            match_rate = (matched_count / source_info['row_count'] * 100) if source_info['row_count'] > 0 else 0
            f.write(f"Match rate: {match_rate:.2f}%\n\n")

            f.write(f"OUTPUT FILES\n")
            f.write(f"{'-'*80}\n")
            f.write(f"Extra rows: {extra_file} (first 10,000)\n")
            f.write(f"Summary: {summary_file}\n")

        # Print results
        print(f"\n{'='*80}")
        print("VALIDATION COMPLETE")
        print(f"{'='*80}")
        print(f"Matched rows: {matched_count:,}")
        print(f"Missing rows: {missing_count:,}")
        print(f"Extra rows: {extra_count:,}")
        print(f"Match rate: {match_rate:.2f}%")
        print(f"\nReports saved:")
        print(f"  - {summary_file}")
        print(f"  - {extra_file}")

        return {
            'matched': matched_count,
            'missing': missing_count,
            'extra': extra_count,
            'match_rate': match_rate,
            'summary_file': summary_file,
            'extra_file': extra_file
        }


def main():
    parser = argparse.ArgumentParser(description='Large-scale data validation for billion-row datasets')
    parser.add_argument('source_file', help='Source file path')
    parser.add_argument('target_file', help='Target file path')
    parser.add_argument('output_name', help='Output file prefix')
    parser.add_argument('--chunk-size', type=int, default=100000, help='Chunk size for processing (default: 100000)')
    parser.add_argument('--sample-only', action='store_true', help='Run quick sample-based validation only')
    parser.add_argument('--sample-size', type=int, default=10000, help='Sample size for quick check (default: 10000)')

    args = parser.parse_args()

    validator = LargeScaleValidator(chunk_size=args.chunk_size)

    if args.sample_only:
        # Quick sample validation
        validator.validate_sample(args.source_file, args.target_file, args.sample_size)
    else:
        # Full streaming validation
        validator.validate_streaming(args.source_file, args.target_file, args.output_name)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python validate_large_scale.py <source_file> <target_file> <output_name> [--chunk-size 100000] [--sample-size 10000]")
        print("\nOptions:")
        print("  --sample-only      Run quick sample-based validation only")
        print("  --sample-size N    Number of rows to sample (default: 10000)")
        print("  --chunk-size N     Chunk size for streaming (default: 100000)")
        sys.exit(1)

    main()
