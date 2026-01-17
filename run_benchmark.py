#!/usr/bin/env python3
"""
Simple script to run IBF reconciliation benchmarks.

Usage:
    python run_benchmark.py
"""

import sys
import time
from test_ibf import BenchmarkReconciliation

def main():
    """Run benchmarks and display results."""
    print("=" * 80)
    print("Invertible Bloom Filter - Reconciliation Speed Benchmark")
    print("=" * 80)
    print()

    benchmark = BenchmarkReconciliation()

    # Run the comprehensive benchmark
    benchmark.test_benchmark_reconciliation_speed_summary()

    print("\n" + "=" * 80)
    print("Benchmark Complete!")
    print("=" * 80)


if __name__ == '__main__':
    main()
