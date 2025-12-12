# Ditto Model Input Data Explanation

## 📊 Overview

The Ditto model receives **pairs of data entries** (e.g., product records from Walmart and Amazon) and determines if they refer to the same real-world entity (match = 1) or different entities (no-match = 0).

## 📝 Raw Data Format

### File Structure
Each line in the training/test files contains **3 parts separated by tabs (`\t`)**:

```
<entry_1> \t <entry_2> \t <label>
```

Where:
- **`<entry_1>`**: First data entry (serialized)
- **`<entry_2>`**: Second data entry (serialized)  
- **`<label>`**: `0` (no-match) or `1` (match)

### Example from Your Dataset

```
COL title VAL elite screens cinewhite cinema235 series fixed frame wide screen - 85 diagonal COL category VAL electronics - general COL brand VAL elite screens COL modelno VAL r85wh1-wide COL price VAL 409.0 	COL title VAL cinegray ezframe series fixed frame screen - 150 diagonal COL category VAL projection screens COL brand VAL elite COL modelno VAL  COL price VAL 879.0 	0
```

**Breaking it down:**

**Entry 1 (Walmart product):**
```
COL title VAL elite screens cinewhite cinema235 series fixed frame wide screen - 85 diagonal 
COL category VAL electronics - general 
COL brand VAL elite screens 
COL modelno VAL r85wh1-wide 
COL price VAL 409.0
```

**Entry 2 (Amazon product):**
```
COL title VAL cinegray ezframe series fixed frame screen - 150 diagonal 
COL category VAL projection screens 
COL brand VAL elite 
COL modelno VAL  
COL price VAL 879.0
```

**Label:** `0` (These are NOT the same product - different screen sizes)

## 🔄 Data Serialization Format

### Special Tokens
- **`COL`**: Marks the start of an attribute name (column name)
- **`VAL`**: Marks the start of an attribute value

### Serialization Pattern
```
COL <attribute_name> VAL <attribute_value> COL <attribute_name> VAL <attribute_value> ...
```

### Attributes in Walmart-Amazon Dataset
- `title`: Product title/name
- `category`: Product category
- `brand`: Brand name
- `modelno`: Model number
- `price`: Product price

## 🔧 Data Processing Pipeline

### Step 1: File Reading
```python
# From ditto_light/dataset.py
for line in lines:
    s1, s2, label = line.strip().split('\t')  # Split by tab
    self.pairs.append((s1, s2))              # Store pair
    self.labels.append(int(label))            # Store label (0 or 1)
```

### Step 2: Tokenization
The serialized entries are tokenized using a pre-trained language model tokenizer (DistilBERT in your case):

```python
# From ditto_light/dataset.py
x = self.tokenizer.encode(
    text=left,           # Entry 1
    text_pair=right,     # Entry 2
    max_length=max_len,  # Max sequence length (64 in your case)
    truncation=True      # Truncate if too long
)
```

**What happens:**
1. Tokenizer converts text to token IDs
2. Adds special tokens: `[CLS]`, `[SEP]` (for BERT-style models)
3. Truncates to max length (64 tokens)
4. Returns a list of token IDs: `[101, 2345, 6789, ..., 102]`

### Step 3: Batching
Multiple examples are batched together and padded to the same length:

```python
# Padding shorter sequences with 0s
maxlen = max([len(x) for x in x12])
x12 = [xi + [0]*(maxlen - len(xi)) for xi in x12]
```

### Step 4: Model Input
The model receives:
- **Input tensor**: Shape `(batch_size, max_seq_length)` containing token IDs
- **Labels**: Shape `(batch_size,)` containing 0 or 1

## 📐 Example: Complete Data Flow

### Input File Line:
```
COL title VAL apple iphone 13 COL brand VAL apple COL price VAL 799.0	COL title VAL iphone 13 pro COL brand VAL apple COL price VAL 999.0	1
```

### After Parsing:
- **Entry 1**: `"COL title VAL apple iphone 13 COL brand VAL apple COL price VAL 799.0"`
- **Entry 2**: `"COL title VAL iphone 13 pro COL brand VAL apple COL price VAL 999.0"`
- **Label**: `1` (match - same product, different variants)

### After Tokenization (simplified):
```
[CLS] COL title VAL apple iphone 13 COL brand VAL apple COL price VAL 799.0 [SEP] COL title VAL iphone 13 pro COL brand VAL apple COL price VAL 999.0 [SEP]
```

Token IDs (example):
```
[101, 2345, 6789, ..., 102, 3456, 7890, ..., 102]
```

### After Batching:
```
Tensor shape: (batch_size=8, max_len=64)
Each row is a tokenized pair, padded to length 64
```

## 🎯 What the Model Sees

1. **Tokenized sequences**: Text converted to numbers (token IDs)
2. **Pair representation**: Both entries in one sequence, separated by `[SEP]`
3. **Padded batches**: All sequences in a batch have the same length
4. **Labels**: Binary classification (0 = no-match, 1 = match)

## 📊 Your Current Dataset

From `train_50.txt`:
- **50 training samples**
- **Format**: Tab-separated entries with labels
- **Attributes**: title, category, brand, modelno, price
- **Label distribution**: 
  - Match (1): ~4 samples
  - No-match (0): ~46 samples

## 🔍 Key Points

1. **Serialization**: Structured data (tables) → Text format using COL/VAL tokens
2. **Tokenization**: Text → Token IDs using DistilBERT tokenizer
3. **Pair encoding**: Both entries combined into one sequence
4. **Binary classification**: Model predicts 0 (no-match) or 1 (match)

## 💡 Why This Format?

- **Language model compatibility**: Pre-trained models (BERT, DistilBERT) work with text
- **Structured information preservation**: COL/VAL tokens maintain attribute structure
- **Pair comparison**: Both entries in one sequence allows the model to compare them directly
- **Flexible**: Can handle different numbers of attributes per entry











