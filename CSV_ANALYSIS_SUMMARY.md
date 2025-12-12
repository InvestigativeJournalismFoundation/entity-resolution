# CSV File Analysis: `pro_supplier_standardization_v.csv`

## Overview
This CSV file contains **supplier name standardization data** - a perfect use case for entity matching with the Ditto model.

## File Statistics
- **Total rows**: 6,885 supplier name variations
- **Total columns**: 11
- **Unique canonical entities**: 744
- **Average variations per entity**: ~9.25 variations

## Column Structure

| Column | Description | Example |
|--------|-------------|---------|
| `id` | Unique identifier for each row | `7` |
| `created_at` | Timestamp when record was created | `2024-07-10 16:59:24.38308+00` |
| `name` | **Original supplier name variation** | `SNC LAVALIN` |
| `canonical` | **Canonical entity ID** (groups related variations) | `1` |
| `name_clean` | Cleaned/normalized version of name | `SNC LAVALIN` |
| `sources` | JSON array of data sources | `["bc","fd"]` |
| `count` | Number of occurrences | `415` |
| `lobby_count` | Lobbying-related count | `2` |
| `amount` | Total amount (financial) | `14440482.75` |
| `amount_bc` | Amount for BC source | `696060.3` |
| `example` | Example of the supplier name | `SNC - LAVALIN INC.` |

## Key Insights

### 1. **Entity Matching Problem**
This dataset represents a classic entity matching scenario:
- **Problem**: Different name variations refer to the same supplier entity
- **Example**: All these refer to the same company (canonical=1):
  - `SNC LAVALIN`
  - `SNCLAVALIN`
  - `SNC LAVALLIN` (typo)
  - `SNC LAVALIN OM`
  - `SNCLAVALIN HALIFAX`
  - `SNC LAVALIN PROFAC`
  - ... (84 total variations)

### 2. **Data Sources**
The `sources` field contains Canadian province codes:
- `bc` = British Columbia
- `fd` = Federal
- `on` = Ontario
- `qc` = Quebec
- `ab`, `mb`, `nb`, `nl`, `ns`, `pe`, `sk`, `vi`, `yt` = Other provinces/territories

### 3. **Top Canonical Groups** (by number of variations)
1. **Canonical 13**: 266 variations (Canadian Corps Commissionaires)
2. **Canonical 26**: 119 variations (Altis Recruitment)
3. **Canonical 1**: 84 variations (SNC Lavalin)
4. **Canonical 315**: 83 variations (World Fuel Services)
5. **Canonical 144**: 77 variations (WSP Canada)

## Use Case for Ditto Model

### **Perfect Match for Entity Matching!**

This dataset is ideal for training/testing the Ditto model because:

1. **Clear Entity Groups**: The `canonical` field provides ground truth labels
   - Same `canonical` ID = Same entity (MATCH)
   - Different `canonical` ID = Different entities (NO-MATCH)

2. **Real-world Variations**: Contains realistic name variations:
   - Typos: `SNC LAVALLIN` vs `SNC LAVALIN`
   - Abbreviations: `SNCLAVALIN` vs `SNC LAVALIN`
   - Location suffixes: `SNC LAVALIN HALIFAX` vs `SNC LAVALIN TORONTO`
   - Department suffixes: `SNC LAVALIN PROFAC` vs `SNC LAVALIN ENVIRONMENT`

3. **Rich Context**: Additional fields provide context:
   - `name_clean`: Normalized version
   - `sources`: Geographic context
   - `example`: Real-world example

## Converting to Ditto Format

To use this with Ditto, you would need to:

1. **Create pairs**: Generate pairs of supplier names
2. **Label pairs**: 
   - `1` (MATCH) if same `canonical` ID
   - `0` (NO-MATCH) if different `canonical` ID
3. **Format**: Convert to Ditto's `COL VAL` format using available fields:
   - `name` (original variation)
   - `name_clean` (cleaned version)
   - `sources` (context)
   - `example` (example)

### Example Ditto Format:
```
COL name VAL SNC LAVALIN COL name_clean VAL SNC LAVALIN COL sources VAL ["bc","fd"]	COL name VAL SNCLAVALIN COL name_clean VAL SNCLAVALIN COL sources VAL ["bc","fd","on","qc"]	1
```

This pair would be labeled `1` (MATCH) because both have `canonical=1`.

## Next Steps

If you want to use this dataset with Ditto:
1. Generate training pairs from the CSV
2. Convert to Ditto's required format
3. Split into train/validation/test sets
4. Train the Ditto model
5. Evaluate matching performance

Would you like me to create a conversion script to transform this CSV into Ditto's training format?










