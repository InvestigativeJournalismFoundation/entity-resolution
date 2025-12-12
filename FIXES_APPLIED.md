# Fixes Applied for Python 3.13 Compatibility

## Issues Fixed

### 1. ✅ AdamW Import Error
**Problem:** `AdamW` was removed from `transformers` in version 4.21.0+ and moved to `torch.optim`

**Solution:** Updated `ditto_light/ditto.py` to:
- Try importing from `torch.optim` first (newer versions)
- Fall back to `transformers` (older versions)
- Added fallback to `torch.optim.Adam` if both fail

**Files Modified:**
- `ditto_light/ditto.py` - Fixed AdamW import
- `ditto_training.ipynb` - Fixed AdamW import in optimizer setup cell

### 2. ✅ Python Cache Cleared
**Problem:** Python was using cached `.pyc` files with old imports

**Solution:** Cleared all `__pycache__` directories and `.pyc` files

### 3. ✅ Optional Dependencies
**Problem:** `tensorboardX` and `apex` are optional but code assumed they exist

**Solution:** Added try-except blocks to make them optional:
- `tensorboardX` - Optional (for logging)
- `apex` - Optional (for fp16 training, not needed for CPU)

## Next Steps

1. **Restart your Jupyter kernel** to clear any cached imports
2. **Re-run the notebook cells** from the beginning
3. The imports should now work correctly

## Testing

After restarting the kernel, run:
```python
from ditto_light.ditto import DittoModel, evaluate
from torch.optim import AdamW
print("✓ All imports successful!")
```

## Additional Notes

- The `tqdm` warning about `ipywidgets` is harmless - it just means progress bars won't be interactive in Jupyter
- To fix the tqdm warning (optional): `pip install ipywidgets`













