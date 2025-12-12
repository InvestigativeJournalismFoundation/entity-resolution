# Detailed Data Format Example

## Real Example from Your Dataset

### Line 8 (Match Example):
```
COL title VAL sumdex slr camera sling pack COL category VAL mp3 accessories COL brand VAL sumdex COL modelno VAL 144952 COL price VAL 39.99	COL title VAL slr camera sling pack COL category VAL cases bags COL brand VAL sumdex COL modelno VAL poc-484bk COL price VAL 44.59	1
```

### Parsed Structure:

**Entry 1 (Walmart):**
| Attribute | Value |
|-----------|-------|
| title | sumdex slr camera sling pack |
| category | mp3 accessories |
| brand | sumdex |
| modelno | 144952 |
| price | 39.99 |

**Entry 2 (Amazon):**
| Attribute | Value |
|-----------|-------|
| title | slr camera sling pack |
| category | cases bags |
| brand | sumdex |
| modelno | poc-484bk |
| price | 44.59 |

**Label:** `1` (MATCH - Same product, different model numbers)

### Why it's a match:
- Same brand (sumdex)
- Similar title (both are SLR camera sling packs)
- Different model numbers but same product type
- Similar price range

---

### Line 1 (No-Match Example):
```
COL title VAL elite screens cinewhite cinema235 series fixed frame wide screen - 85 diagonal COL category VAL electronics - general COL brand VAL elite screens COL modelno VAL r85wh1-wide COL price VAL 409.0	COL title VAL cinegray ezframe series fixed frame screen - 150 diagonal COL category VAL projection screens COL brand VAL elite COL modelno VAL  COL price VAL 879.0	0
```

**Entry 1:**
- Title: "elite screens cinewhite cinema235 series fixed frame wide screen - 85 diagonal"
- Size: 85 inches
- Price: $409.0

**Entry 2:**
- Title: "cinegray ezframe series fixed frame screen - 150 diagonal"
- Size: 150 inches
- Price: $879.0

**Label:** `0` (NO-MATCH - Different screen sizes, different models)

---

## Tokenization Example

### Before Tokenization:
```
"COL title VAL apple iphone 13 COL brand VAL apple COL price VAL 799.0"
```

### After Tokenization (DistilBERT):
```
Token IDs: [101, 2345, 3456, 4567, 5678, 2345, 3456, 4567, 2345, 3456, 7890, 102]
           [CLS] COL  title VAL apple iphone 13 COL brand VAL apple COL price VAL 799.0 [SEP]
```

### Pair Tokenization:
```
[CLS] <entry_1_tokens> [SEP] <entry_2_tokens> [SEP]
```

## Model Input Shape

- **Batch size**: 8 (in your configuration)
- **Max length**: 64 tokens
- **Input tensor**: `(8, 64)` - 8 examples, each with 64 token IDs
- **Label tensor**: `(8,)` - 8 labels (0 or 1)











