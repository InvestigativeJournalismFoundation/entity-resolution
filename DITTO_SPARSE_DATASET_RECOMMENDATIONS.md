# Recommendations for Improving Ditto on Sparse/Imbalanced Datasets

Based on experimental results showing F1 score dropping from 88.41% (balanced) to 27.00% (sparse 5% match ratio), here are actionable recommendations for improving Ditto's performance on imbalanced entity matching tasks.

## Current Performance Summary

- **Balanced Dataset (12% match ratio)**: F1 = 88.41%
- **Sparse Dataset (5% match ratio)**: F1 = 27.00%
- **Challenge**: Model struggles with extreme class imbalance

---

## 1. Enhanced Class Weighting Strategy

### Current Implementation
- Using inverse frequency weighting: `weight = total_samples / (2 × class_count)`
- Match class receives ~19x more weight

### Recommendations

#### A. Adaptive Class Weighting
```python
# Instead of fixed weights, use adaptive weighting based on epoch
def get_adaptive_weights(epoch, base_weights, max_epochs):
    # Gradually increase minority class weight
    alpha = min(epoch / max_epochs, 1.0)
    adjusted_weights = base_weights * (1 + alpha * 2)  # Up to 3x base weight
    return adjusted_weights
```

#### B. Focal Loss Implementation
Replace `CrossEntropyLoss` with Focal Loss for better hard example focus:

```python
class FocalLoss(nn.Module):
    def __init__(self, alpha=0.25, gamma=2.0):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
    
    def forward(self, inputs, targets):
        ce_loss = F.cross_entropy(inputs, targets, reduction='none')
        pt = torch.exp(-ce_loss)
        focal_loss = self.alpha * (1 - pt) ** self.gamma * ce_loss
        return focal_loss.mean()
```

**Benefits**:
- Automatically down-weights easy examples
- Focuses learning on hard examples (boundary cases)
- Often outperforms class weighting alone

---

## 2. Threshold Optimization (Critical)

### Current Issue
- Using fixed 0.5 threshold is too high for 5% match ratio
- Optimal threshold is typically 0.1-0.3 for sparse datasets

### Recommendations

#### A. Validation-Based Threshold Selection
```python
# Find optimal threshold on validation set
def find_optimal_threshold(model, val_loader, device):
    model.eval()
    all_probs = []
    all_labels = []
    
    with torch.no_grad():
        for batch in val_loader:
            x, y = batch
            x = x.to(device)
            logits = model(x)
            probs = torch.softmax(logits, dim=1)[:, 1]
            all_probs.extend(probs.cpu().numpy())
            all_labels.extend(y.cpu().numpy())
    
    # Search for best F1 threshold
    best_threshold = 0.5
    best_f1 = 0.0
    
    for th in np.arange(0.0, 1.0, 0.01):
        predictions = (np.array(all_probs) > th).astype(int)
        f1 = f1_score(all_labels, predictions)
        if f1 > best_f1:
            best_f1 = f1
            best_threshold = th
    
    return best_threshold, best_f1
```

#### B. Per-Epoch Threshold Tuning
- Recalculate optimal threshold after each epoch
- Use validation set to find threshold that maximizes F1
- Apply this threshold to test set evaluation

#### C. ROC-PR Curve Analysis
- Plot Precision-Recall curve (better than ROC for imbalanced data)
- Choose threshold based on desired precision-recall trade-off
- Consider business requirements (e.g., prefer recall over precision)

---

## 3. Data Resampling Techniques

### A. SMOTE for Entity Matching

**Challenge**: Standard SMOTE doesn't work directly on text pairs

**Solution**: Apply SMOTE at the feature level (after encoding)

```python
from imblearn.over_sampling import SMOTE

# After getting embeddings from Ditto model
def oversample_matches(train_embeddings, train_labels):
    smote = SMOTE(sampling_strategy=0.2, random_state=42)  # Target 20% match ratio
    X_resampled, y_resampled = smote.fit_resample(train_embeddings, train_labels)
    return X_resampled, y_resampled
```

**Alternative**: Generate synthetic match pairs by:
- Paraphrasing existing match pairs
- Swapping similar attributes
- Creating variations of match examples

### B. Intelligent Undersampling

Instead of random undersampling, use:

