"""
Script to create train.txt, valid.txt, and test.txt from supplier CSV
for Ditto entity matching model.

Requirements:
- train.txt: 3000 pairs (10-15% matches)
- valid.txt: 1000 pairs (10-15% matches)
- test.txt: 1000 pairs (10-15% matches)
"""

import csv
import random
from collections import defaultdict
from itertools import combinations

# Set random seed for reproducibility
random.seed(42)

def format_entry(row):
    """Convert a CSV row to Ditto COL VAL format"""
    # Use relevant fields: name, name_clean, sources, count, lobby_count, amount, amount_bc, example
    # Skip id, canonical, created_at
    parts = []
    
    # Add name
    if row['name']:
        parts.append(f"COL name VAL {row['name']}")
    
    # Add name_clean (if different from name)
    if row['name_clean'] and row['name_clean'] != row['name']:
        parts.append(f"COL name_clean VAL {row['name_clean']}")
    
    # Add sources (parse JSON-like format)
    if row['sources']:
        sources_str = row['sources'].replace('"', '').replace('[', '').replace(']', '').strip()
        if sources_str:
            parts.append(f"COL sources VAL {sources_str}")
    
    # Add count
    if row['count']:
        parts.append(f"COL count VAL {row['count']}")
    
    # Add lobby_count
    if row['lobby_count']:
        parts.append(f"COL lobby_count VAL {row['lobby_count']}")
    
    # Add amount
    if row['amount'] and row['amount'].lower() != 'null':
        parts.append(f"COL amount VAL {row['amount']}")
    
    # Add amount_bc
    if row['amount_bc'] and row['amount_bc'].lower() != 'null':
        parts.append(f"COL amount_bc VAL {row['amount_bc']}")
    
    # Add example
    if row['example']:
        # Clean example field (remove quotes, handle special characters)
        example_str = row['example'].replace('\t', ' ').replace('\n', ' ').strip()
        if example_str:
            parts.append(f"COL example VAL {example_str}")
    
    return ' '.join(parts)

def generate_pairs(data, match_ratio=0.12):
    """
    Generate pairs with specified match ratio
    
    Args:
        data: List of rows grouped by canonical
        match_ratio: Target ratio of matches (0.12 = 12%)
    
    Returns:
        List of (entry1, entry2, label) tuples
    """
    pairs = []
    
    # Group by canonical ID
    canonical_groups = defaultdict(list)
    for row in data:
        canonical_groups[row['canonical']].append(row)
    
    # Generate match pairs (same canonical)
    match_pairs = []
    for canonical_id, rows in canonical_groups.items():
        if len(rows) >= 2:
            # Generate pairs within the same canonical group
            for r1, r2 in combinations(rows, 2):
                entry1 = format_entry(r1)
                entry2 = format_entry(r2)
                match_pairs.append((entry1, entry2, 1))
    
    # Generate no-match pairs (different canonical)
    no_match_pairs = []
    canonical_list = list(canonical_groups.keys())
    
    # Generate pairs from different canonical groups
    for i, canon1 in enumerate(canonical_list):
        for canon2 in canonical_list[i+1:]:
            for r1 in canonical_groups[canon1]:
                for r2 in canonical_groups[canon2]:
                    entry1 = format_entry(r1)
                    entry2 = format_entry(r2)
                    no_match_pairs.append((entry1, entry2, 0))
    
    # Shuffle both lists
    random.shuffle(match_pairs)
    random.shuffle(no_match_pairs)
    
    print(f"Generated {len(match_pairs)} match pairs")
    print(f"Generated {len(no_match_pairs)} no-match pairs")
    
    return match_pairs, no_match_pairs

