# Quick Start Guide - Ditto Entity Matching

## ✅ ipykernel Installation (COMPLETED)
ipykernel has been successfully installed for Python 3.13.9.

## Python Version Recommendation

### ⚠️ Important: Python Version Compatibility

**Original Ditto Requirements:**
- Python 3.7.7 (original requirement)
- PyTorch 1.9 (old version)
- Old package versions

**Your Current Setup:**
- Python 3.13.9 ✓
- ipykernel installed ✓

### Recommended Options:

#### Option 1: Use Python 3.13 (Easiest - Current Setup)
- ✅ Already have Python 3.13.9
- ✅ ipykernel installed
- ⚠️ Need updated package versions (notebook handles this)
- **Action:** Just run the notebook - it will install compatible packages

#### Option 2: Use Python 3.8 or 3.9 (Most Compatible)
- ✅ Works with original package versions
- ✅ Better compatibility with original code
- ⚠️ Need to install Python 3.8/3.9
- **Action:** Create a new environment (see SETUP_INSTRUCTIONS.md)

## Next Steps

### For Python 3.13 (Your Current Setup):

1. **Open the notebook:** `ditto_training.ipynb`

2. **Run the installation cell (Cell 2):**
   - It will detect Python 3.13
   - Automatically install compatible packages
   - Download spaCy model

3. **Continue with the rest of the notebook**

### Quick Install Command (if needed):
```bash
# Install CPU-only PyTorch for Python 3.13
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Install other dependencies
pip install transformers scikit-learn numpy scipy tqdm jsonlines spacy nltk regex sentencepiece

# Download spaCy model
python -m spacy download en_core_web_lg
```

## Summary

| Item | Status | Notes |
|------|--------|-------|
| Python Version | 3.13.9 | ✓ Working, but needs updated packages |
| ipykernel | Installed | ✓ Ready to use |
| Recommended Python | 3.8-3.9 | For best compatibility |
| Current Setup | Ready | Can proceed with notebook |

**You're ready to go!** Just open the notebook and run the cells. The installation cell will handle package compatibility automatically.













