# CSV to Ditto Format Conversion Guide

## Overview

This guide shows you how to convert CSV files to Ditto's COL/VAL format for entity matching.

## Ditto Format

Ditto expects data in this format:
```
COL <attribute1> VAL <value1> COL <attribute2> VAL <value2> ... \t COL <attribute1> VAL <value1> ... \t <label>
```

Where:
- `COL` = start of attribute name
- `VAL` = start of attribute value
- `\t` = tab separator
- `<label>` = 0 (no-match) or 1 (match)

## Conversion Scenarios

### Scenario 1: Single CSV File (Products/Records)

**Your CSV:**
```csv
title,brand,price,category
iPhone 13,Apple,799,Electronics
Samsung Galaxy,Samsung,699,Electronics
```

**Converted Ditto Format:**
```
COL title VAL iPhone 13 COL brand VAL Apple COL price VAL 799 COL category VAL Electronics
COL title VAL Samsung Galaxy COL brand VAL Samsung COL price VAL 699 COL category VAL Electronics
```

**Python Code:**
```python
import csv

def csv_to_ditto_single(csv_file, output_file):
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        
        for row in reader:
            parts = []
            for col, val in row.items():
                if val and str(val).strip():
                    parts.append(f"COL {col} VAL {str(val).strip()}")
            
            if parts:
                f_out.write(" ".join(parts) + "\n")

# Usage
csv_to_ditto_single('products.csv', 'products_ditto.txt')
```

---

### Scenario 2: CSV with Pairs Already Defined

**Your CSV:**
```csv
left_title,left_brand,left_price,right_title,right_brand,right_price,label
iPhone 13,Apple,799,iphone 13 pro,Apple,999,1
iPhone 13,Apple,799,Samsung Galaxy,Samsung,699,0
```

**Converted Ditto Format:**
```
COL title VAL iPhone 13 COL brand VAL Apple COL price VAL 799	COL title VAL iphone 13 pro COL brand VAL Apple COL price VAL 999	1
COL title VAL iPhone 13 COL brand VAL Apple COL price VAL 799	COL title VAL Samsung Galaxy COL brand VAL Samsung COL price VAL 699	0
```

**Python Code:**
```python
import csv

def csv_pairs_to_ditto(csv_file, output_file):
    with open(csv_file, 'r', encoding='utf-8') as f_in, \
         open(output_file, 'w', encoding='utf-8') as f_out:
        
        reader = csv.DictReader(f_in)
        
        for row in reader:
            # Left entry
            left_parts = []
            for col, val in row.items():
                if col.startswith('left_') and val and str(val).strip():
                    attr = col.replace('left_', '')
                    left_parts.append(f"COL {attr} VAL {str(val).strip()}")
            
            # Right entry
            right_parts = []
            for col, val in row.items():
                if col.startswith('right_') and val and str(val).strip():
                    attr = col.replace('right_', '')
                    right_parts.append(f"COL {attr} VAL {str(val).strip()}")
            
            # Label
            label = str(row.get('label', '0')).strip()
            if label.lower() in ['true', '1', 'yes', 'match']:
                label = '1'
            else:
                label = '0'
            
            # Write pair
            left_str = " ".join(left_parts)
            right_str = " ".join(right_parts)
            f_out.write(f"{left_str}\t{right_str}\t{label}\n")

# Usage
csv_pairs_to_ditto('pairs.csv', 'pairs_ditto.txt')
```

---

### Scenario 3: Two Separate CSV Files (Need to Create Pairs)

**File 1 (walmart.csv):**
```csv
id,title,brand,price
1,iPhone 13,Apple,799
2,Samsung Galaxy,Samsung,699
```

**File 2 (amazon.csv):**
```csv
id,title,brand,price
1,iphone 13 pro,Apple,999
2,galaxy s21,Samsung,699
```

**Match File (matches.csv):**
```csv
id1,id2,label
1,1,1
2,2,1
```

