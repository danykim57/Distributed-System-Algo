"""
Test suite for Invertible Bloom Filter with reconciliation benchmarks.

This module tests the IBF implementation and measures reconciliation performance
across different scenarios.
"""

import time
import random
import unittest
from typing import Set
from invertible_bloom_filter import InvertibleBloomFilter


class TestInvertibleBloomFilter(unittest.TestCase):
    """Unit tests for Invertible Bloom Filter."""

    def setUp(self):
        """Set up test fixtures."""
        self.ibf = InvertibleBloomFilter(size=100, hash_count=3, seed=42)

    def test_insert_and_membership(self):
        """Test basic insert operation."""
        items = [1, 2, 3, 4, 5]
        for item in items:
            self.ibf.insert(item)

        # Check that all items are in the item_map
        for item in items:
            item_id = self.ibf._get_item_id(item)
            self.assertIn(item_id, self.ibf.item_map)

    def test_delete(self):
        """Test delete operation."""
        items = [1, 2, 3, 4, 5]
        for item in items:
            self.ibf.insert(item)

        # Delete some items
        self.ibf.delete(2)
        self.ibf.delete(4)

        # Check that deleted items are removed from item_map
        self.assertNotIn(self.ibf._get_item_id(2), self.ibf.item_map)
        self.assertNotIn(self.ibf._get_item_id(4), self.ibf.item_map)

        # Check that other items are still there
        self.assertIn(self.ibf._get_item_id(1), self.ibf.item_map)
        self.assertIn(self.ibf._get_item_id(3), self.ibf.item_map)
        self.assertIn(self.ibf._get_item_id(5), self.ibf.item_map)

    def test_subtract_identical_ibfs(self):
        """Test subtracting two identical IBFs results in empty IBF."""
        items = [1, 2, 3, 4, 5]

        ibf1 = InvertibleBloomFilter(size=100, hash_count=3, seed=42)
        ibf2 = InvertibleBloomFilter(size=100, hash_count=3, seed=42)

        for item in items:
            ibf1.insert(item)
            ibf2.insert(item)

        diff = ibf1.subtract(ibf2)

        # All cells should be empty
        for cell in diff.cells:
            self.assertTrue(cell.is_empty())

    def test_subtract_disjoint_sets(self):
        """Test subtracting IBFs with completely different sets."""
        set1 = [1, 2, 3, 4, 5]
        set2 = [6, 7, 8, 9, 10]

        ibf1 = InvertibleBloomFilter(size=100, hash_count=3, seed=42)
        ibf2 = InvertibleBloomFilter(size=100, hash_count=3, seed=42)

        for item in set1:
            ibf1.insert(item)

        for item in set2:
            ibf2.insert(item)

        diff = ibf1.subtract(ibf2)

        # The diff should have items from both sets
        self.assertTrue(len(diff.item_map) > 0)

    def test_reconciliation_simple(self):
        """Test simple reconciliation between two sets."""
        set1 = {1, 2, 3, 4, 5}
        set2 = {3, 4, 5, 6, 7}

        ibf1 = InvertibleBloomFilter(size=100, hash_count=4, seed=42)
        ibf2 = InvertibleBloomFilter(size=100, hash_count=4, seed=42)

        for item in set1:
            ibf1.insert(item)

        for item in set2:
            ibf2.insert(item)

        success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)

        if success:
            # Convert item IDs back to items
            only_in_1_items = {ibf1.item_map.get(item_id, item_id) for item_id in only_in_1}
            only_in_2_items = {ibf2.item_map.get(item_id, item_id) for item_id in only_in_2}

            # Items only in set1
            expected_only_in_1 = set1 - set2  # {1, 2}
            # Items only in set2
            expected_only_in_2 = set2 - set1  # {6, 7}

            self.assertEqual(only_in_1_items, expected_only_in_1)
            self.assertEqual(only_in_2_items, expected_only_in_2)

    def test_reconciliation_empty_sets(self):
        """Test reconciliation with empty sets."""
        ibf1 = InvertibleBloomFilter(size=100, hash_count=3, seed=42)
        ibf2 = InvertibleBloomFilter(size=100, hash_count=3, seed=42)

        success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)

        self.assertTrue(success)
        self.assertEqual(len(only_in_1), 0)
        self.assertEqual(len(only_in_2), 0)


