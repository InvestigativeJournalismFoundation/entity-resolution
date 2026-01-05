"""
Create Ditto-format train/valid/test datasets from
`data/ijf/pro_standadization/pro_supplier_standardization_v.csv`.

Behavior:
- Reads the standardization CSV (same schema as `pro_supplier_standardization_v.csv`)
- Builds ALL possible pairs of records:
    * label = 1 if they share the same `canonical` value
    * label = 0 otherwise
- Serializes each record to Ditto's `COL ... VAL ...` format
- Shuffles all pairs, then splits into:
    * train.txt: 50% of all pairs
    * test.txt:  30% of all pairs
    * valid.txt: 20% of all pairs

Output directory:
- data/ijf/pro_standadization/
    - train.txt
    - test.txt
    - valid.txt

This mirrors the logic used in `create_supplier_datasets.py`,
but uses the full cross-product of records instead of a fixed-size,
balanced sample.
"""

import csv
import os
import random
from collections import defaultdict
from itertools import combinations

# Reuse the same seed for reproducibility
random.seed(42)


def format_entry(row):
    """Convert a CSV row to Ditto COL VAL format.

    Uses the same fields/logic as `create_supplier_datasets.py`:
    - name
    - name_clean (if different)
    - sources (JSON-like list string)
    - count
    - lobby_count
    - amount
    - amount_bc
    - example
    """
    parts = []

    # name
    name = row.get("name", "")
    if name:
        parts.append(f"COL name VAL {name}")

    # name_clean (only if different)
    name_clean = row.get("name_clean", "")
    if name_clean and name_clean != name:
        parts.append(f"COL name_clean VAL {name_clean}")

    # sources (stored as JSON-like list string)
    sources = row.get("sources", "")
    if sources:
        sources_str = sources.replace('"', "").replace("[", "").replace("]", "").strip()
        if sources_str:
            parts.append(f"COL sources VAL {sources_str}")

    # count
    count = row.get("count", "")
    if count:
        parts.append(f"COL count VAL {count}")

    # lobby_count
    lobby_count = row.get("lobby_count", "")
    if lobby_count:
        parts.append(f"COL lobby_count VAL {lobby_count}")

    # amount
    amount = row.get("amount", "")
    if amount and amount.lower() != "null":
        parts.append(f"COL amount VAL {amount}")

    # amount_bc
    amount_bc = row.get("amount_bc", "")
    if amount_bc and amount_bc.lower() != "null":
        parts.append(f"COL amount_bc VAL {amount_bc}")

    # example
    example = row.get("example", "")
    if example:
        example_str = example.replace("\t", " ").replace("\n", " ").strip()
        if example_str:
            parts.append(f"COL example VAL {example_str}")

    return " ".join(parts)


def generate_all_pairs(data):
    """Generate ALL possible pairs from the CSV rows.

    - label = 1 if rows share the same canonical value
    - label = 0 otherwise
    """
    pairs = []

    # Group by canonical ID
    canonical_groups = defaultdict(list)
    for row in data:
        canonical = row.get("canonical", "")
        canonical_groups[canonical].append(row)

    # Positive pairs: same canonical
    match_pairs = []
    for canonical_id, rows in canonical_groups.items():
        if len(rows) >= 2:
            for r1, r2 in combinations(rows, 2):
                entry1 = format_entry(r1)
                entry2 = format_entry(r2)
                match_pairs.append((entry1, entry2, 1))

    # Negative pairs: different canonical
    no_match_pairs = []
    canonical_list = list(canonical_groups.keys())
    n = len(canonical_list)
    for i in range(n):
        canon1 = canonical_list[i]
        for j in range(i + 1, n):
            canon2 = canonical_list[j]
            for r1 in canonical_groups[canon1]:
                for r2 in canonical_groups[canon2]:
                    entry1 = format_entry(r1)
                    entry2 = format_entry(r2)
                    no_match_pairs.append((entry1, entry2, 0))

    random.shuffle(match_pairs)
    random.shuffle(no_match_pairs)

    print(f"Generated {len(match_pairs)} match pairs (same canonical)")
    print(f"Generated {len(no_match_pairs)} non-match pairs (different canonical)")

    return match_pairs, no_match_pairs


def write_dataset(pairs, filename):
    """Write pairs to file in Ditto format."""
    with open(filename, "w", encoding="utf-8") as f:
        for e1, e2, label in pairs:
            f.write(f"{e1}\t{e2}\t{label}\n")
    print(f"  Written {len(pairs)} pairs to {filename}")


def main():
    print("=" * 60)
    print("Creating Ditto datasets from pro_standadization CSV")
    print("=" * 60)

    csv_path = "data/ijf/pro_standadization/pro_supplier_standardization_v.csv"
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found at {csv_path}")

    # 1. Read CSV
    print("\n1. Reading CSV file...")
    with open(csv_path, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        data = list(reader)

    print(f"   Loaded {len(data)} supplier records from pro_standadization")

    # 2. Generate ALL pairs
    print("\n2. Generating all possible pairs (match/non-match)...")
    match_pairs, no_match_pairs = generate_all_pairs(data)

    all_pairs = match_pairs + no_match_pairs
    random.shuffle(all_pairs)

    total = len(all_pairs)
    print(f"\nTotal pairs (match + non-match): {total}")

    # 3. Split into train/test/valid with ratios 50% / 30% / 20%
    print("\n3. Creating 50/30/20 train/test/valid splits...")
    n_train = int(0.5 * total)
    n_test = int(0.3 * total)
    n_valid = total - n_train - n_test

    train_pairs = all_pairs[:n_train]
    test_pairs = all_pairs[n_train : n_train + n_test]
    valid_pairs = all_pairs[n_train + n_test :]

    def ratio_info(pairs, name):
        if not pairs:
            return f"{name}: 0 pairs"
        matches = sum(1 for _, _, l in pairs if l == 1)
        ratio = matches / len(pairs)
        return f"{name}: {len(pairs)} pairs, {matches} matches ({ratio*100:.2f}% match ratio)"

    print("   " + ratio_info(train_pairs, "Train"))
    print("   " + ratio_info(test_pairs, "Test"))
    print("   " + ratio_info(valid_pairs, "Valid"))

    # 4. Write files
    print("\n4. Writing Ditto-format files...")
    out_dir = "data/ijf/pro_standadization"
    os.makedirs(out_dir, exist_ok=True)

    write_dataset(train_pairs, os.path.join(out_dir, "train.txt"))
    write_dataset(test_pairs, os.path.join(out_dir, "test.txt"))
    write_dataset(valid_pairs, os.path.join(out_dir, "valid.txt"))

    print("\n" + "=" * 60)
    print("✓ Dataset creation complete!")
    print("=" * 60)
    print(f"\nFiles created in: {out_dir}/")
    print("  - train.txt  (50% of all pairs)")
    print("  - test.txt   (30% of all pairs)")
    print("  - valid.txt  (20% of all pairs)")


if __name__ == "__main__":
    main()




