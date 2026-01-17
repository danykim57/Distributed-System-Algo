#!/usr/bin/env python3
"""
Example usage of Invertible Bloom Filter for set reconciliation.

This file demonstrates various practical use cases of the IBF implementation.
"""

from invertible_bloom_filter import InvertibleBloomFilter
import random
import time


def example_basic_reconciliation():
    """Basic example: Reconcile two simple sets."""
    print("=" * 80)
    print("Example 1: Basic Set Reconciliation")
    print("=" * 80)

    # Create two IBFs
    ibf1 = InvertibleBloomFilter(size=50, hash_count=4, seed=42)
    ibf2 = InvertibleBloomFilter(size=50, hash_count=4, seed=42)

    # Set 1: {1, 2, 3, 4, 5}
    set1 = {1, 2, 3, 4, 5}
    print(f"Set 1: {set1}")
    for item in set1:
        ibf1.insert(item)

    # Set 2: {3, 4, 5, 6, 7}
    set2 = {3, 4, 5, 6, 7}
    print(f"Set 2: {set2}")
    for item in set2:
        ibf2.insert(item)

    # Reconcile
    success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)

    print(f"\nReconciliation Success: {success}")
    if success:
        # Convert IDs back to items
        only_in_1_items = {ibf1.item_map.get(item_id, item_id) for item_id in only_in_1}
        only_in_2_items = {ibf2.item_map.get(item_id, item_id) for item_id in only_in_2}

        print(f"Items only in Set 1: {only_in_1_items}")
        print(f"Items only in Set 2: {only_in_2_items}")
        print(f"Expected: Set1-Set2 = {set1 - set2}, Set2-Set1 = {set2 - set1}")
    print()


def example_distributed_database():
    """Example: Synchronizing distributed databases."""
    print("=" * 80)
    print("Example 2: Distributed Database Synchronization")
    print("=" * 80)

    # Simulate two database nodes with mostly overlapping data
    print("Simulating two database nodes with 90% overlap...\n")

    # Node A: 100 records
    db_a_records = set(range(100))

    # Node B: Same 100 records, but 10 different ones
    db_b_records = set(range(10, 110))

    print(f"Node A has {len(db_a_records)} records")
    print(f"Node B has {len(db_b_records)} records")
    print(f"Actual difference: {len(db_a_records.symmetric_difference(db_b_records))} records\n")

    # Create IBFs for both nodes
    ibf_a = InvertibleBloomFilter(size=60, hash_count=4, seed=42)
    ibf_b = InvertibleBloomFilter(size=60, hash_count=4, seed=42)

    # Populate IBFs
    for record in db_a_records:
        ibf_a.insert(f"record_{record}")

    for record in db_b_records:
        ibf_b.insert(f"record_{record}")

    # Reconcile
    start_time = time.time()
    success, missing_in_b, missing_in_a = ibf_a.reconcile(ibf_b)
    reconcile_time = (time.time() - start_time) * 1000

    print(f"Reconciliation completed in {reconcile_time:.4f} ms")
    print(f"Success: {success}")

    if success:
        # Convert IDs back to record names
        missing_in_b_items = {ibf_a.item_map.get(item_id, item_id) for item_id in missing_in_b}
        missing_in_a_items = {ibf_b.item_map.get(item_id, item_id) for item_id in missing_in_a}

        print(f"Records Node A has that Node B needs: {len(missing_in_b_items)}")
        print(f"Records Node B has that Node A needs: {len(missing_in_a_items)}")
        print(f"\nNode B needs: {sorted(list(missing_in_b_items)[:5])} ...")
        print(f"Node A needs: {sorted(list(missing_in_a_items)[:5])} ...")
    print()


def example_file_sync():
    """Example: File synchronization between directories."""
    print("=" * 80)
    print("Example 3: File Synchronization")
    print("=" * 80)

    # Simulate local and remote directory file lists
    local_files = [f"file_{i}.txt" for i in range(50)]
    remote_files = [f"file_{i}.txt" for i in range(45, 95)]

    print(f"Local directory: {len(local_files)} files")
    print(f"Remote directory: {len(remote_files)} files\n")

    # Create IBFs
    local_ibf = InvertibleBloomFilter(size=100, hash_count=4, seed=42)
    remote_ibf = InvertibleBloomFilter(size=100, hash_count=4, seed=42)

    # Populate with file names
    for file in local_files:
        local_ibf.insert(file)

    for file in remote_files:
        remote_ibf.insert(file)

    # Find differences
    success, local_only, remote_only = local_ibf.reconcile(remote_ibf)

    print(f"Reconciliation Success: {success}")
    if success:
        # Convert IDs back to file names
        local_only_files = {local_ibf.item_map.get(item_id, item_id) for item_id in local_only}
        remote_only_files = {remote_ibf.item_map.get(item_id, item_id) for item_id in remote_only}

        print(f"\nFiles to upload to remote: {len(local_only_files)}")
        print(f"Sample: {sorted(list(local_only_files))[:5]}")
        print(f"\nFiles to download from remote: {len(remote_only_files)}")
        print(f"Sample: {sorted(list(remote_only_files))[:5]}")
    print()


