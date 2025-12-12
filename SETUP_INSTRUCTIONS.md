# Ditto Setup Instructions

## Python Version Requirements

### Recommended: Python 3.8 or 3.9
The original Ditto code was designed for **Python 3.7.7**, but **Python 3.8 or 3.9** works best with the original package versions while being more modern.

### Using Python 3.13 (Current)
If you're using Python 3.13, you'll need updated package versions. The notebook will handle this automatically.

## Installation Steps

### Option 1: Using Python 3.8/3.9 (Recommended)

1. **Create a virtual environment:**
   ```bash
   # Using conda (recommended)
   conda create -n ditto python=3.8
   conda activate ditto
   
   # Or using venv
   python3.8 -m venv ditto_env
   # On Windows:
   ditto_env\Scripts\activate
   # On Linux/Mac:
   source ditto_env/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_lg
   ```

3. **Install Jupyter and ipykernel:**
   ```bash
   pip install ipykernel jupyter
   python -m ipykernel install --user --name=ditto --display-name "Python (Ditto)"
   ```

### Option 2: Using Python 3.13 (Current Setup)

1. **Install ipykernel (already done):**
   ```bash
   python -m pip install ipykernel -U --user --force-reinstall
   ```

2. **Install updated packages:**
   ```bash
   # Install CPU-only PyTorch
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   
   # Install other dependencies
   pip install transformers scikit-learn numpy scipy tqdm jsonlines spacy nltk regex sentencepiece
   
   # Download spaCy model
   python -m spacy download en_core_web_lg
   ```

3. **Or use the updated requirements file:**
   ```bash
   pip install -r requirements_cpu_py313.txt
   python -m spacy download en_core_web_lg
   ```

## Running the Notebook

1. **Open Jupyter:**
   ```bash
   jupyter notebook
   ```

2. **Select the kernel:**
   - If using Python 3.8/3.9: Select "Python (Ditto)" kernel
   - If using Python 3.13: Select "Python 3.13.9" kernel

3. **Run the notebook:**
   - Open `ditto_training.ipynb`
   - Run all cells sequentially

## Troubleshooting

### Issue: "ipykernel not found"
**Solution:** Run:
```bash
python -m pip install ipykernel -U --user --force-reinstall
```

### Issue: Package version conflicts
**Solution:** Use a virtual environment with Python 3.8 or 3.9

### Issue: "No module named 'ditto_light'"
**Solution:** Make sure you're running the notebook from the Ditto project root directory

### Issue: CUDA errors (if on CPU)
**Solution:** The notebook is configured for CPU-only. Make sure you install CPU-only PyTorch:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

## Summary

- **Best Python version:** 3.8 or 3.9
- **Current setup:** Python 3.13 (works with updated packages)
- **ipykernel:** Already installed ✓
- **Next step:** Install packages using the notebook's installation cell or follow Option 2 above













