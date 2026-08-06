"""
Performance Benchmarking for Enterprise Validation v2

Tests scalability from 1K to 500K rows
"""

import pandas as pd
import numpy as np
import time
from audit_framework_v2 import EnterpriseValidator, ValidationConfig

def create_dataset(n_rows, n_cols=10):
    """Create test dataset"""
    np.random.seed(42)
    data = {}
    for i in range(n_cols):
        if i < 5:
            # Numeric columns
            data[f'num_{i}'] = np.random.randint(0, 1000, n_rows)
        else:
            # String columns
            data[f'str_{i}'] = [f'Value_{np.random.randint(0, 100)}' for _ in range(n_rows)]

    return pd.DataFrame(data)

def benchmark(n_rows, config_mode='default'):
    """Run benchmark for given row count"""
    print(f"\n{'='*80}")
    print(f"BENCHMARK: {n_rows:,} rows ({config_mode} mode)")
    print(f"{'='*80}")

    # Create datasets
    print(f"Creating datasets...")
    source = create_dataset(n_rows)

    # Shuffle 95%, change 3%, add 1%, remove 1%
    shuffled_indices = np.random.choice(n_rows, size=int(n_rows * 0.95), replace=False)
    target = source.iloc[shuffled_indices].sample(frac=1.0).reset_index(drop=True)

    # Change 3% for warning matches
    change_count = int(len(target) * 0.03)
    if change_count > 0:
        change_indices = np.random.choice(len(target), size=change_count, replace=False)
        for idx in change_indices:
            target.loc[idx, 'str_5'] = target.loc[idx, 'str_5'].lower()

    # Add 1% extra
    extra_count = int(n_rows * 0.01)
    if extra_count > 0:
        extra = create_dataset(extra_count)
        target = pd.concat([target, extra], ignore_index=True)

    print(f"Source: {len(source):,} rows")
    print(f"Target: {len(target):,} rows")

    # Get config
    if config_mode == 'default':
        config = ValidationConfig.default()
    elif config_mode == 'fast':
        config = ValidationConfig.high_performance()
    elif config_mode == 'strict':
        config = ValidationConfig.strict_audit()
    else:
        config = ValidationConfig.default()

    # Run validation
    print(f"\nRunning validation...")
    start = time.time()

    validator = EnterpriseValidator(source, target, config)
    result = validator.validate()

    elapsed = time.time() - start

    # Results
    print(f"\n[RESULTS]")
    print(f"  Duration: {elapsed:.2f}s")
    print(f"  Throughput: {result.stats['rows_per_second']:,} rows/sec")
    print(f"  Exact matches: {result.stats['exact_matches']:,}")
    print(f"  Warning matches: {result.stats['warning_matches']:,}")
    print(f"  Missing: {result.stats['missing_rows']:,}")
    print(f"  Extra: {result.stats['extra_rows']:,}")
    print(f"  Validation: {result.stats['validation_percentage']:.1f}%")

    return {
        'rows': n_rows,
        'mode': config_mode,
        'duration': elapsed,
        'throughput': result.stats['rows_per_second'],
        'validation_pct': result.stats['validation_percentage']
    }

if __name__ == '__main__':
    print("="*80)
    print("ENTERPRISE VALIDATION v2 - PERFORMANCE BENCHMARKS")
    print("="*80)

    benchmarks = []

    # Test different row counts with fast mode
    for n_rows in [1_000, 5_000, 10_000, 50_000, 100_000]:
        try:
            result = benchmark(n_rows, 'fast')
            benchmarks.append(result)
        except Exception as e:
            print(f"[ERROR] {n_rows:,} rows: {str(e)}")

    # Test 50K with different modes
    print(f"\n{'='*80}")
    print("MODE COMPARISON (50K rows)")
    print(f"{'='*80}")

    for mode in ['default', 'fast', 'strict']:
        try:
            result = benchmark(50_000, mode)
            benchmarks.append(result)
        except Exception as e:
            print(f"[ERROR] {mode} mode: {str(e)}")

    # Summary table
    print(f"\n{'='*80}")
    print("PERFORMANCE SUMMARY")
    print(f"{'='*80}")
    print(f"{'Rows':<12} {'Mode':<10} {'Duration':<12} {'Throughput':<15} {'Validation':<12}")
    print(f"{'-'*80}")

    for b in benchmarks:
        print(f"{b['rows']:>10,}  {b['mode']:<10} {b['duration']:>10.2f}s  {b['throughput']:>12,}/s  {b['validation_pct']:>10.1f}%")

    print(f"{'='*80}")

    # Check if we meet target (1M rows in 60s)
    if benchmarks:
        # Estimate based on 100K benchmark
        largest = max(benchmarks, key=lambda x: x['rows'])
        extrapolated_1m = (1_000_000 / largest['rows']) * largest['duration']
        print(f"\n[PROJECTION]")
        print(f"  Based on {largest['rows']:,} rows in {largest['duration']:.2f}s")
        print(f"  Estimated 1M rows: {extrapolated_1m:.1f}s")
        if extrapolated_1m <= 60:
            print(f"  ✅ MEETS TARGET (<60s for 1M rows)")
        else:
            print(f"  ⚠️  Above target ({extrapolated_1m:.1f}s vs 60s)")