def example_large_scale():
    """Example: Large-scale reconciliation performance."""
    print("=" * 80)
    print("Example 4: Large-Scale Reconciliation (10,000 items)")
    print("=" * 80)

    # Create large datasets
    set_size = 10000
    difference_size = 200

    print(f"Creating sets with {set_size:,} items each...")
    print(f"Expected difference: ~{difference_size} items\n")

    # Set 1
    set1 = set(range(set_size))

    # Set 2: remove some items and add new ones
    set2 = set1.copy()
    items_to_remove = random.sample(list(set2), difference_size // 2)
    for item in items_to_remove:
        set2.remove(item)
    items_to_add = set(range(set_size, set_size + difference_size // 2))
    set2.update(items_to_add)

    # Create IBFs (size should be ~3x expected difference)
    ibf_size = difference_size * 4
    ibf1 = InvertibleBloomFilter(size=ibf_size, hash_count=4, seed=42)
    ibf2 = InvertibleBloomFilter(size=ibf_size, hash_count=4, seed=42)

    # Insert items
    print("Populating IBFs...")
    start_time = time.time()
    for item in set1:
        ibf1.insert(item)
    for item in set2:
        ibf2.insert(item)
    insert_time = (time.time() - start_time) * 1000

    print(f"Insertion time: {insert_time:.2f} ms\n")

    # Reconcile
    print("Reconciling...")
    start_time = time.time()
    success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)
    reconcile_time = (time.time() - start_time) * 1000

    print(f"Reconciliation time: {reconcile_time:.2f} ms")
    print(f"Success: {success}\n")

    if success:
        actual_diff = len(set1.symmetric_difference(set2))
        decoded_diff = len(only_in_1) + len(only_in_2)
        print(f"Actual difference: {actual_diff}")
        print(f"Decoded difference: {decoded_diff}")
        print(f"Accuracy: {(decoded_diff / actual_diff * 100) if actual_diff > 0 else 100:.2f}%")

    print(f"\nPerformance: {reconcile_time:.2f} ms for {set_size:,} items")
    print()


def example_string_items():
    """Example: Reconciling sets of strings."""
    print("=" * 80)
    print("Example 5: String Items (User IDs)")
    print("=" * 80)

    # Node 1: Users logged in to server 1
    server1_users = {"alice@example.com", "bob@example.com", "charlie@example.com",
                     "david@example.com", "eve@example.com"}

    # Node 2: Users logged in to server 2
    server2_users = {"charlie@example.com", "david@example.com", "eve@example.com",
                     "frank@example.com", "grace@example.com"}

    print(f"Server 1 users: {server1_users}")
    print(f"Server 2 users: {server2_users}\n")

    # Create IBFs
    ibf1 = InvertibleBloomFilter(size=20, hash_count=4, seed=42)
    ibf2 = InvertibleBloomFilter(size=20, hash_count=4, seed=42)

    # Insert users
    for user in server1_users:
        ibf1.insert(user)

    for user in server2_users:
        ibf2.insert(user)

    # Reconcile
    success, only_in_1, only_in_2 = ibf1.reconcile(ibf2)

    print(f"Reconciliation Success: {success}")
    if success:
        # Convert IDs back to emails
        only_in_1_users = {ibf1.item_map.get(item_id, item_id) for item_id in only_in_1}
        only_in_2_users = {ibf2.item_map.get(item_id, item_id) for item_id in only_in_2}

        print(f"Users only on Server 1: {only_in_1_users}")
        print(f"Users only on Server 2: {only_in_2_users}")
    print()


def main():
    """Run all examples."""
    print("\nInvertible Bloom Filter - Usage Examples\n")

    example_basic_reconciliation()
    example_distributed_database()
    example_file_sync()
    example_string_items()
    example_large_scale()

    print("=" * 80)
    print("All examples completed!")
    print("=" * 80)


if __name__ == '__main__':
    main()
