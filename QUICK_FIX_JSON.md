# Quick Fix: JSON Import Error

## ✅ Fixed

The `json` import has been added to Cell 20 (iTunes-Amazon configuration cell).

## If You Still Get the Error

### Option 1: Run the Import Cell First
Make sure you've run **Cell 3** (the main import cell) which includes:
```python
import json
```

### Option 2: Add Import Manually
If you're running cells out of order, add this at the beginning of Cell 20:
```python
import json
```

### Option 3: Restart Kernel and Run All
1. **Kernel → Restart Kernel**
2. Run cells sequentially from the beginning
3. This ensures all imports are available

## Verification

After the fix, Cell 20 should start with:
```python
# Load iTunes-Amazon task configuration
import json  # Ensure json is imported

with open('configs.json', 'r') as f:
    configs = json.load(f)
    ...
```

This should resolve the NameError!