#### 1. Tomek Links Removal
```python
from imblearn.under_sampling import TomekLinks

# Remove borderline no-match examples that are easily confused
tl = TomekLinks()
X_resampled, y_resampled = tl.fit_resample(X, y)
```

#### 2. Edited Nearest Neighbours
```python
from imblearn.under_sampling import EditedNearestNeighbours

# Remove no-match examples that are misclassified by k-NN
enn = EditedNearestNeighbours()
X_resampled, y_resampled = enn.fit_resample(X, y)
```

---

## 4. Training Strategy Improvements

### A. Two-Stage Training

**Stage 1**: Train on balanced subset
```python
# Create balanced subset (50% match, 50% no-match)
balanced_train = create_balanced_subset(train_data, match_ratio=0.5)
# Train for initial epochs
train_model(model, balanced_train, epochs=5)
```

**Stage 2**: Fine-tune on full imbalanced dataset with class weighting
```python
# Continue training on full dataset with class weights
train_model(model, full_train_data, epochs=5, class_weights=weights)
```

### B. Curriculum Learning

Start with easier examples, gradually introduce harder ones:

```python
def curriculum_learning_schedule(epoch, total_epochs):
    # Early epochs: focus on clear matches and clear no-matches
    # Later epochs: include ambiguous cases
    if epoch < total_epochs // 3:
        return "easy"  # High confidence pairs only
    elif epoch < 2 * total_epochs // 3:
        return "medium"  # Medium confidence pairs
    else:
        return "hard"  # All pairs including ambiguous
```

### C. Hard Negative Mining

Focus training on difficult examples:

```python
def hard_negative_mining(model, train_loader, device, top_k=100):
    model.eval()
    hard_examples = []
    
    with torch.no_grad():
        for batch in train_loader:
            x, y = batch
            x = x.to(device)
            logits = model(x)
            probs = torch.softmax(logits, dim=1)
            
            # Find no-match examples with high match probability (confusing)
            no_match_mask = (y == 0)
            match_probs = probs[:, 1]
            hard_indices = torch.topk(match_probs[no_match_mask], k=top_k)
            hard_examples.append((x[hard_indices], y[hard_indices]))
    
    return hard_examples
```

---

## 5. Model Architecture Modifications

### A. Add Class-Balanced Sampling in DataLoader

```python
from torch.utils.data import WeightedRandomSampler

# Calculate sample weights
class_counts = np.bincount(train_labels)
class_weights = 1.0 / class_counts
sample_weights = [class_weights[label] for label in train_labels]

# Create weighted sampler
sampler = WeightedRandomSampler(
    weights=sample_weights,
    num_samples=len(train_labels),
    replacement=True
)

train_loader = DataLoader(
    dataset,
    batch_size=batch_size,
    sampler=sampler,  # Use sampler instead of shuffle
    collate_fn=dataset.pad
)
```

### B. Ensemble Methods

Train multiple models with different strategies:

```python
# Model 1: Class-weighted loss
model1 = train_with_class_weights(...)

# Model 2: Focal loss
model2 = train_with_focal_loss(...)

# Model 3: Balanced sampling
model3 = train_with_balanced_sampling(...)

# Ensemble prediction
def ensemble_predict(models, x):
    predictions = []
    for model in models:
        pred = model(x)
        predictions.append(pred)
    # Average or vote
    return torch.mean(torch.stack(predictions), dim=0)
```

---

## 6. Data Augmentation for Match Examples

### A. Text Augmentation

```python
import nlpaug.augmenter.word as naw

def augment_match_pairs(match_pairs):
    aug = naw.SynonymAug(aug_src='wordnet')
    augmented = []
    
    for pair in match_pairs:
        # Augment both entries
        entry1_aug = aug.augment(pair['entry1'])
        entry2_aug = aug.augment(pair['entry2'])
        augmented.append({
            'entry1': entry1_aug,
            'entry2': entry2_aug,
            'label': 1
        })
    return augmented
```

### B. Field-Level Augmentation

```python
def augment_supplier_name(name):
    variations = [
        name,  # Original
        name.upper(),  # Uppercase
        name.lower(),  # Lowercase
        name.replace(' Inc.', ' Incorporated'),  # Abbreviation expansion
        name.replace(' Ltd.', ' Limited'),
        name.replace(' & ', ' and '),  # Symbol replacement
    ]
    return variations
```

---

## 7. Evaluation Metrics for Imbalanced Data

### Recommended Metrics (in order of importance):