**Python Code:**
```python
import csv

def create_pairs_from_two_csvs(csv1, csv2, match_file, output_file):
    # Read first CSV
    entries1 = {}
    with open(csv1, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            entry_id = row['id']
            parts = []
            for col, val in row.items():
                if col != 'id' and val and str(val).strip():
                    parts.append(f"COL {col} VAL {str(val).strip()}")
            entries1[entry_id] = " ".join(parts)
    
    # Read second CSV
    entries2 = {}
    with open(csv2, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            entry_id = row['id']
            parts = []
            for col, val in row.items():
                if col != 'id' and val and str(val).strip():
                    parts.append(f"COL {col} VAL {str(val).strip()}")
            entries2[entry_id] = " ".join(parts)
    
    # Create pairs from match file
    with open(output_file, 'w', encoding='utf-8') as f_out:
        with open(match_file, 'r', encoding='utf-8') as f_match:
            reader = csv.DictReader(f_match)
            for row in reader:
                id1 = row['id1']
                id2 = row['id2']
                label = row['label']
                
                if id1 in entries1 and id2 in entries2:
                    f_out.write(f"{entries1[id1]}\t{entries2[id2]}\t{label}\n")

# Usage
create_pairs_from_two_csvs('walmart.csv', 'amazon.csv', 'matches.csv', 'pairs_ditto.txt')
```

---

## Using the Provided Scripts

### Option 1: Use `csv_to_ditto_format.py` (Full-featured)

**Single CSV:**
```bash
python csv_to_ditto_format.py single products.csv products_ditto.txt
```

**Two CSV files with pairs:**
```bash
python csv_to_ditto_format.py pairs walmart.csv amazon.csv pairs_ditto.txt --match-file matches.csv
```

**CSV with pairs already defined:**
```bash
python csv_to_ditto_format.py combined pairs.csv output.txt \
    --left-columns left_title left_brand left_price \
    --right-columns right_title right_brand right_price \
    --label-column label
```

### Option 2: Use `csv_to_ditto_example.py` (Simple template)

Edit the file and uncomment the example you need, then run:
```bash
python csv_to_ditto_example.py
```

---

## Common Issues and Solutions

### Issue 1: Empty Values
**Solution:** The scripts automatically skip empty values.

### Issue 2: Special Characters
**Solution:** The scripts handle UTF-8 encoding. If you have issues, ensure your CSV is UTF-8 encoded.

### Issue 3: Different Column Names
**Solution:** Modify the column name mapping in the script to match your CSV structure.

### Issue 4: Need to Create Pairs
**Solution:** 
- If you have a match file, use Scenario 3
- If you need to create all pairs, use the `csv_to_ditto_format.py` script with `--match-file` option
- **Warning:** All pairs can be very large (N×M pairs for N and M entries)

---

## Quick Example

**Your CSV (`my_products.csv`):**
```csv
title,brand,price,category
iPhone 13,Apple,799,Electronics
Samsung Galaxy,Samsung,699,Electronics
```

**Run:**
```python
import csv

with open('my_products.csv', 'r') as f_in, open('output.txt', 'w') as f_out:
    reader = csv.DictReader(f_in)
    for row in reader:
        parts = [f"COL {k} VAL {v}" for k, v in row.items() if v]
        f_out.write(" ".join(parts) + "\n")
```

**Output (`output.txt`):**
```
COL title VAL iPhone 13 COL brand VAL Apple COL price VAL 799 COL category VAL Electronics
COL title VAL Samsung Galaxy COL brand VAL Samsung COL price VAL 699 COL category VAL Electronics
```

---

## Next Steps

1. **Convert your CSV** using one of the methods above
2. **Create pairs** if you have single entries (you'll need to define which entries match)
3. **Add labels** (0 for no-match, 1 for match)
4. **Use in Ditto** - the converted file can be used directly in your training notebook











