"""
Resume dataset creation from current progress with FAST batch writing.

This script:
1. Counts how many pairs are already written to train.txt
2. Regenerates pairs (same seed = same order)
3. Skips pairs already written to train.txt
4. Continues writing train.txt with FAST batch writes
5. Writes test.txt and valid.txt with FAST batch writes

This preserves all progress and speeds up the remaining work.
"""

import csv
import os
import random
from collections import defaultdict
from itertools import combinations

# Same seed for reproducibility (same order as original)
random.seed(42)

# Batch size for fast writing
WRITE_BATCH_SIZE = 10000  # Write 10k lines at a time


def format_entry(row):
    """Convert a CSV row to Ditto COL VAL format (same as original)."""
    parts = []

    name = row.get("name", "")
    if name:
        parts.append(f"COL name VAL {name}")

    name_clean = row.get("name_clean", "")
    if name_clean and name_clean != name:
        parts.append(f"COL name_clean VAL {name_clean}")

    sources = row.get("sources", "")
    if sources:
        sources_str = sources.replace('"', "").replace("[", "").replace("]", "").strip()
        if sources_str:
            parts.append(f"COL sources VAL {sources_str}")

    count = row.get("count", "")
    if count:
        parts.append(f"COL count VAL {count}")

    lobby_count = row.get("lobby_count", "")
    if lobby_count:
        parts.append(f"COL lobby_count VAL {lobby_count}")

    amount = row.get("amount", "")
    if amount and amount.lower() != "null":
        parts.append(f"COL amount VAL {amount}")

    amount_bc = row.get("amount_bc", "")
    if amount_bc and amount_bc.lower() != "null":
        parts.append(f"COL amount_bc VAL {amount_bc}")

    example = row.get("example", "")
    if example:
        example_str = example.replace("\t", " ").replace("\n", " ").strip()
        if example_str:
            parts.append(f"COL example VAL {example_str}")

    return " ".join(parts)


def count_existing_pairs(filename):
    """Count how many pairs are already written to a file."""
    if not os.path.exists(filename):
        return 0
    
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                count += 1
    return count


def write_dataset_fast(pairs, filename, append=False, skip=0):
    """Write pairs to file using FAST batch writing.
    
    Args:
        pairs: List of (entry1, entry2, label) tuples
        filename: Output file path
        append: If True, append to existing file
        skip: Number of pairs to skip (already written)
    """
    mode = 'a' if append else 'w'
    written = 0
    
    with open(filename, mode, encoding="utf-8", buffering=1024*1024) as f:  # 1MB buffer
        batch = []
        for i, (e1, e2, label) in enumerate(pairs):
            if i < skip:
                continue  # Skip already written pairs
            
            batch.append(f"{e1}\t{e2}\t{label}\n")
            
            if len(batch) >= WRITE_BATCH_SIZE:
                f.writelines(batch)
                written += len(batch)
                batch = []
                if written % 100000 == 0:
                    print(f"    Written {written:,} pairs...")
        
        # Write remaining batch
        if batch:
            f.writelines(batch)
            written += len(batch)
    
    print(f"  Written {written:,} pairs to {filename} (total: {skip + written:,})")


