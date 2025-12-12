"""
Extract unique records from Ditto format files and create:
1. table.csv - All unique records with IDs
2. matching.csv - Pairs of matching record IDs
"""

import csv
import re
from collections import OrderedDict

def parse_ditto_entry(entry_text):
    """
    Parse a Ditto format entry (COL name VAL value COL ...) into a dictionary.
    
    Args:
        entry_text: String in Ditto COL VAL format
        
    Returns:
        Dictionary with column names as keys and values as values
    """
    # Pattern to match "COL column_name VAL value"
    pattern = r'COL\s+(\w+)\s+VAL\s+([^\t\nCOL]+?)(?=\s+COL\s+\w+\s+VAL|\t|$)'
    matches = re.findall(pattern, entry_text)
    
    record = {}
    for col_name, value in matches:
        value = value.strip()
        if value:  # Only add non-empty values
            # If column already exists, append (for multiple values)
            if col_name in record:
                if isinstance(record[col_name], list):
                    record[col_name].append(value)
                else:
                    record[col_name] = [record[col_name], value]
            else:
                record[col_name] = value
    
    return record

def record_to_string(record):
    """
    Convert a record dictionary to a normalized string for comparison.
    This helps identify duplicate records.
    """
    # Sort keys and create a consistent string representation
    sorted_items = sorted(record.items())
    return '|'.join([f"{k}:{v}" for k, v in sorted_items])

def read_ditto_files(file_paths):
    """
    Read all Ditto format files and extract records and matches.
    
    Args:
        file_paths: List of file paths to read
        
    Returns:
        tuple: (records_dict, matches_list)
        - records_dict: Dictionary mapping record_id to record data
        - matches_list: List of tuples (id1, id2) for matching pairs
    """
    records_dict = {}  # record_string -> record_id
    records_data = {}  # record_id -> record_dict
    matches_list = []  # List of (id1, id2) tuples
    next_id = 1
    
    for file_path in file_paths:
        print(f"Processing {file_path}...")
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                # Split by tab to get entry1, entry2, and label
                parts = line.split('\t')
                if len(parts) < 3:
                    print(f"Warning: Line {line_num} in {file_path} has unexpected format, skipping")
                    continue
                
                entry1_text = parts[0]
                entry2_text = parts[1]
                label = parts[2].strip()
                
                # Parse both entries
                record1 = parse_ditto_entry(entry1_text)
                record2 = parse_ditto_entry(entry2_text)
                
                # Get or create IDs for both records
                record1_str = record_to_string(record1)
                record2_str = record_to_string(record2)
                
                if record1_str not in records_dict:
                    records_dict[record1_str] = next_id
                    records_data[next_id] = record1
                    id1 = next_id
                    next_id += 1
                else:
                    id1 = records_dict[record1_str]
                
                if record2_str not in records_dict:
                    records_dict[record2_str] = next_id
                    records_data[next_id] = record2
                    id2 = next_id
                    next_id += 1
                else:
                    id2 = records_dict[record2_str]
                
                # If label is 1 (match), add to matches
                if label == '1':
                    # Add both directions to ensure we capture the relationship
                    matches_list.append((id1, id2))
    
    return records_data, matches_list

def write_table_csv(records_data, output_file='table.csv'):
    """
    Write all unique records to table.csv.
    
    Args:
        records_data: Dictionary mapping record_id to record_dict
        output_file: Output CSV file path
    """
    print(f"\nWriting {output_file}...")
    
    # Collect all unique column names
    all_columns = set()
    for record in records_data.values():
        all_columns.update(record.keys())
    
    # Sort columns for consistent output (ID first, then alphabetical)
    columns = ['id'] + sorted([col for col in all_columns if col != 'id'])
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        
        for record_id in sorted(records_data.keys()):
            record = records_data[record_id].copy()
            record['id'] = record_id
            
            # Handle list values (convert to string)
            for key, value in record.items():
                if isinstance(value, list):
                    record[key] = '; '.join(str(v) for v in value)
                elif value is None:
                    record[key] = ''
            
            writer.writerow(record)
    
    print(f"✓ Written {len(records_data)} records to {output_file}")

def write_matching_csv(matches_list, output_file='matching.csv'):
    """
    Write matching pairs to matching.csv.
    
    Args:
        matches_list: List of tuples (id1, id2)
        output_file: Output CSV file path
    """
    print(f"\nWriting {output_file}...")
    
    # Remove duplicates and sort
    unique_matches = list(set(matches_list))
    unique_matches.sort()
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id1', 'id2'])  # Header
        
        for id1, id2 in unique_matches:
            writer.writerow([id1, id2])
    
    print(f"✓ Written {len(unique_matches)} matching pairs to {output_file}")

def main():
    """Main function to extract tables from Ditto format files."""
    
    # File paths
    base_dir = 'data/ijf/pro_supplier'
    files = [
        f'{base_dir}/train.txt',
        f'{base_dir}/valid.txt',
        f'{base_dir}/test.txt'
    ]
    
    print("=" * 60)
    print("EXTRACTING RECORDS FROM DITTO FORMAT FILES")
    print("=" * 60)
    
    # Read all files and extract records
    records_data, matches_list = read_ditto_files(files)
    
    print(f"\n✓ Extracted {len(records_data)} unique records")
    print(f"✓ Found {len(matches_list)} matching pairs")
    
    # Write output files
    write_table_csv(records_data, 'table.csv')
    write_matching_csv(matches_list, 'matching.csv')
    
    print("\n" + "=" * 60)
    print("EXTRACTION COMPLETE")
    print("=" * 60)
    print(f"\nOutput files:")
    print(f"  - table.csv: {len(records_data)} unique records")
    print(f"  - matching.csv: {len(set(matches_list))} unique matching pairs")
    print("\nNote: table.csv contains all unique records with an 'id' column")
    print("      matching.csv contains pairs of IDs (id1, id2) that match")

if __name__ == '__main__':
    main()







