# Sparse Supplier Dataset Training Guide

## Overview
This guide explains which cells to run in `ditto_training.ipynb` to train and evaluate the Ditto model on the sparse supplier dataset.

## Prerequisites
Before running the sparse dataset cells, make sure you have:
1. ✅ Created the sparse dataset files (run cells 66-68 if not already done)
2. ✅ Run the initial setup cells (Cells 1-2) for NLTK and package installation
3. ✅ Run the import cell (Cell 3) to import Ditto modules

## Required Cells to Run

### Step 1: Initial Setup (If not already run)
**Run these cells first if you haven't already:**

- **Cell 1**: Download NLTK stopwords
- **Cell 2**: Install required packages
- **Cell 3**: Import Ditto modules (`from ditto_light.dataset import DittoDataset`, etc.)

### Step 2: Sparse Dataset Training (New Cells)

Run these cells in order:

1. **Cell 70**: Configuration for Sparse Supplier Dataset
   - Sets up paths, hyperparameters, and configuration
   - **Must run first** before loading datasets

2. **Cell 71**: Load Sparse Supplier Datasets
   - Loads train, validation, and test datasets
   - Shows label distribution

3. **Cell 72**: Create Data Loaders
   - Creates PyTorch DataLoader objects for training

4. **Cell 73**: Initialize Model
   - Creates and initializes the Ditto model for sparse dataset

5. **Cell 74**: Setup Optimizer and Scheduler
   - Configures AdamW optimizer and learning rate scheduler

6. **Cell 75**: Define Training Function
   - Defines the training function for sparse dataset

7. **Cell 76**: Training Loop ⏱️ **LONG RUNNING**
   - Trains the model for 10 epochs
   - This will take significant time on CPU
   - Shows progress for each epoch
   - Saves best model checkpoints

8. **Cell 77**: Final Evaluation
   - Evaluates the trained model on test set
   - Shows detailed metrics: Accuracy, Precision, Recall, F1
   - Displays classification report and confusion matrix

## Quick Start (Minimum Cells to Run)

If you've already run the initial setup (Cells 1-3), you only need to run:

**Cells 70 → 71 → 72 → 73 → 74 → 75 → 76 → 77**

## Expected Output

After running all cells, you should see:

1. **Configuration** (Cell 70):
   - Dataset paths and hyperparameters

2. **Dataset Loading** (Cell 71):
   - Dataset sizes: 1000 train, 500 valid, 500 test
   - Label distributions showing ~5% match ratio

3. **Training Progress** (Cell 76):
   - Training loss for each epoch
   - Validation and test F1 scores
   - Best model checkpoints saved

4. **Final Results** (Cell 77):
   - Accuracy, Precision, Recall, F1 Score
   - Classification report
   - Confusion matrix

## Training Time Estimate

- **On CPU**: Approximately 30-60 minutes for 10 epochs
- **Per Epoch**: ~3-6 minutes depending on your CPU

## Model Checkpoint

The best model will be saved to:
```
checkpoints/Supplier-Sparse-Matching/model.pt
```

## Troubleshooting

1. **Import Errors**: Make sure Cell 3 (imports) has been run
2. **File Not Found**: Verify sparse dataset files exist in `data/ijf/pro_supplier_sparse/`
3. **Memory Issues**: Reduce `BATCH_SIZE_SPARSE` in Cell 70 if needed
4. **Training Too Slow**: Reduce `N_EPOCHS_SPARSE` in Cell 70 for faster testing

## Comparison with Regular Supplier Dataset

After training, you can compare results:
- **Regular Supplier**: ~12% match ratio, 3000 training samples
- **Sparse Supplier**: ~5% match ratio, 1000 training samples

The sparse dataset tests how well the model handles imbalanced data.







