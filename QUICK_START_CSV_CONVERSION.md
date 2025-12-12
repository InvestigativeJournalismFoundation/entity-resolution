# Quick Start: CSV to Ditto Format

## 🚀 Fastest Way (3 Steps)

### Step 1: Edit `simple_csv_converter.py`
Open the file and change:
```python
CSV_FILE = 'your_file.csv'  # ← Change this to your CSV file
OUTPUT_FILE = 'output_ditto.txt'  # ← Change this to desired output
```

### Step 2: Run the script
```bash
python simple_csv_converter.py
```

### Step 3: Use the output
The converted file is ready to use in your Ditto training!

---

## 📋 What You Get

**Input CSV:**
```csv
title,brand,price
iPhone 13,Apple,799
Samsung Galaxy,Samsung,699
```

**Output Ditto Format:**
```
COL title VAL iPhone 13 COL brand VAL Apple COL price VAL 799
COL title VAL Samsung Galaxy COL brand VAL Samsung COL price VAL 699
```

---

## 🔄 If Your CSV Has Pairs

If your CSV looks like this:
```csv
left_title,left_brand,right_title,right_brand,label
iPhone 13,Apple,iphone 13 pro,Apple,1
```

Then in `simple_csv_converter.py`, set:
```python
HAS_PAIRS = True
LEFT_PREFIX = 'left_'
RIGHT_PREFIX = 'right_'
LABEL_COLUMN = 'label'
```

---

## 📚 More Options

- **Full-featured script**: `csv_to_ditto_format.py` (command-line tool)
- **Examples**: `csv_to_ditto_example.py` (template code)
- **Complete guide**: `CSV_TO_DITTO_GUIDE.md` (detailed documentation)

---

## ⚠️ Important Notes

1. **Encoding**: CSV files should be UTF-8 encoded
2. **Empty values**: Automatically skipped
3. **Pairs**: If you have single entries, you'll need to create pairs separately
4. **Labels**: For pairs, use 0 (no-match) or 1 (match)

---

## 💡 Example Use Cases

### Use Case 1: Single Product List
```python
# Your CSV: products.csv
# Columns: title, brand, price, category
# Output: One entry per line (not pairs yet)
```

### Use Case 2: Product Pairs
```python
# Your CSV: pairs.csv
# Columns: left_title, left_brand, right_title, right_brand, label
# Output: Pairs ready for training
```

### Use Case 3: Two Separate Files
```python
# File 1: walmart.csv
# File 2: amazon.csv
# Match file: matches.csv (id1, id2, label)
# Use: csv_to_ditto_format.py pairs ...
```











