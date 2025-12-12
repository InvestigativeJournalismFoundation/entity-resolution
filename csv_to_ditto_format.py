#!/usr/bin/env python3
"""
Convert CSV files to Ditto format (COL/VAL serialization)

This script converts CSV files into the Ditto entity matching format.
You can convert:
1. Single CSV file (for creating pairs later)
2. Two CSV files (for entity matching pairs)
3. CSV file with pairs already defined
"""

import csv
import os
import sys
import argparse
from pathlib import Path


def serialize_row_to_ditto(row):
    """
    Convert a CSV row (dictionary) to Ditto format.
    
    Args:
        row: Dictionary with column names as keys and values as values
        
    Returns:
        str: Serialized string in COL/VAL format
    """
    serialized = []
    for col, val in row.items():
        # Skip empty values or None
        if val is None or str(val).strip() == '':
            continue
        # Convert value to string and clean it
        val_str = str(val).strip()
        if val_str:  # Only add if not empty
            serialized.append(f"COL {col} VAL {val_str}")
    
    return " ".join(serialized)


def csv_to_ditto_single(csv_file, output_file, id_column=None):
    """
    Convert a single CSV file to Ditto format (one entry per line).
    Useful for creating a dataset that will be paired later.
    
    Args:
        csv_file: Path to input CSV file
        output_file: Path to output text file
        id_column: Optional column name to use as ID (for pairing later)
    """
    print(f"Converting {csv_file} to Ditto format...")
    
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        count = 0
        
        for row in reader:
            serialized = serialize_row_to_ditto(row)
            if serialized:  # Only write non-empty rows
                f_out.write(serialized + '\n')
                count += 1
        
        print(f"✓ Converted {count} rows to {output_file}")


