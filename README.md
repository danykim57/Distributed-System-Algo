# Distributed-System-Algo

A collection of distributed system algorithms and data structures implemented in Python.

## Implementations

### Invertible Bloom Filter (IBF)

A high-performance implementation of Invertible Bloom Filter for efficient set reconciliation in distributed systems.

**Features:**
- Fast reconciliation (milliseconds even for 20,000+ items)
- Configurable size and hash functions
- Support for insert, delete, and set difference operations
- Comprehensive test suite with performance benchmarks

**Files:**
- `invertible_bloom_filter.py` - Main IBF implementation
- `test_ibf.py` - Unit tests and benchmarks
- `example_usage.py` - Practical usage examples
- `run_benchmark.py` - Quick benchmark runner
- `IBF_README.md` - Detailed documentation

**Quick Start:**
```python
from invertible_bloom_filter import InvertibleBloomFilter

# Create IBFs for two nodes
ibf1 = InvertibleBloomFilter(size=100, hash_count=4)
ibf2 = InvertibleBloomFilter(size=100, hash_count=4)

# Insert items
for item in [1, 2, 3, 4, 5]:
    ibf1.insert(item)
for item in [3, 4, 5, 6, 7]:
    ibf2.insert(item)

# Reconcile to find differences
success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)
```

**Run Tests:**
```bash
# Run all tests
python3 -m unittest test_ibf -v

# Run benchmarks
python3 run_benchmark.py

# Run examples
python3 example_usage.py
```

See [IBF_README.md](IBF_README.md) for detailed documentation.

## Performance

Sample reconciliation benchmarks:

| Set Size | Differences | Reconcile Time |
|----------|-------------|----------------|
| 100      | 10          | 0.17 ms        |
| 1,000    | 50          | 0.81 ms        |
| 10,000   | 200         | 3.20 ms        |
| 20,000   | 500         | 8.59 ms        |

## Requirements

- Python 3.6+
- No external dependencies

## License

This project is provided for educational and research purposes.