1. **F1 Score (Match class)**: Primary metric for minority class
2. **Precision-Recall AUC**: Better than ROC-AUC for imbalanced data
3. **Matthews Correlation Coefficient (MCC)**: Balanced metric
4. **Macro-averaged F1**: Treats both classes equally
5. **Balanced Accuracy**: Average of per-class recall

**Avoid**: Accuracy and weighted-averaged F1 (misleading for imbalanced data)

---

## 8. Hyperparameter Tuning for Imbalanced Data

### Recommended Adjustments:

```python
# Learning rate: Slightly lower for stable training
learning_rate = 1e-5  # Instead of 3e-5

# Batch size: Smaller batches for better gradient estimates
batch_size = 8  # Instead of 16

# Epochs: More epochs needed for imbalanced data
epochs = 15  # Instead of 10

# Weight decay: Slightly higher to prevent overfitting
weight_decay = 0.01  # Instead of default

# Learning rate schedule: More gradual decay
scheduler = CosineAnnealingLR(optimizer, T_max=epochs)
```

---

## 9. Implementation Priority

### High Priority (Immediate Impact):
1. ✅ **Threshold Optimization** - Already implemented, ensure it's used
2. ✅ **Class Weighting** - Already implemented, verify weights are correct
3. **Focal Loss** - Replace weighted cross-entropy
4. **Validation-based threshold selection** - Per-epoch tuning

### Medium Priority (Significant Improvement):
5. **SMOTE or Synthetic Match Generation**
6. **Two-stage training** (balanced → imbalanced)
7. **Hard negative mining**
8. **Weighted random sampling** in DataLoader

### Low Priority (Incremental Gains):
9. **Ensemble methods**
10. **Data augmentation**
11. **Curriculum learning**
12. **Advanced undersampling** (Tomek Links, ENN)

---

## 10. Expected Improvements

Implementing the high and medium priority recommendations should achieve:

| Metric | Current | Target | Improvement |
|--------|---------|--------|-------------|
| Match F1 | 27.00% | 45-60% | +18-33% |
| Precision | 21.15% | 40-55% | +19-34% |
| Recall | 36.67% | 50-70% | +13-33% |
| True Positives | 11/30 | 15-21/30 | +4-10 matches |

---

## 11. Code Implementation Example

Here's a complete example combining multiple strategies:

```python
# 1. Calculate class weights
class_weights = calculate_class_weights(train_labels)

# 2. Create weighted sampler
sampler = WeightedRandomSampler(weights, len(train_labels))

# 3. Use focal loss
criterion = FocalLoss(alpha=0.25, gamma=2.0)

# 4. Two-stage training
# Stage 1: Balanced subset
train_balanced(model, balanced_data, epochs=5)

# Stage 2: Full dataset with class weighting
train_full(model, full_data, class_weights, epochs=10)

# 5. Find optimal threshold
optimal_threshold = find_optimal_threshold(model, val_loader)

# 6. Evaluate with optimal threshold
test_f1 = evaluate_with_threshold(model, test_loader, optimal_threshold)
```

---

## 12. Monitoring and Debugging

### Track These Metrics During Training:

```python
# Per epoch tracking
metrics = {
    'train_loss': [],
    'val_f1_macro': [],  # Macro-averaged F1
    'val_f1_match': [],  # Match class F1
    'val_precision_match': [],
    'val_recall_match': [],
    'optimal_threshold': [],
    'confusion_matrix': []
}
```

### Early Stopping Criteria:

```python
# Stop if match class F1 doesn't improve for 3 epochs
best_match_f1 = 0
patience = 3
no_improve = 0

if val_f1_match > best_match_f1:
    best_match_f1 = val_f1_match
    no_improve = 0
else:
    no_improve += 1
    if no_improve >= patience:
        break  # Early stopping
```

---

## Summary

The key to improving Ditto on sparse datasets is a **combination of techniques**:

1. **Loss Function**: Use Focal Loss instead of weighted cross-entropy
2. **Threshold**: Optimize threshold on validation set (critical!)
3. **Data**: Balance training data through oversampling or undersampling
4. **Training**: Two-stage approach (balanced → imbalanced)
5. **Evaluation**: Focus on Match class F1, not overall accuracy

Implementing these recommendations should improve Match class F1 from 27% to 45-60%, making the model more practical for real-world imbalanced entity matching tasks.







