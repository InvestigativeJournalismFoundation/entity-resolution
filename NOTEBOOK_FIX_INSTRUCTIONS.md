# Quick Fix Instructions

## ✅ Fixed Files
1. **`ditto_light/ditto.py`** - AdamW import fixed ✓
2. **Python cache cleared** ✓

## ⚠️ Manual Fix Needed for Notebook

The notebook cell needs a small fix. Here's what to do:

### Step 1: Find the Cell
Look for the cell that says:
```python
# Setup optimizer and scheduler
from transformers import AdamW, get_linear_schedule_with_warmup
```

### Step 2: Replace the Import
Change this line:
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

### Step 3: Restart Kernel
1. In Jupyter: **Kernel → Restart Kernel**
2. This clears any cached imports

### Step 4: Re-run Cells
Run all cells from the beginning

## Alternative: Quick Python Fix

Or run this in a new cell before the optimizer setup:
```python
# Fix AdamW import
try:
    from torch.optim import AdamW
except ImportError:
    from transformers import AdamW
```

Then the optimizer cell will work.

## Summary

- ✅ `ditto_light/ditto.py` is fixed
- ✅ Cache cleared
- ⚠️ Notebook cell needs manual update (or use alternative above)
- ✅ After restarting kernel, everything should work