def main():
    print("=" * 60)
    print("RESUMING dataset creation with FAST batch writing")
    print("=" * 60)

    csv_path = "data/ijf/pro_standadization/pro_supplier_standardization_v.csv"
    out_dir = "data/ijf/pro_standadization"
    train_file = os.path.join(out_dir, "train.txt")
    test_file = os.path.join(out_dir, "test.txt")
    valid_file = os.path.join(out_dir, "valid.txt")
    
    os.makedirs(out_dir, exist_ok=True)

    # 1. Check existing progress
    print("\n1. Checking existing progress...")
    train_written = count_existing_pairs(train_file)
    test_written = count_existing_pairs(test_file)
    valid_written = count_existing_pairs(valid_file)
    
    print(f"   train.txt: {train_written:,} pairs already written")
    print(f"   test.txt:  {test_written:,} pairs already written")
    print(f"   valid.txt: {valid_written:,} pairs already written")
    
    if train_written > 0 and test_written == 0 and valid_written == 0:
        print(f"\n✓ Resuming from train.txt progress ({train_written:,} pairs)")
    elif test_written > 0 or valid_written > 0:
        print("\n⚠️  Warning: test.txt or valid.txt already exists.")
        print("   This script will append/overwrite. Continue? (Script will proceed)")
    else:
        print("\n✓ Starting fresh (no existing files)")

    # 2. Read CSV
    print("\n2. Reading CSV file...")
    with open(csv_path, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        data = list(reader)

    print(f"   Loaded {len(data)} supplier records")

    # 3. Pre-format entries (format once, reuse many times)
    print("\n3. Pre-formatting entries...")
    formatted_entries = {}
    canonical_groups = defaultdict(list)
    for idx, row in enumerate(data):
        canonical = row.get("canonical", "")
        formatted_entries[idx] = format_entry(row)
        canonical_groups[canonical].append(idx)

    print(f"   Formatted {len(formatted_entries)} entries")

    # 4. Generate match pairs (same canonical)
    print("\n4. Generating match pairs (same canonical)...")
    match_pairs = []
    for canonical_id, indices in canonical_groups.items():
        if len(indices) >= 2:
            formatted_group = [formatted_entries[i] for i in indices]
            for r1, r2 in combinations(range(len(formatted_group)), 2):
                match_pairs.append((formatted_group[r1], formatted_group[r2], 1))

    print(f"   Generated {len(match_pairs):,} match pairs")

    # 5. Generate no-match pairs (different canonical)
    print("\n5. Generating non-match pairs (different canonical)...")
    no_match_pairs = []
    canonical_list = list(canonical_groups.keys())
    n = len(canonical_list)
    
    for i in range(n):
        canon1 = canonical_list[i]
        group1_formatted = [formatted_entries[idx] for idx in canonical_groups[canon1]]
        for j in range(i + 1, n):
            canon2 = canonical_list[j]
            group2_formatted = [formatted_entries[idx] for idx in canonical_groups[canon2]]
            for e1 in group1_formatted:
                for e2 in group2_formatted:
                    no_match_pairs.append((e1, e2, 0))

    print(f"   Generated {len(no_match_pairs):,} non-match pairs")

    # 6. Shuffle (same seed = same order as original)
    print("\n6. Shuffling pairs (same seed = same order)...")
    random.shuffle(match_pairs)
    random.shuffle(no_match_pairs)
    
    all_pairs = match_pairs + no_match_pairs
    random.shuffle(all_pairs)
    
    total = len(all_pairs)
    print(f"   Total pairs: {total:,}")

    # 7. Split into train/test/valid (same ratios as original)
    print("\n7. Splitting into 50/30/20 train/test/valid...")
    n_train = int(0.5 * total)
    n_test = int(0.3 * total)
    n_valid = total - n_train - n_test

    train_pairs = all_pairs[:n_train]
    test_pairs = all_pairs[n_train : n_train + n_test]
    valid_pairs = all_pairs[n_train + n_test :]

    print(f"   Train: {len(train_pairs):,} pairs")
    print(f"   Test:  {len(test_pairs):,} pairs")
    print(f"   Valid: {len(valid_pairs):,} pairs")

    # 8. Write files with FAST batch writing
    print("\n8. Writing files with FAST batch writing...")
    
    # train.txt: append if partially written, otherwise write fresh
    if train_written > 0:
        print(f"\n   Continuing train.txt from {train_written:,} pairs...")
        write_dataset_fast(train_pairs, train_file, append=True, skip=train_written)
    else:
        print("\n   Writing train.txt...")
        write_dataset_fast(train_pairs, train_file, append=False, skip=0)
    
    # test.txt: write fresh (shouldn't exist yet)
    if test_written == 0:
        print("\n   Writing test.txt...")
        write_dataset_fast(test_pairs, test_file, append=False, skip=0)
    else:
        print(f"\n   test.txt already has {test_written:,} pairs, skipping...")
    
    # valid.txt: write fresh (shouldn't exist yet)
    if valid_written == 0:
        print("\n   Writing valid.txt...")
        write_dataset_fast(valid_pairs, valid_file, append=False, skip=0)
    else:
        print(f"\n   valid.txt already has {valid_written:,} pairs, skipping...")

    print("\n" + "=" * 60)
    print("✓ Dataset creation complete!")
    print("=" * 60)
    print(f"\nFiles in: {out_dir}/")
    print("  - train.txt  (50% of all pairs)")
    print("  - test.txt  (30% of all pairs)")
    print("  - valid.txt  (20% of all pairs)")


if __name__ == "__main__":
    main()


