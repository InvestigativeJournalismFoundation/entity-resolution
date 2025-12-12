"""
Convert Ditto-formatted files (train.txt, valid.txt, test.txt) to:
- table.csv: All unique records with IDs
- matching.csv: Pairs of matching record IDs
"""

import csv
import re
from collections import OrderedDict
from typing import Dict, List, Tuple, Set

def parse_col_val_entry(entry_str: str) -> Dict[str, str]:
    """
    Parse a COL VAL formatted entry back to a dictionary.
    
    Example:
    "COL name VAL QMR COL sources VAL fd COL count VAL 32"
    -> {"name": "QMR", "sources": "fd", "count": "32"}
    """
    entry_dict = {}
    
    # Split by COL to get attribute-value pairs
    parts = entry_str.split('COL')
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
            
        # Split by VAL to separate attribute name and value
        if 'VAL' in part:
            attr_parts = part.split('VAL', 1)
            if len(attr_parts) == 2:
                attr_name = attr_parts[0].strip()
                attr_value = attr_parts[1].strip()
                if attr_name:
                    entry_dict[attr_name] = attr_value
    
    return entry_dict

def dict_to_string(d: Dict[str, str]) -> str:
    """Convert dictionary to a normalized string for comparison."""
    # Sort keys and create a string representation
    sorted_items = sorted(d.items())
    return str(sorted_items)

def process_ditto_files(file_paths: List[str]) -> Tuple[List[Dict], List[Tuple[int, int]]]:
    """
    Process Ditto-formatted files and extract:
    1. All unique records
    2. Matching pairs
    
    Returns:
        - records: List of unique record dictionaries
        - matches: List of (id1, id2) tuples for matching pairs
    """
    records = []  # List of unique records (dictionaries)
    record_to_id = {}  # Map from normalized record string to ID
    matches = []  # List of (id1, id2) tuples for matches
    
    record_id_counter = 1  # Start IDs from 1
    
    print(f"Processing {len(file_paths)} files...")
    
    for file_path in file_paths:
        print(f"  Processing {file_path}...")
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                # Split by tab: entry1 \t entry2 \t label
                parts = line.split('\t')
                if len(parts) < 3:
                    print(f"    Warning: Line {line_num} has unexpected format, skipping")
                    continue
                
                entry1_str = parts[0].strip()
                entry2_str = parts[1].strip()
                label = parts[2].strip()
                
                # Parse both entries
                entry1_dict = parse_col_val_entry(entry1_str)
                entry2_dict = parse_col_val_entry(entry2_str)
                
                # Get or create IDs for both entries
                entry1_str_norm = dict_to_string(entry1_dict)
                entry2_str_norm = dict_to_string(entry2_dict)
                
                # Add entry1 if new
                if entry1_str_norm not in record_to_id:
                    record_to_id[entry1_str_norm] = record_id_counter
                    records.append(entry1_dict)
                    record_id_counter += 1
                
                # Add entry2 if new
                if entry2_str_norm not in record_to_id:
                    record_to_id[entry2_str_norm] = record_id_counter
                    records.append(entry2_dict)
                    record_id_counter += 1
                
                # Get IDs
                id1 = record_to_id[entry1_str_norm]
                id2 = record_to_id[entry2_str_norm]
                
                # If label is 1 (match), add to matches
                if label == '1':
                    # Ensure id1 < id2 to avoid duplicates
                    match_pair = (min(id1, id2), max(id1, id2))
                    if match_pair not in matches:
                        matches.append(match_pair)
        
        print(f"    Processed {file_path}")
    
    print(f"\nTotal unique records: {len(records)}")
    print(f"Total matching pairs: {len(matches)}")
    
    return records, matches

def write_table_csv(records: List[Dict], output_file: str):
    """Write all unique records to table.csv with IDs."""
    if not records:
        print("No records to write!")
        return
    
    # Get all unique column names from all records
    all_columns = set()
    for record in records:
        all_columns.update(record.keys())
    
    # Sort columns for consistent output (ID first, then alphabetical)
    columns = ['id'] + sorted([col for col in all_columns if col != 'id'])
    
    print(f"\nWriting {len(records)} records to {output_file}...")
    print(f"Columns: {columns}")
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        
        for idx, record in enumerate(records, start=1):
            row = {'id': idx}
            row.update(record)
            writer.writerow(row)
    
    print(f"✓ Successfully wrote {output_file}")

def write_matching_csv(matches: List[Tuple[int, int]], output_file: str):
    """Write matching pairs to matching.csv."""
    print(f"\nWriting {len(matches)} matching pairs to {output_file}...")
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id1', 'id2'])  # Header
        
        # Sort matches for consistent output
        sorted_matches = sorted(matches)
        for id1, id2 in sorted_matches:
            writer.writerow([id1, id2])
    
    print(f"✓ Successfully wrote {output_file}")

def main():
    # File paths
    base_dir = 'data/ijf/pro_supplier'
    file_paths = [
        f'{base_dir}/train.txt',
        f'{base_dir}/valid.txt',
        f'{base_dir}/test.txt'
    ]
    
    # Output files
    table_csv = f'{base_dir}/table.csv'
    matching_csv = f'{base_dir}/matching.csv'
    
    print("=" * 60)
    print("CONVERTING DITTO FILES TO CSV FORMAT")
    print("=" * 60)
    
    # Process files
    records, matches = process_ditto_files(file_paths)
    
    # Write output files
    write_table_csv(records, table_csv)
    write_matching_csv(matches, matching_csv)
    
    print("\n" + "=" * 60)
    print("CONVERSION COMPLETE")
    print("=" * 60)
    print(f"✓ table.csv: {len(records)} unique records")
    print(f"✓ matching.csv: {len(matches)} matching pairs")
    print(f"\nOutput files:")
    print(f"  - {table_csv}")
    print(f"  - {matching_csv}")

if __name__ == '__main__':
    main()

