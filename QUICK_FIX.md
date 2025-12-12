# Quick Fix for Import Errors

## ⚠️ IMPORTANT: Restart Kernel First!

**Before doing anything else:**
1. In Jupyter: Click **Kernel → Restart Kernel** (or press the restart button)
2. This clears all cached imports and is often the solution

## If Restart Doesn't Work:

### Option 1: Add This Cell BEFORE Your Import Cell

Insert a new cell before your import cell and run this:

```python
# Clear cache and reload modules
import sys
import os
import importlib

# Ensure current directory is in path
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())

# Clear cached ditto_light modules
for mod in list(sys.modules.keys()):
    if mod.startswith('ditto_light'):
        del sys.modules[mod]

print("✓ Cache cleared. Now run your import cell.")
```

### Option 2: Update Your Import Cell

Replace your current import cell with this improved version:

```python
# Import required libraries
import os
import sys
import json
import torch
import numpy as np
import random
from pathlib import Path
import importlib

# Add the current directory to path
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())

# Clear any cached ditto_light modules
modules_to_reload = ['ditto_light', 'ditto_light.ditto', 'ditto_light.dataset', 
                     'ditto_light.summarize', 'ditto_light.knowledge', 'ditto_light.augment']
for mod_name in modules_to_reload:
    if mod_name in sys.modules:
        try:
            importlib.reload(sys.modules[mod_name])
        except:
            if mod_name in sys.modules:
                del sys.modules[mod_name]

# Import Ditto modules
try:
    from ditto_light.dataset import DittoDataset
    from ditto_light.ditto import train, evaluate, DittoModel
    from ditto_light.summarize import Summarizer
    from ditto_light.knowledge import *
    from torch.utils import data
    print("✓ All Ditto modules imported successfully")
except ImportError as e:
    print(f"✗ Error importing modules: {e}")
    print("\nTroubleshooting:")
    print("1. Restart kernel (Kernel → Restart)")
    print("2. Make sure you're in Ditto project root")
    print("3. Check that ditto_light/ditto.py exists")
    import traceback
    traceback.print_exc()
    raise
except Exception as e:
    print(f"✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    raise

# Check versions
print(f"\nPython version: {sys.version.split()[0]}")
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"Device: {'CUDA' if torch.cuda.is_available() else 'CPU'}")
```

## Common Error Messages and Solutions

### "cannot import name 'AdamW'"
- **Solution:** Restart kernel - the fix is already in `ditto_light/ditto.py`

### "No module named 'ditto_light'"
- **Solution:** Make sure you're running the notebook from the Ditto project root directory
- Check: `os.getcwd()` should show the Ditto folder

### "Import works in terminal but not Jupyter"
- **Solution:** Jupyter might be using a different Python environment
- Check: Run `!python --version` in a notebook cell
- Verify it matches your terminal Python version

## Still Not Working?

Run this diagnostic cell to identify the exact issue:

```python
import sys
import os

print("Current directory:", os.getcwd())
print("ditto_light exists:", os.path.exists('ditto_light'))
print("ditto_light/ditto.py exists:", os.path.exists('ditto_light/ditto.py'))

# Try importing directly
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location("ditto", "ditto_light/ditto.py")
    print("✓ Can load ditto.py file")
except Exception as e:
    print(f"✗ Cannot load ditto.py: {e}")
```

## Summary

1. **Restart kernel** (most important!)
2. **Clear cache** (use Option 1 above)
3. **Update import cell** (use Option 2 above)
4. **Run diagnostic** if still failing

The code fixes are already in place - you just need to clear the cached imports!