def csv_to_ditto_pairs(csv_file1, csv_file2, output_file, 
                       id_column1=None, id_column2=None, 
                       match_file=None):
    """
    Convert two CSV files to Ditto format with pairs.
    Creates all possible pairs or uses a match file to specify pairs.
    
    Args:
        csv_file1: Path to first CSV file (e.g., Walmart products)
        csv_file2: Path to second CSV file (e.g., Amazon products)
        output_file: Path to output text file
        id_column1: ID column name in first CSV (for matching)
        id_column2: ID column name in second CSV (for matching)
        match_file: Optional CSV file with pairs (id1, id2, label)
    """
    print(f"Converting pairs from {csv_file1} and {csv_file2}...")
    
    # Read first CSV
    entries1 = {}
    with open(csv_file1, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if id_column1 and id_column1 in row:
                entry_id = row[id_column1]
            else:
                entry_id = len(entries1)  # Use index as ID
            entries1[entry_id] = serialize_row_to_ditto(row)
    
    # Read second CSV
    entries2 = {}
    with open(csv_file2, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if id_column2 and id_column2 in row:
                entry_id = row[id_column2]
            else:
                entry_id = len(entries2)
            entries2[entry_id] = serialize_row_to_ditto(row)
    
    # Create pairs
    with open(output_file, 'w', encoding='utf-8') as f_out:
        count = 0
        
        if match_file:
            # Use match file to create labeled pairs
            print(f"Using match file: {match_file}")
            with open(match_file, 'r', encoding='utf-8') as f_match:
                match_reader = csv.DictReader(f_match)
                for match_row in match_reader:
                    id1 = match_row.get('id1') or match_row.get('left_id')
                    id2 = match_row.get('id2') or match_row.get('right_id')
                    label = match_row.get('label', '0')
                    
                    if id1 in entries1 and id2 in entries2:
                        f_out.write(f"{entries1[id1]}\t{entries2[id2]}\t{label}\n")
                        count += 1
        else:
            # Create all possible pairs (cartesian product)
            # WARNING: This can be very large!
            print("⚠️  Creating all possible pairs (this may be large!)")
            for id1, entry1 in entries1.items():
                for id2, entry2 in entries2.items():
                    # Default to no-match (0) - you'll need to label manually
                    f_out.write(f"{entry1}\t{entry2}\t0\n")
                    count += 1
        
        print(f"✓ Created {count} pairs in {output_file}")


def csv_to_ditto_with_pairs(csv_file, output_file, 
                            left_columns, right_columns, 
                            label_column=None):
    """
    Convert a CSV file that already contains pairs.
    The CSV should have columns for both left and right entries.
    
    Args:
        csv_file: Path to CSV file with pairs
        output_file: Path to output text file
        left_columns: List of column names for left entry (e.g., ['left_title', 'left_brand'])
        right_columns: List of column names for right entry (e.g., ['right_title', 'right_brand'])
        label_column: Column name for match label (optional)
    """
    print(f"Converting {csv_file} with pairs to Ditto format...")
    
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        count = 0
        
        for row in reader:
            # Build left entry
            left_dict = {col.replace('left_', ''): row[col] 
                        for col in left_columns if col in row}
            left_serialized = serialize_row_to_ditto(left_dict)
            
            # Build right entry
            right_dict = {col.replace('right_', ''): row[col] 
                         for col in right_columns if col in row}
            right_serialized = serialize_row_to_ditto(right_dict)
            
            # Get label
            if label_column and label_column in row:
                label = str(row[label_column]).strip()
                # Convert to 0/1 if needed
                if label.lower() in ['true', '1', 'yes', 'match']:
                    label = '1'
                elif label.lower() in ['false', '0', 'no', 'no-match']:
                    label = '0'
            else:
                label = '0'  # Default to no-match
            
            # Write pair
            f_out.write(f"{left_serialized}\t{right_serialized}\t{label}\n")
            count += 1
        
        print(f"✓ Converted {count} pairs to {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert CSV files to Ditto entity matching format'
    )
    
    subparsers = parser.add_subparsers(dest='mode', help='Conversion mode')
    
    # Single CSV mode
    parser_single = subparsers.add_parser('single', 
        help='Convert single CSV to Ditto format (one entry per line)')
    parser_single.add_argument('csv_file', help='Input CSV file')
    parser_single.add_argument('output_file', help='Output text file')
    parser_single.add_argument('--id-column', help='ID column name (optional)')
    
    # Two CSV files mode
    parser_pairs = subparsers.add_parser('pairs',
        help='Convert two CSV files to Ditto format with pairs')
    parser_pairs.add_argument('csv_file1', help='First CSV file')
    parser_pairs.add_argument('csv_file2', help='Second CSV file')
    parser_pairs.add_argument('output_file', help='Output text file')
    parser_pairs.add_argument('--id-column1', help='ID column in first CSV')
    parser_pairs.add_argument('--id-column2', help='ID column in second CSV')
    parser_pairs.add_argument('--match-file', help='CSV file with pairs (id1, id2, label)')
    
    # CSV with pairs already defined
    parser_combined = subparsers.add_parser('combined',
        help='Convert CSV with pairs already defined')
    parser_combined.add_argument('csv_file', help='Input CSV file with pairs')
    parser_combined.add_argument('output_file', help='Output text file')
    parser_combined.add_argument('--left-columns', nargs='+', required=True,
        help='Column names for left entry (e.g., left_title left_brand)')
    parser_combined.add_argument('--right-columns', nargs='+', required=True,
        help='Column names for right entry (e.g., right_title right_brand)')
    parser_combined.add_argument('--label-column', help='Column name for match label')
    
    args = parser.parse_args()
    
    if args.mode == 'single':
        csv_to_ditto_single(args.csv_file, args.output_file, args.id_column)
    elif args.mode == 'pairs':
        csv_to_ditto_pairs(args.csv_file1, args.csv_file2, args.output_file,
                          args.id_column1, args.id_column2, args.match_file)
    elif args.mode == 'combined':
        csv_to_ditto_with_pairs(args.csv_file, args.output_file,
                               args.left_columns, args.right_columns,
                               args.label_column)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()











