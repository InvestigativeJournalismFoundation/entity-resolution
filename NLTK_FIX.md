# NLTK Stopwords Fix

## Problem
```
LookupError: Resource stopwords not found.
Please use the NLTK Downloader to obtain the resource:
>>> import nltk
>>> nltk.download('stopwords')
```

## Solution

### Option 1: Run the Updated Installation Cell
The installation cell (Cell 2) has been updated to automatically download NLTK stopwords. Just run it:

```python
# This is now in Cell 2 - just run it
import nltk
nltk.download('stopwords', quiet=True)
```

### Option 2: Quick Fix Cell
Add and run this cell before your import cell:

```python
# Download NLTK stopwords
import nltk
try:
    nltk.data.find('corpora/stopwords')
    print("✓ NLTK stopwords already available")
except LookupError:
    print("Downloading NLTK stopwords...")
    nltk.download('stopwords', quiet=True)
    print("✓ NLTK stopwords downloaded")
```

### Option 3: Manual Download
Run this in a Python terminal or notebook cell:

```python
import nltk
nltk.download('stopwords')
```

## Why This Happens

The `ditto_light/summarize.py` file uses NLTK stopwords for text summarization. NLTK requires you to download data corpora separately - they're not included in the package installation.

## Verification

After downloading, verify it works:

```python
from nltk.corpus import stopwords
print(f"✓ Stopwords loaded: {len(stopwords.words('english'))} words")
```

## Additional NLTK Data (if needed)

If you encounter other NLTK errors, you may need:

```python
import nltk
nltk.download('punkt')
nltk.download('averaged_perceptron_tagger')
```

But for Ditto, you only need `stopwords`.