def balance_pairs(match_pairs, no_match_pairs, total_size, match_ratio=0.12):
    """
    Balance pairs to achieve target match ratio
    
    Args:
        match_pairs: List of match pairs
        no_match_pairs: List of no-match pairs
        total_size: Total number of pairs needed
        match_ratio: Target ratio of matches
    
    Returns:
        Balanced list of pairs
    """
    num_matches = int(total_size * match_ratio)
    num_no_matches = total_size - num_matches
    
    # Take required number of each type
    selected_matches = match_pairs[:num_matches]
    selected_no_matches = no_match_pairs[:num_no_matches]
    
    # Combine and shuffle
    balanced_pairs = selected_matches + selected_no_matches
    random.shuffle(balanced_pairs)
    
    # Verify ratio
    actual_matches = sum(1 for _, _, label in balanced_pairs if label == 1)
    actual_ratio = actual_matches / len(balanced_pairs)
    
    print(f"  Target: {num_matches} matches ({match_ratio*100:.1f}%), {num_no_matches} no-matches")
    print(f"  Actual: {actual_matches} matches ({actual_ratio*100:.1f}%), {len(balanced_pairs)-actual_matches} no-matches")
    
    return balanced_pairs

def write_dataset(pairs, filename):
    """Write pairs to file in Ditto format"""
    with open(filename, 'w', encoding='utf-8') as f:
        for entry1, entry2, label in pairs:
            f.write(f"{entry1}\t{entry2}\t{label}\n")
    print(f"  Written {len(pairs)} pairs to {filename}")

def main():
    print("=" * 60)
    print("Creating Supplier Datasets for Ditto")
    print("=" * 60)
    
    # Read CSV file
    print("\n1. Reading CSV file...")
    data = []
    with open('data/ijf/pro_supplier/pro_supplier_standardization_v.csv', 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.DictReader(f)
        data = list(reader)
    
    print(f"   Loaded {len(data)} supplier records")
    
    # Generate all pairs
    print("\n2. Generating pairs...")
    match_pairs, no_match_pairs = generate_pairs(data, match_ratio=0.12)
    
    # Create train/valid/test splits
    print("\n3. Creating train/valid/test splits...")
    
    # Train: 3000 pairs
    print("\n   Training set (3000 pairs):")
    train_pairs = balance_pairs(match_pairs, no_match_pairs, 3000, match_ratio=0.12)
    
    # Remove used pairs
    remaining_matches = match_pairs[len(train_pairs) - sum(1 for _, _, l in train_pairs if l == 0):]
    remaining_no_matches = no_match_pairs[len(train_pairs) - sum(1 for _, _, l in train_pairs if l == 1):]
    
    # Valid: 1000 pairs
    print("\n   Validation set (1000 pairs):")
    valid_pairs = balance_pairs(remaining_matches, remaining_no_matches, 1000, match_ratio=0.12)
    
    # Remove used pairs
    used_matches = sum(1 for _, _, l in train_pairs if l == 1) + sum(1 for _, _, l in valid_pairs if l == 1)
    used_no_matches = sum(1 for _, _, l in train_pairs if l == 0) + sum(1 for _, _, l in valid_pairs if l == 0)
    
    remaining_matches = match_pairs[used_matches:]
    remaining_no_matches = no_match_pairs[used_no_matches:]
    
    # Test: 1000 pairs
    print("\n   Test set (1000 pairs):")
    test_pairs = balance_pairs(remaining_matches, remaining_no_matches, 1000, match_ratio=0.12)
    
    # Write files
    print("\n4. Writing files...")
    output_dir = 'data/ijf/pro_supplier'
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    write_dataset(train_pairs, os.path.join(output_dir, 'train.txt'))
    write_dataset(valid_pairs, os.path.join(output_dir, 'valid.txt'))
    write_dataset(test_pairs, os.path.join(output_dir, 'test.txt'))
    
    print("\n" + "=" * 60)
    print("✓ Dataset creation complete!")
    print("=" * 60)
    print(f"\nFiles created in: {output_dir}/")
    print("  - train.txt (3000 pairs)")
    print("  - valid.txt (1000 pairs)")
    print("  - test.txt (1000 pairs)")

if __name__ == '__main__':
    main()

