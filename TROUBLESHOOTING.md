# Troubleshooting Guide

## If you're getting import errors in Jupyter:

### Step 1: Restart Kernel
**CRITICAL:** You MUST restart the Jupyter kernel after fixing the code files.

1. In Jupyter: Click **Kernel → Restart Kernel**
2. Or use the restart button in the toolbar
3. This clears all cached imports

### Step 2: Clear Python Cache (if restart doesn't work)
Run this in a terminal from the project directory:
```bash
# Windows PowerShell
Get-ChildItem -Path "ditto_light" -Filter "__pycache__" -Recurse -Directory | Remove-Item -Recurse -Force
Get-ChildItem -Path "ditto_light" -Filter "*.pyc" -Recurse | Remove-Item -Force

# Or manually delete:
# ditto_light/__pycache__/
```

### Step 3: Verify Imports
Run this diagnostic cell in your notebook:

```python
import sys
import os

# Check current directory
print(f"Current directory: {os.getcwd()}")
print(f"Python path includes: {os.getcwd() in sys.path}")

# Check if files exist
print(f"\nChecking files:")
print(f"  ditto_light/ditto.py exists: {os.path.exists('ditto_light/ditto.py')}")
print(f"  ditto_light/dataset.py exists: {os.path.exists('ditto_light/dataset.py')}")

# Try importing
try:
    import torch
    print(f"\n✓ PyTorch version: {torch.__version__}")
except ImportError as e:
    print(f"\n✗ PyTorch import failed: {e}")

try:
    from transformers import AutoModel
    print(f"✓ Transformers imported")
except ImportError as e:
    print(f"✗ Transformers import failed: {e}")

try:
    from torch.optim import AdamW
    print(f"✓ AdamW from torch.optim")
except ImportError:
    try:
        from transformers import AdamW
        print(f"✓ AdamW from transformers (old version)")
    except ImportError as e:
        print(f"✗ AdamW import failed: {e}")

# Test Ditto imports
try:
    sys.path.insert(0, os.getcwd())
    from ditto_light.dataset import DittoDataset
    print(f"✓ DittoDataset imported")
except ImportError as e:
    print(f"✗ DittoDataset import failed: {e}")

try:
    from ditto_light.ditto import DittoModel
    print(f"✓ DittoModel imported")
except ImportError as e:
    print(f"✗ DittoModel import failed: {e}")
    import traceback
    traceback.print_exc()
```

### Step 4: Common Issues

#### Issue: "cannot import name 'AdamW'"
**Solution:** The kernel is using cached code. Restart the kernel and try again.

#### Issue: "No module named 'ditto_light'"
**Solution:** Make sure you're running the notebook from the Ditto project root directory.

#### Issue: Import works in terminal but not in Jupyter
**Solution:** 
1. Restart kernel
2. Check that Jupyter is using the same Python environment
3. Run: `!python --version` in a notebook cell to verify

### Step 5: Nuclear Option - Reinstall in Notebook
If nothing works, run this in a notebook cell:

```python
import subprocess
import sys

# Reinstall packages
subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "torch", "transformers", "scikit-learn"])

# Restart kernel after this
print("Packages reinstalled. Please restart kernel now!")
```

## Quick Fix Cell

Add this cell at the very beginning of your notebook (before any imports):

```python
# Fix imports and clear cache
import sys
import os
import importlib

# Add current directory to path
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())

# Clear any cached modules
if 'ditto_light' in sys.modules:
    importlib.reload(sys.modules['ditto_light'])
    if 'ditto_light.ditto' in sys.modules:
        importlib.reload(sys.modules['ditto_light.ditto'])
    if 'ditto_light.dataset' in sys.modules:
        importlib.reload(sys.modules['ditto_light.dataset'])

print("✓ Path and cache cleared")
```













