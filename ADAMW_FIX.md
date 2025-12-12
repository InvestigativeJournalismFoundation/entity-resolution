# AdamW Import Fix - Quick Solution

## ✅ Automatic Fix Applied

I've created a script to fix the notebook. Run this in your terminal:

```bash
python fix_adamw_import.py
```

## 🔧 Manual Fix (if script doesn't work)

### Find the Cell
Look for the cell that contains:
```python
# Setup optimizer and scheduler
from transformers import AdamW, get_linear_schedule_with_warmup
```

### Replace the Import
Change this:
```python
from transformers import AdamW, get_linear_schedule_with_warmup
```

To this:
```python
from transformers import get_linear_schedule_with_warmup

# Handle AdamW import - moved to torch.optim in newer transformers versions
try:
    from torch.optim import AdamW
except ImportError:
    from transformers import AdamW
```

## 🚀 Quick Fix Cell (Alternative)

Or add this cell **BEFORE** your optimizer setup cell:

```python
# Fix AdamW import for Python 3.13
try:
    from torch.optim import AdamW
except ImportError:
    from transformers import AdamW

print("✓ AdamW imported successfully")
```

Then your optimizer cell will work!

## ✅ Verification

After fixing, test it:
```python
from torch.optim import AdamW
print("✓ AdamW works!")
```

## Summary

- **Problem:** AdamW moved from `transformers` to `torch.optim` in newer versions
- **Solution:** Import from `torch.optim` first, fallback to `transformers`
- **Action:** Run the fix script or manually update the cell












