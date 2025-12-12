# iTunes-Amazon Full Dataset Experiment

## Overview

The notebook has been updated to run experiments on the **FULL iTunes-Amazon dataset** using all available data from:
- `train.txt` - Full training set (~321 samples)
- `valid.txt` - Full validation set (~109 samples)
- `test.txt` - Full test set (~109 samples)

## Changes Made

### 1. Dataset Configuration
- **Removed**: 50-sample limitation
- **Using**: Full datasets directly from original files
- **No preprocessing**: All data is used as-is

### 2. Hyperparameters Updated
- **Batch size**: Increased from 8 to 16 (better for larger dataset)
- **Epochs**: Increased from 5 to 10 (more training for full dataset)
- **Max length**: 64 (unchanged)
- **Learning rate**: 3e-5 (unchanged)

### 3. Dataset Sizes
- **Training**: ~321 samples (all from train.txt)
- **Validation**: ~109 samples (all from valid.txt)
- **Test**: ~109 samples (all from test.txt)

## What the Experiment Does

1. **Loads full datasets** - All samples from train.txt, valid.txt, test.txt
2. **Trains model** - 10 epochs on full training set
3. **Validates** - Uses full validation set for model selection
4. **Tests** - Evaluates on full test set
5. **Saves model** - Checkpoint saved to `checkpoints/Structured_iTunes-Amazon/model.pt`

## Expected Results

With the full dataset, you should expect:
- **Better performance** than 50-sample version (more training data)
- **More stable training** (larger batches, more epochs)
- **More reliable evaluation** (larger test set)

## Running the Experiment

1. **Start from Cell 19** (iTunes-Amazon section)
2. **Run all cells sequentially** from Cell 19 to Cell 30
3. **Training will take longer** (~10 epochs on 321 samples)
4. **Results will be more comprehensive** (full test set evaluation)

## Notes

- The experiment is **independent** from Walmart-Amazon section
- Uses **separate model instance** (doesn't affect previous model)
- **CPU-compatible** - runs on CPU without GPU
- **Full evaluation** - shows detailed metrics on complete test set

## Output Files

- **Model checkpoint**: `checkpoints/Structured_iTunes-Amazon/model.pt`
- **Limited datasets**: Not created (using full datasets directly)











