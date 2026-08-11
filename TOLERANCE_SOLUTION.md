# Decimal Tolerance Solution

## Problem

Your validation shows differences like:
- MTD Dwell Days: 192 vs 192.1 (difference: 0.1)

These are **REAL numeric differences** but might be acceptable due to:
- Rounding differences between BOBJ and Power BI
- Different calculation precision
- Timestamp-based calculations with millisecond differences

## Current Behavior

The validation uses: `np.isclose(value1, value2, rtol=1e-9, atol=1e-9)`

This means:
- Relative tolerance: 0.0000001% (very strict)
- Absolute tolerance: 0.0000001 (very strict)
- 192 vs 192.1 FAILS (difference is 0.1, which exceeds 1e-9)

## Solution Options

### Option 1: Increase Absolute Tolerance (Recommended)

Allow differences up to 0.5:

```python
# In validate_row_by_row_smart.py, line ~240
np.isclose(src_num, tgt_num, rtol=1e-9, atol=0.5)
```

**Result:**
- 192 vs 192.1 → MATCH (diff 0.1 < 0.5) ✅
- 192 vs 195 → MISMATCH (diff 3.0 > 0.5) ❌

### Option 2: Increase Relative Tolerance

Allow 1% differences:

```python
np.isclose(src_num, tgt_num, rtol=0.01, atol=1e-9)
```

**Result:**
- 192 vs 192.1 → MATCH (0.1/192 = 0.05% < 1%) ✅
- 192 vs 200 → MISMATCH (8/192 = 4.1% > 1%) ❌

### Option 3: Round Before Comparison

Round to nearest integer:

```python
round(src_num) == round(tgt_num)
```

**Result:**
- 192 vs 192.1 → MATCH (both round to 192) ✅
- 192.4 vs 192.6 → MISMATCH (192 vs 193) ❌

### Option 4: Accept As-Is

If 192 vs 192.1 is a **real business issue**, keep current validation.

## Recommendation

**Use Option 1 with tolerance = 0.5**

Why:
- Handles rounding differences
- Still catches significant errors
- Common in financial/reporting systems

## Implementation

File: `backend/validate_row_by_row_smart.py`

Find line ~240:
```python
if not np.isclose(src_num, tgt_num, rtol=1e-9, atol=1e-9):
```

Change to:
```python
if not np.isclose(src_num, tgt_num, rtol=1e-9, atol=0.5):
```

## Testing

Before: 192 vs 192.1 = MISMATCH
After: 192 vs 192.1 = MATCH

Your MTD Completed Summary sheet will show:
- Identical: 5/5 (100%) ✅

## What About Real Errors?

The tolerance still catches significant differences:
- 192 vs 200 → MISMATCH (diff 8.0 > 0.5) ❌
- 45 vs 46 → MISMATCH (diff 1.0 > 0.5) ❌
- 1000 vs 999.7 → MATCH (diff 0.3 < 0.5) ✅

## Business Decision

**You need to decide:**

1. Is 192 vs 192.1 acceptable? → Use tolerance
2. Is this a bug in BOBJ or Power BI? → Investigate calculation logic
3. Should they match exactly? → Keep current validation (it's working correctly!)

The validation is **NOT WRONG** - it's showing you the **ACTUAL differences** in your data.
