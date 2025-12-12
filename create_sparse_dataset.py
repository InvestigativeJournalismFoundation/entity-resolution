"""
Create a sparse supplier dataset with ~5% match ratio (different percentages for train/valid/test).
- train_sparse.txt: 1000 pairs with ~5% matches (50 matches)
- valid_sparse.txt: 500 pairs with ~4% matches (20 matches)
- test_sparse.txt: 500 pairs with ~6% matches (30 matches)
"""

import csv
import random
import os
from collections import defaultdict

def format_entry_to_ditto(record):
    """
    Convert a record dictionary to Ditto COL VAL format.
    
    Args:
        record: Dictionary with record attributes
        
    Returns:
        String in Ditto format
    """
    parts = []
    
    # Add each field if it exists and is not empty
    for key, value in record.items():
        if key == 'id':  # Skip ID in the serialized format
            continue
        if value and str(value).strip() and str(value).lower() != 'null':
            # Clean value (remove tabs and newlines)
            clean_value = str(value).replace('\t', ' ').replace('\n', ' ').strip()
            if clean_value:
                parts.append(f"COL {key} VAL {clean_value}")
    
    return ' '.join(parts)

def load_records_and_matches():
    """
    Load records from table.csv and matches from matching.csv.
    
    Returns:
        tuple: (records_dict, matches_set)
        - records_dict: dict mapping id -> record
        - matches_set: set of tuples (id1, id2) for matches
    """
    records_dict = {}
    matches_set = set()
    
    # Load records
    print("Loading records from table.csv...")
    with open('table.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            record_id = int(row['id'])
            records_dict[record_id] = row
    
    print(f"  Loaded {len(records_dict)} records")
    
    # Load matches
    print("Loading matches from matching.csv...")
    with open('matching.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # Skip header
        for row in reader:
            if len(row) >= 2:
                id1, id2 = int(row[0]), int(row[1])
                # Add both directions
                matches_set.add((id1, id2))
                matches_set.add((id2, id1))
    
    print(f"  Loaded {len(matches_set) // 2} unique matching pairs")
    
    return records_dict, matches_set

def generate_pairs(records_dict, matches_set, num_pairs, match_ratio, seed=None):
    """
    Generate pairs with specified match ratio.
    
    Args:
        records_dict: Dictionary of all records
        matches_set: Set of matching pairs (id1, id2)
        num_pairs: Total number of pairs to generate
        match_ratio: Desired ratio of matches (e.g., 0.05 for 5%)
        seed: Random seed for reproducibility
        
    Returns:
        List of tuples: (record1_dict, record2_dict, label)
    """
    if seed is not None:
        random.seed(seed)
    
    record_ids = list(records_dict.keys())
    num_matches = int(num_pairs * match_ratio)
    num_no_matches = num_pairs - num_matches
    
    pairs = []
    used_pairs = set()
    
    # Generate matching pairs
    print(f"  Generating {num_matches} matching pairs...")
    matching_pairs_list = list(matches_set)
    random.shuffle(matching_pairs_list)
    
    match_count = 0
    for id1, id2 in matching_pairs_list:
        if match_count >= num_matches:
            break
        # Ensure both records exist and pair is unique
        if id1 in records_dict and id2 in records_dict:
            pair_key = tuple(sorted([id1, id2]))
            if pair_key not in used_pairs:
                pairs.append((records_dict[id1], records_dict[id2], 1))
                used_pairs.add(pair_key)
                match_count += 1
    
    if match_count < num_matches:
        print(f"  Warning: Only found {match_count} unique matching pairs, requested {num_matches}")
    
    # Generate no-match pairs
    print(f"  Generating {num_no_matches} no-match pairs...")
    no_match_count = 0
    max_attempts = num_no_matches * 10  # Prevent infinite loop
    
    while no_match_count < num_no_matches and len(used_pairs) < max_attempts:
        id1, id2 = random.sample(record_ids, 2)
        pair_key = tuple(sorted([id1, id2]))
        
        # Check if it's not a match and not already used
        if (id1, id2) not in matches_set and (id2, id1) not in matches_set:
            if pair_key not in used_pairs:
                pairs.append((records_dict[id1], records_dict[id2], 0))
                used_pairs.add(pair_key)
                no_match_count += 1
    
    # Shuffle all pairs
    random.shuffle(pairs)
    
    return pairs

def write_ditto_file(pairs, output_file):
    """
    Write pairs to Ditto format file.
    
    Args:
        pairs: List of (record1, record2, label) tuples
        output_file: Output file path
    """
    print(f"  Writing {len(pairs)} pairs to {output_file}...")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for record1, record2, label in pairs:
            entry1 = format_entry_to_ditto(record1)
            entry2 = format_entry_to_ditto(record2)
            f.write(f"{entry1}\t{entry2}\t{label}\n")
    
    # Count matches
    match_count = sum(1 for _, _, label in pairs if label == 1)
    print(f"  ✓ Written {len(pairs)} pairs ({match_count} matches, {len(pairs) - match_count} no-matches)")

def main():
    """Main function to create sparse dataset."""
    
    print("=" * 60)
    print("CREATING SPARSE SUPPLIER DATASET")
    print("=" * 60)
    
    # Load data
    records_dict, matches_set = load_records_and_matches()
    
    # Create output directory
    output_dir = 'data/ijf/pro_supplier_sparse'
    os.makedirs(output_dir, exist_ok=True)
    print(f"\nOutput directory: {output_dir}")
    
    # Configuration for each split
    configs = {
        'train_sparse.txt': {
            'num_pairs': 1000,
            'match_ratio': 0.05,  # 5% matches (50 matches)
            'seed': 42
        },
        'valid_sparse.txt': {
            'num_pairs': 500,
            'match_ratio': 0.04,  # 4% matches (20 matches)
            'seed': 43
        },
        'test_sparse.txt': {
            'num_pairs': 500,
            'match_ratio': 0.06,  # 6% matches (30 matches)
            'seed': 44
        }
    }
    
    # Generate each split
    for filename, config in configs.items():
        print(f"\n{'=' * 60}")
        print(f"Generating {filename}")
        print(f"  Target: {config['num_pairs']} pairs, {config['match_ratio']*100:.1f}% match ratio")
        print(f"{'=' * 60}")
        
        pairs = generate_pairs(
            records_dict,
            matches_set,
            config['num_pairs'],
            config['match_ratio'],
            seed=config['seed']
        )
        
        output_path = os.path.join(output_dir, filename)
        write_ditto_file(pairs, output_path)
    
    print("\n" + "=" * 60)
    print("SPARSE DATASET CREATION COMPLETE")
    print("=" * 60)
    print(f"\nFiles created in {output_dir}:")
    for filename in configs.keys():
        filepath = os.path.join(output_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                matches = sum(1 for line in lines if line.strip().endswith('\t1'))
                print(f"  ✓ {filename}: {len(lines)} pairs ({matches} matches, {len(lines)-matches} no-matches)")

if __name__ == '__main__':
    main()







