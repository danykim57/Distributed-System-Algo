# Invertible Bloom Filter (IBF) Implementation

A Python implementation of Invertible Bloom Filter, a probabilistic data structure designed for efficient set reconciliation in distributed systems.

## Overview

An Invertible Bloom Filter (IBF) extends the traditional Bloom Filter with the ability to:
- List all elements in the set
- Support deletion operations
- Compute set differences efficiently
- Reconcile sets between distributed nodes

This makes IBFs particularly useful for distributed systems where you need to efficiently find and synchronize differences between datasets on different nodes.

## Features

- **Fast Reconciliation**: Reconcile sets in milliseconds even for large datasets
- **Set Difference Computation**: Find symmetric differences between two sets
- **Configurable Parameters**: Adjust size and hash functions for your use case
- **Memory Efficient**: Uses XOR operations for compact storage

## Installation

No external dependencies required! Just Python 3.6+

```bash
# Clone the repository
git clone <repository-url>
cd Distributed-System-Algo
```

## Quick Start

```python
from invertible_bloom_filter import InvertibleBloomFilter

# Create two IBFs with the same parameters
ibf1 = InvertibleBloomFilter(size=100, hash_count=4)
ibf2 = InvertibleBloomFilter(size=100, hash_count=4)

# Node 1 has items {1, 2, 3, 4, 5}
for item in [1, 2, 3, 4, 5]:
    ibf1.insert(item)

# Node 2 has items {3, 4, 5, 6, 7}
for item in [3, 4, 5, 6, 7]:
    ibf2.insert(item)

# Reconcile: Find what's different
success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)

if success:
    print(f"Items only in set 1: {only_in_1}")  # {1, 2}
    print(f"Items only in set 2: {only_in_2}")  # {6, 7}
```

## API Reference

### InvertibleBloomFilter

#### Constructor

```python
InvertibleBloomFilter(size: int, hash_count: int = 3, seed: int = 42)
```

**Parameters:**
- `size`: Number of cells in the filter (should be proportional to expected difference size)
- `hash_count`: Number of hash functions to use (3-6 recommended)
- `seed`: Random seed for reproducible hash functions

**Rule of thumb:** Use `size = expected_difference * 3` for good success rates.

#### Methods

**insert(item: Any) -> None**
- Insert an item into the IBF
- Item can be any hashable type (int, string, tuple, etc.)

**delete(item: Any) -> None**
- Remove an item from the IBF
- Must have been previously inserted

**subtract(other: InvertibleBloomFilter) -> InvertibleBloomFilter**
- Compute the difference between two IBFs
- Returns a new IBF representing the symmetric difference
- Both IBFs must have the same size and hash_count

**reconcile(other: InvertibleBloomFilter) -> Tuple[bool, Set, Set]**
- Find differences between this IBF and another
- Returns: (success, items_only_in_self, items_only_in_other)
- success=True if decoding was successful, False otherwise

**list_entries() -> Tuple[bool, Set, Set]**
- Extract all entries from the IBF
- Returns: (success, positive_set, negative_set)
- Used internally by reconcile()

## Performance Benchmarks

Run the benchmarks to see reconciliation speed on your machine:

```bash
# Run all benchmarks
python3 run_benchmark.py

# Or run specific benchmark tests
python3 -m unittest test_ibf.BenchmarkReconciliation.test_benchmark_small_sets -v
```

### Sample Results

On a typical modern machine:

| Scenario | Set Size | Differences | IBF Size | Insert Time | Reconcile Time | Success |
|----------|----------|-------------|----------|-------------|----------------|---------|
| Tiny     | 100      | 10          | 50       | 1.26 ms     | 0.17 ms        | ✓       |
| Small    | 500      | 25          | 100      | 6.05 ms     | 0.46 ms        | ✓       |
| Medium   | 1,000    | 50          | 200      | 11.79 ms    | 0.81 ms        | ✓       |
| Large    | 5,000    | 100         | 400      | 61.79 ms    | 1.46 ms        | ✗       |
| Very Large | 10,000  | 200         | 800      | 121.75 ms   | 3.20 ms        | ✓       |
| Huge     | 20,000   | 500         | 2,000    | 245.62 ms   | 8.59 ms        | ✓       |

**Key Observations:**
- Reconciliation is extremely fast (milliseconds even for large sets)
- Success rate depends on IBF size relative to difference size
- Larger IBF size = higher success rate but more memory

## Testing

Run the full test suite:

```bash
# Run all tests
python3 -m unittest test_ibf -v

# Run only unit tests
python3 -m unittest test_ibf.TestInvertibleBloomFilter -v

# Run only benchmarks
python3 test_ibf.py --benchmark
```

## Use Cases

### 1. Distributed Database Synchronization
```python
# Node A and Node B both maintain a dataset
# They want to sync efficiently

# Node A sends its IBF to Node B
ibf_a = create_ibf_from_database(db_a)
ibf_b = create_ibf_from_database(db_b)

# Node B reconciles
success, missing_in_b, missing_in_a = ibf_b.reconcile(ibf_a)

# Now Node B knows exactly what to request from Node A
# and what to send to Node A
```

### 2. File Synchronization
```python
# Sync files between two directories
local_ibf = InvertibleBloomFilter(size=1000, hash_count=4)
remote_ibf = InvertibleBloomFilter(size=1000, hash_count=4)

# Insert file hashes
for file in local_files:
    local_ibf.insert(hash(file))

# Reconcile to find differences
success, local_only, remote_only = local_ibf.reconcile(remote_ibf)
```

### 3. Cache Synchronization
```python
# Keep distributed caches in sync
cache1_ibf = InvertibleBloomFilter(size=500, hash_count=4)
cache2_ibf = InvertibleBloomFilter(size=500, hash_count=4)

# Periodically reconcile to find cache mismatches
success, in_cache1, in_cache2 = cache1_ibf.reconcile(cache2_ibf)
```

## How It Works

1. **Cell Structure**: Each cell contains:
   - `count`: Number of items hashed to this cell
   - `id_sum`: XOR of all item IDs
   - `hash_sum`: XOR of all item hashes

2. **Insertion**: Hash item to k cells, update count/sums

3. **Subtraction**: XOR operation between corresponding cells

4. **Decoding**: Iteratively find "pure" cells (count=±1) and peel them off

5. **Reconciliation**: Subtract IBFs and decode the result

## Limitations

- **Success is probabilistic**: Decoding may fail if IBF is too small
- **Memory overhead**: Needs to store item mappings for reconstruction
- **Not suitable for**: Very large differences (use other sync protocols)

## Configuration Guidelines

### Choosing IBF Size

- **Small differences** (< 100): `size = difference * 2`
- **Medium differences** (100-1000): `size = difference * 3`
- **Large differences** (> 1000): `size = difference * 4`

### Choosing Hash Count

- **k=3**: Fast, but lower success rate
- **k=4**: Good balance (recommended)
- **k=5-6**: Higher success rate, more computation

## References

- Eppstein, D., Goodrich, M. T., Uyeda, F., & Varghese, G. (2011). "What's the Difference? Efficient Set Reconciliation without Prior Context." ACM SIGCOMM Computer Communication Review.

## License

This implementation is provided as-is for educational and research purposes.

## Contributing

Feel free to submit issues and enhancement requests!
