#!/usr/bin/env python3
"""
Simple example script to convert CSV to Ditto format
Use this as a template for your specific use case
"""

import csv


def csv_to_ditto_format(csv_file, output_file):
    """
    Simple function to convert CSV to Ditto format.
    
    This assumes your CSV has columns like:
    - title, brand, price, category, etc.
    
    And you want to create pairs (you'll need to pair them separately).
    """
    
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        
        for row in reader:
            # Build the COL/VAL format
            parts = []
            for col, val in row.items():
                # Skip empty values
                if val and str(val).strip():
                    parts.append(f"COL {col} VAL {str(val).strip()}")
            
            # Write the serialized entry
            if parts:
                f_out.write(" ".join(parts) + "\n")
    
    print(f"✓ Converted {csv_file} to {output_file}")


def csv_pairs_to_ditto_format(csv_file, output_file, 
                              left_prefix='left_', 
                              right_prefix='right_',
                              label_col='label'):
    """
    Convert CSV with pairs already defined.
    
    Assumes CSV has columns like:
    - left_title, left_brand, left_price, ...
    - right_title, right_brand, right_price, ...
    - label (0 or 1)
    """
    
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        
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
    
    print(f"✓ Converted pairs from {csv_file} to {output_file}")


# Example usage
if __name__ == '__main__':
    # Example 1: Single CSV (creates entries, not pairs)
    # csv_to_ditto_format('products.csv', 'products_ditto.txt')
    
    # Example 2: CSV with pairs already defined
    # csv_pairs_to_ditto_format('product_pairs.csv', 'pairs_ditto.txt')
    
    print("See examples in CSV_TO_DITTO_GUIDE.md")











