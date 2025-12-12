#!/usr/bin/env python3
"""
Simple CSV to Ditto Converter
Easiest to use - just modify the file paths and run!
"""

import csv
import os

# ============================================
# CONFIGURATION - Modify these for your CSV
# ============================================

# Input CSV file path
CSV_FILE = 'your_file.csv'  # Change this to your CSV file

# Output text file path
OUTPUT_FILE = 'output_ditto.txt'  # Change this to desired output

# If your CSV has pairs with left_ and right_ prefixes, set this to True
HAS_PAIRS = False  # Set to True if CSV has left_title, right_title, etc.

# If HAS_PAIRS is True, specify the prefixes
LEFT_PREFIX = 'left_'   # e.g., 'left_title', 'left_brand'
RIGHT_PREFIX = 'right_' # e.g., 'right_title', 'right_brand'
LABEL_COLUMN = 'label'  # Column name for match label (0 or 1)

# ============================================
# CONVERSION FUNCTIONS
# ============================================

def convert_single_csv(csv_file, output_file):
    """Convert single CSV to Ditto format (one entry per line)"""
    print(f"Converting {csv_file} to Ditto format...")
    
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        count = 0
        
        for row in reader:
            # Build COL/VAL format
            parts = []
            for col, val in row.items():
                # Skip empty values
                if val and str(val).strip():
                    parts.append(f"COL {col} VAL {str(val).strip()}")
            
            # Write entry
            if parts:
                f_out.write(" ".join(parts) + "\n")
                count += 1
        
        print(f"✓ Converted {count} rows to {output_file}")


def convert_pairs_csv(csv_file, output_file, left_prefix, right_prefix, label_col):
    """Convert CSV with pairs to Ditto format"""
    print(f"Converting pairs from {csv_file} to Ditto format...")
    
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        count = 0
        
        for row in reader:
            # Build left entry
            left_parts = []
            for col, val in row.items():
                if col.startswith(left_prefix) and val and str(val).strip():
                    attr_name = col.replace(left_prefix, '')
                    left_parts.append(f"COL {attr_name} VAL {str(val).strip()}")
            
            # Build right entry
            right_parts = []
            for col, val in row.items():
                if col.startswith(right_prefix) and val and str(val).strip():
                    attr_name = col.replace(right_prefix, '')
                    right_parts.append(f"COL {attr_name} VAL {str(val).strip()}")
            
            # Get label
            label = str(row.get(label_col, '0')).strip()
            if label.lower() in ['true', '1', 'yes', 'match']:
                label = '1'
            else:
                label = '0'
            
            # Write pair
            left_str = " ".join(left_parts)
            right_str = " ".join(right_parts)
            f_out.write(f"{left_str}\t{right_str}\t{label}\n")
            count += 1
        
        print(f"✓ Converted {count} pairs to {output_file}")


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == '__main__':
    # Check if CSV file exists
    if not os.path.exists(CSV_FILE):
        print(f"❌ Error: CSV file '{CSV_FILE}' not found!")
        print(f"Please update CSV_FILE in the script to point to your CSV file.")
        exit(1)
    
    # Convert based on configuration
    if HAS_PAIRS:
        convert_pairs_csv(CSV_FILE, OUTPUT_FILE, LEFT_PREFIX, RIGHT_PREFIX, LABEL_COLUMN)
    else:
        convert_single_csv(CSV_FILE, OUTPUT_FILE)
    
    print(f"\n✅ Conversion complete!")
    print(f"Output saved to: {OUTPUT_FILE}")
    print(f"\nYou can now use this file in your Ditto training notebook.")

