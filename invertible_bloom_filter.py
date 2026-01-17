"""
Invertible Bloom Filter Implementation

An Invertible Bloom Filter (IBF) is a probabilistic data structure that supports
set reconciliation. Unlike traditional Bloom Filters, IBFs can:
1. List all elements in the set (with some probability of failure)
2. Support deletion
3. Compute set differences for reconciliation

Reference: "What's the Difference? Efficient Set Reconciliation without Prior Context"
by Eppstein et al.
"""

import hashlib
import random
from typing import Any, Optional, Set, Tuple, List


class IBFCell:
    """
    A single cell in the Invertible Bloom Filter.

    Each cell contains:
    - count: number of items hashed to this cell
    - id_sum: XOR of all item identifiers hashed to this cell
    - hash_sum: XOR of all item hashes hashed to this cell
    """

    def __init__(self):
        self.count = 0
        self.id_sum = 0
        self.hash_sum = 0

    def __add__(self, other: 'IBFCell') -> 'IBFCell':
        """Add two cells (for union operation)."""
        result = IBFCell()
        result.count = self.count + other.count
        result.id_sum = self.id_sum ^ other.id_sum
        result.hash_sum = self.hash_sum ^ other.hash_sum
        return result

    def __sub__(self, other: 'IBFCell') -> 'IBFCell':
        """Subtract two cells (for difference operation)."""
        result = IBFCell()
        result.count = self.count - other.count
        result.id_sum = self.id_sum ^ other.id_sum
        result.hash_sum = self.hash_sum ^ other.hash_sum
        return result

    def is_pure(self) -> bool:
        """Check if this cell contains exactly one item (count = ±1)."""
        return abs(self.count) == 1

    def is_empty(self) -> bool:
        """Check if this cell is empty."""
        return self.count == 0 and self.id_sum == 0 and self.hash_sum == 0