class BenchmarkReconciliation(unittest.TestCase):
    """Benchmark tests for IBF reconciliation performance."""

    def _create_sets_with_difference(self, base_size: int, diff_size: int) -> tuple:
        """Create two sets with a specified difference."""
        base_set = set(range(base_size))
        # Create set2 by removing some items and adding new ones
        set2 = base_set.copy()

        items_to_remove = random.sample(list(base_set), min(diff_size // 2, base_size))
        for item in items_to_remove:
            set2.remove(item)

        items_to_add = set(range(base_size, base_size + diff_size // 2))
        set2.update(items_to_add)

        return base_set, set2

    def _benchmark_reconciliation(self, set_size: int, diff_size: int, ibf_size: int, hash_count: int = 4):
        """Benchmark reconciliation for given parameters."""
        set1, set2 = self._create_sets_with_difference(set_size, diff_size)

        # Create IBFs
        ibf1 = InvertibleBloomFilter(size=ibf_size, hash_count=hash_count, seed=42)
        ibf2 = InvertibleBloomFilter(size=ibf_size, hash_count=hash_count, seed=42)

        # Insert items
        start_time = time.time()
        for item in set1:
            ibf1.insert(item)
        for item in set2:
            ibf2.insert(item)
        insert_time = time.time() - start_time

        # Perform reconciliation
        start_time = time.time()
        success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)
        reconcile_time = time.time() - start_time

        # Calculate actual differences
        actual_only_in_1 = set1 - set2
        actual_only_in_2 = set2 - set1

        return {
            'set_size': set_size,
            'diff_size': diff_size,
            'ibf_size': ibf_size,
            'hash_count': hash_count,
            'insert_time': insert_time,
            'reconcile_time': reconcile_time,
            'success': success,
            'expected_diff': len(actual_only_in_1) + len(actual_only_in_2),
            'decoded_diff': len(only_in_1) + len(only_in_2) if success else 0,
        }

    def test_benchmark_small_sets(self):
        """Benchmark reconciliation for small sets."""
        print("\n" + "=" * 80)
        print("BENCHMARK: Small Sets (100 items, 10 differences)")
        print("=" * 80)

        result = self._benchmark_reconciliation(
            set_size=100,
            diff_size=10,
            ibf_size=50,
            hash_count=4
        )

        self._print_result(result)

    def test_benchmark_medium_sets(self):
        """Benchmark reconciliation for medium sets."""
        print("\n" + "=" * 80)
        print("BENCHMARK: Medium Sets (1,000 items, 50 differences)")
        print("=" * 80)

        result = self._benchmark_reconciliation(
            set_size=1000,
            diff_size=50,
            ibf_size=200,
            hash_count=4
        )

        self._print_result(result)

    def test_benchmark_large_sets(self):
        """Benchmark reconciliation for large sets."""
        print("\n" + "=" * 80)
        print("BENCHMARK: Large Sets (10,000 items, 100 differences)")
        print("=" * 80)

        result = self._benchmark_reconciliation(
            set_size=10000,
            diff_size=100,
            ibf_size=500,
            hash_count=4
        )

        self._print_result(result)

    def test_benchmark_very_large_sets(self):
        """Benchmark reconciliation for very large sets."""
        print("\n" + "=" * 80)
        print("BENCHMARK: Very Large Sets (50,000 items, 200 differences)")
        print("=" * 80)

        result = self._benchmark_reconciliation(
            set_size=50000,
            diff_size=200,
            ibf_size=1000,
            hash_count=4
        )

        self._print_result(result)

    def test_benchmark_varying_differences(self):
        """Benchmark reconciliation with varying number of differences."""
        print("\n" + "=" * 80)
        print("BENCHMARK: Varying Differences (1,000 items)")
        print("=" * 80)

        diff_sizes = [10, 50, 100, 200, 500]

        for diff_size in diff_sizes:
            # IBF size should be proportional to expected difference
            ibf_size = diff_size * 3

            result = self._benchmark_reconciliation(
                set_size=1000,
                diff_size=diff_size,
                ibf_size=ibf_size,
                hash_count=4
            )

            print(f"\nDifference size: {diff_size}")
            self._print_result(result)

    def test_benchmark_varying_hash_functions(self):
        """Benchmark reconciliation with varying number of hash functions."""
        print("\n" + "=" * 80)
        print("BENCHMARK: Varying Hash Functions (1,000 items, 50 differences)")
        print("=" * 80)

        hash_counts = [3, 4, 5, 6]

        for hash_count in hash_counts:
            result = self._benchmark_reconciliation(
                set_size=1000,
                diff_size=50,
                ibf_size=200,
                hash_count=hash_count
            )

            print(f"\nHash functions: {hash_count}")
            self._print_result(result)

    def test_benchmark_reconciliation_speed_summary(self):
        """Comprehensive speed benchmark with various scenarios."""
        print("\n" + "=" * 80)
        print("COMPREHENSIVE RECONCILIATION SPEED BENCHMARK")
        print("=" * 80)

        scenarios = [
            (100, 10, 50, 4, "Tiny"),
            (500, 25, 100, 4, "Small"),
            (1000, 50, 200, 4, "Medium"),
            (5000, 100, 400, 4, "Large"),
            (10000, 200, 800, 4, "Very Large"),
            (20000, 500, 2000, 4, "Huge"),
        ]

        results = []

        for set_size, diff_size, ibf_size, hash_count, label in scenarios:
            result = self._benchmark_reconciliation(set_size, diff_size, ibf_size, hash_count)
            result['label'] = label
            results.append(result)

        # Print summary table
        print("\n" + "-" * 100)
        print(f"{'Label':<12} {'Set Size':<10} {'Diff':<8} {'IBF Size':<10} {'Insert(ms)':<12} {'Reconcile(ms)':<15} {'Success':<8}")
        print("-" * 100)

        for result in results:
            print(f"{result['label']:<12} {result['set_size']:<10} {result['diff_size']:<8} "
                  f"{result['ibf_size']:<10} {result['insert_time']*1000:<12.2f} "
                  f"{result['reconcile_time']*1000:<15.2f} {str(result['success']):<8}")

        print("-" * 100)

        # Calculate and print statistics
        total_insert_time = sum(r['insert_time'] for r in results)
        total_reconcile_time = sum(r['reconcile_time'] for r in results)
        avg_reconcile_time = total_reconcile_time / len(results)

        print(f"\nTotal insert time: {total_insert_time*1000:.2f} ms")
        print(f"Total reconciliation time: {total_reconcile_time*1000:.2f} ms")
        print(f"Average reconciliation time: {avg_reconcile_time*1000:.2f} ms")
        print(f"Success rate: {sum(1 for r in results if r['success'])}/{len(results)}")

    def _print_result(self, result: dict):
        """Print benchmark result in a readable format."""
        print(f"  Set size: {result['set_size']:,}")
        print(f"  Difference size: {result['diff_size']:,}")
        print(f"  IBF size: {result['ibf_size']:,}")
        print(f"  Hash functions: {result['hash_count']}")
        print(f"  Insert time: {result['insert_time']*1000:.4f} ms")
        print(f"  Reconciliation time: {result['reconcile_time']*1000:.4f} ms")
        print(f"  Success: {result['success']}")
        if result['success']:
            print(f"  Expected differences: {result['expected_diff']}")
            print(f"  Decoded differences: {result['decoded_diff']}")
            accuracy = (result['decoded_diff'] / result['expected_diff'] * 100) if result['expected_diff'] > 0 else 100
            print(f"  Accuracy: {accuracy:.2f}%")


def run_benchmarks():
    """Run all benchmarks."""
    # Create a test suite with only benchmark tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(BenchmarkReconciliation)

    # Run the benchmarks
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)


def run_all_tests():
    """Run all tests including unit tests and benchmarks."""
    unittest.main(verbosity=2)


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == '--benchmark':
        # Remove the --benchmark argument so unittest doesn't see it
        sys.argv.pop(1)
        run_benchmarks()
    else:
        run_all_tests()
