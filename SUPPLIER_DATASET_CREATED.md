# Supplier Dataset Creation Summary

## ✅ Files Created

Successfully created three dataset files from `pro_supplier_standardization_v.csv`:

### Location
`data/ijf/pro_supplier/`

### Files
1. **train.txt** - 3,000 pairs (12% matches, 88% no-matches)
2. **valid.txt** - 1,000 pairs (12% matches, 88% no-matches)
3. **test.txt** - 1,000 pairs (12% matches, 88% no-matches)

## Dataset Statistics

| Dataset | Total Pairs | Matches | No-Matches | Match Ratio |
|---------|-------------|---------|------------|-------------|
| train.txt | 3,000 | 360 | 2,640 | 12.0% |
| valid.txt | 1,000 | 120 | 880 | 12.0% |
| test.txt | 1,000 | 120 | 880 | 12.0% |

## Data Format

Each line follows Ditto's required format:
```
<entry_1> \t <entry_2> \t <label>
```

Where:
- **entry_1** and **entry_2** are in `COL VAL` format
- **label** is `1` for matches, `0` for no-matches

### Entry Format
Each entry includes:
- `COL name VAL <supplier_name>`
- `COL sources VAL <source_codes>` (e.g., "bc,fd,on")

### Example Match (label=1):
```
COL name VAL QMR COL sources VAL fd	COL name VAL QMR CONSULTING PROFESSIONAL STAFFFING COL sources VAL fd	1
```

### Example No-Match (label=0):
```
COL name VAL ALTIS RECRUITMENT QMR CONSULTING COL sources VAL fd	COL name VAL KONICAL MINOLTA BUSINESS SOLUTIONS CANADA COL sources VAL fd	0
```

## Matching Logic

- **Match (label=1)**: Two supplier names with the same `canonical` ID
- **No-Match (label=0)**: Two supplier names with different `canonical` IDs

## Columns Used

From the original CSV, the following columns were used:
- ✅ `name` - Original supplier name
- ✅ `name_clean` - Cleaned version (if different from name)
- ✅ `sources` - Data source codes

Columns excluded:
- ❌ `id` - Dropped as requested
- ❌ `canonical` - Dropped as requested (used only for labeling)
- ❌ `created_at`, `count`, `lobby_count`, `amount`, `amount_bc`, `example` - Not used

## Next Steps

You can now use these files to train the Ditto model:

1. **Add to configs.json** (optional):
   ```json
   {
     "name": "Structured/Supplier-Matching",
     "trainset": "data/ijf/pro_supplier/train.txt",
     "validset": "data/ijf/pro_supplier/valid.txt",
     "testset": "data/ijf/pro_supplier/test.txt"
   }
   ```

2. **Train the model** using the notebook or command line:
   ```python
   from ditto_light.dataset import DittoDataset
   
   train_dataset = DittoDataset(
       'data/ijf/pro_supplier/train.txt',
       lm='distilbert',
       max_len=64
   )
   ```

## Notes

- Match ratio is set to **12%** (within the requested 10-15% range)
- Pairs are randomly shuffled for each dataset
- The datasets are balanced and ready for training
- All files use UTF-8 encoding