class InvertibleBloomFilter:
    """
    Invertible Bloom Filter for set reconciliation.

    Args:
        size: Number of cells in the filter
        hash_count: Number of hash functions to use
        seed: Random seed for hash functions
    """

    def __init__(self, size: int, hash_count: int = 3, seed: int = 42):
        self.size = size
        self.hash_count = hash_count
        self.seed = seed
        self.cells = [IBFCell() for _ in range(size)]
        self.item_map = {}  # Maps item_id to original item for reconstruction

        # Generate seeds for multiple hash functions
        random.seed(seed)
        self.hash_seeds = [random.randint(0, 2**32 - 1) for _ in range(hash_count)]

    def _hash_item(self, item: Any, seed: int) -> int:
        """Hash an item with a given seed to get a cell index."""
        item_bytes = str(item).encode('utf-8')
        h = hashlib.sha256(seed.to_bytes(4, 'big') + item_bytes)
        return int.from_bytes(h.digest()[:4], 'big') % self.size

    def _get_item_id(self, item: Any) -> int:
        """Get a unique identifier for an item."""
        item_bytes = str(item).encode('utf-8')
        h = hashlib.sha256(item_bytes)
        return int.from_bytes(h.digest()[:8], 'big')

    def _get_item_hash(self, item: Any) -> int:
        """Get a hash value for an item (different from ID)."""
        item_bytes = str(item).encode('utf-8')
        h = hashlib.sha256(b'hash_' + item_bytes)
        return int.from_bytes(h.digest()[:8], 'big')

    def insert(self, item: Any) -> None:
        """Insert an item into the IBF."""
        item_id = self._get_item_id(item)
        item_hash = self._get_item_hash(item)
        self.item_map[item_id] = item

        for seed in self.hash_seeds:
            idx = self._hash_item(item, seed)
            self.cells[idx].count += 1
            self.cells[idx].id_sum ^= item_id
            self.cells[idx].hash_sum ^= item_hash

    def delete(self, item: Any) -> None:
        """Delete an item from the IBF."""
        item_id = self._get_item_id(item)
        item_hash = self._get_item_hash(item)
        if item_id in self.item_map:
            del self.item_map[item_id]

        for seed in self.hash_seeds:
            idx = self._hash_item(item, seed)
            self.cells[idx].count -= 1
            self.cells[idx].id_sum ^= item_id
            self.cells[idx].hash_sum ^= item_hash

    def subtract(self, other: 'InvertibleBloomFilter') -> 'InvertibleBloomFilter':
        """
        Subtract another IBF from this one.

        This is the key operation for set reconciliation. The result contains
        the symmetric difference of the two sets.

        Args:
            other: Another IBF with the same parameters

        Returns:
            A new IBF representing the difference
        """
        if self.size != other.size or self.hash_count != other.hash_count:
            raise ValueError("IBFs must have the same size and hash_count")

        result = InvertibleBloomFilter(self.size, self.hash_count, self.seed)
        for i in range(self.size):
            result.cells[i] = self.cells[i] - other.cells[i]

        # Merge item maps from both IBFs
        result.item_map = {**self.item_map, **other.item_map}

        return result

    def list_entries(self) -> Tuple[bool, Set[Any], Set[Any]]:
        """
        Extract all entries from the IBF.

        Returns:
            Tuple of (success, positive_set, negative_set)
            - success: True if decoding was successful
            - positive_set: Items in this IBF but not in the subtracted IBF
            - negative_set: Items in the subtracted IBF but not in this one
        """
        # Create a copy of cells to work with
        cells_copy = [IBFCell() for _ in range(self.size)]
        for i in range(self.size):
            cells_copy[i].count = self.cells[i].count
            cells_copy[i].id_sum = self.cells[i].id_sum
            cells_copy[i].hash_sum = self.cells[i].hash_sum

        positive_items = set()
        negative_items = set()

        # Iteratively peel off pure cells
        changed = True
        iterations = 0
        max_iterations = self.size * 10  # Prevent infinite loops

        while changed and iterations < max_iterations:
            changed = False
            iterations += 1

            for i in range(self.size):
                if cells_copy[i].is_pure():
                    # Extract the item
                    item_id = cells_copy[i].id_sum
                    item_hash = cells_copy[i].hash_sum

                    # Verify the item is valid
                    if not self._verify_item(item_id, item_hash):
                        return False, set(), set()

                    # Determine if it's positive or negative
                    if cells_copy[i].count > 0:
                        positive_items.add(item_id)
                    else:
                        negative_items.add(item_id)

                    # Remove this item from all cells it hashes to
                    self._remove_item_from_cells(cells_copy, item_id, item_hash,
                                                 cells_copy[i].count > 0)
                    changed = True

        # Check if all cells are empty (successful decoding)
        success = all(cell.is_empty() for cell in cells_copy)

        return success, positive_items, negative_items

    def _verify_item(self, item_id: int, item_hash: int) -> bool:
        """
        Verify that the item_id and item_hash are consistent.

        This is a basic check. In a real implementation, you might want
        to store the actual items or have a more sophisticated verification.
        """
        # For this implementation, we just check they're not both zero
        return item_id != 0 or item_hash != 0

    def _remove_item_from_cells(self, cells: List[IBFCell], item_id: int,
                                item_hash: int, is_positive: bool) -> None:
        """Remove an item from all cells it hashes to."""
        # Get the original item from the item_map
        if item_id not in self.item_map:
            # If we can't find the item, we can't remove it properly
            # Just clear cells that match
            for i in range(len(cells)):
                if cells[i].id_sum == item_id and cells[i].hash_sum == item_hash and cells[i].is_pure():
                    cells[i].count = 0
                    cells[i].id_sum = 0
                    cells[i].hash_sum = 0
            return

        item = self.item_map[item_id]
        delta = 1 if is_positive else -1

        # Remove the item from all cells it hashes to
        for seed in self.hash_seeds:
            idx = self._hash_item(item, seed)
            cells[idx].count -= delta
            cells[idx].id_sum ^= item_id
            cells[idx].hash_sum ^= item_hash

    def reconcile(self, other: 'InvertibleBloomFilter') -> Tuple[bool, Set[Any], Set[Any]]:
        """
        Reconcile with another IBF to find the differences.

        Args:
            other: Another IBF to reconcile with

        Returns:
            Tuple of (success, items_only_in_self, items_only_in_other)
        """
        diff = self.subtract(other)
        return diff.list_entries()

    def __len__(self) -> int:
        """Return the number of cells in the IBF."""
        return self.size

    def __str__(self) -> str:
        """String representation of the IBF."""
        non_empty = sum(1 for cell in self.cells if not cell.is_empty())
        return f"IBF(size={self.size}, hash_count={self.hash_count}, non_empty_cells={non_empty})"
