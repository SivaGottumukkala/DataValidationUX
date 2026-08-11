# Framework Activation - Final Steps

## Status: Framework Ready ✅

**Date:** 2026-08-05  
**Feature Flag:** Set to `True` in `validation_service.py` line 29

---

## To Activate Framework

### Step 1: Restart Backend Server

The feature flag is already set, but the server needs to restart to pick it up.

**In the backend terminal:**
```bash
# Press Ctrl+C to stop current server

# Then restart:
uvicorn app.main:app --reload --port 8000
```

**You should see this message:**
```
[FRAMEWORK] Using new validation framework
```

If you see `[LEGACY] Using legacy validation` - the flag didn't pick up. Check line 29 of `validation_service.py`.

---

### Step 2: Test Through UI

1. **Open UI:** http://localhost:3007
2. **Upload Test Files:** 
   - Source: `BOBJ_Home_Hardware_Detention_Analysis_MTD_Report.xlsx`
   - Target: `PBI_Home Hardware Detention Analysis MTD Report.xlsx`
3. **Check Results:**
   - Should see: 158/158 MTD Completed Shipments
   - Should see: 3/5 MTD Completed Summary  
   - Should see: 67 matched, 10 extra MTD Incomplete Shipments
4. **Download Report:** Verify Excel file has 3 sheets per validation

---

### Step 3: Monitor Backend Logs

Watch for framework messages:
```
[FRAMEWORK] Using new validation framework
[MTD Completed Shipments] Validating...
```

If you see `SMART ROW-BY-ROW VALIDATION` - that's the LEGACY system, not framework.

---

## Quick Rollback (if needed)

**File:** `backend/app/services/validation_service.py` **Line 29:**
```python
USE_FRAMEWORK = False  # Revert to legacy
```

Restart backend. System returns to legacy immediately.

---

## Expected Behavior - Framework vs Legacy

### Framework Output:
```
====================================================================================================
FRAMEWORK-BASED VALIDATION
====================================================================================================
Strategy: fuzzy

[MTD Completed Shipments] Validating...
DATA VALIDATION FRAMEWORK
Source rows: 158
Target rows: 158
Matched pairs: 158
```

### Legacy Output:
```
====================================================================================================
SMART ROW-BY-ROW VALIDATION (Intelligent Column Matching)
====================================================================================================
[1/3] Processing: "MTD Completed Shipments"...
[Content Matching] Matching rows by content...
```

---

## Verification Checklist

- [ ] Backend restarted successfully
- [ ] Logs show `[FRAMEWORK] Using new validation framework`
- [ ] UI loads without errors
- [ ] Can upload files successfully
- [ ] Results display correctly (identical to before)
- [ ] Excel report downloads
- [ ] Report contains correct sheets (Source, Target, Comparison)
- [ ] Performance acceptable (under 2 minutes for test data)

---

## Troubleshooting

### Issue: Still seeing legacy output
**Solution:** Backend didn't reload. Manually restart it.

### Issue: Import error "No module named 'framework'"
**Solution:** Check that `backend/framework/` directory exists with all files.

### Issue: Framework activated but validation fails
**Solution:** Check error in backend logs. May need to fix import paths.

### Issue: Performance worse than legacy
**Solution:** First run compiles Python modules. Second run should be faster.

---

## What Changes for Users

**Nothing visible!** 

Same UI, same API, same Excel reports. The framework is a behind-the-scenes improvement that:
- Makes code easier to maintain
- Enables future features (key-based matching, configurable rules)
- Provides pattern detection
- Better separation of concerns

---

## Support

**Framework Status:** `FRAMEWORK_STATUS.md`  
**Integration Guide:** `INTEGRATION_COMPLETE.md`  
**Framework Code:** `backend/framework/` (8 modules)  
**Tests:** `backend/test_framework.py`

Feature flag location: `backend/app/services/validation_service.py:29`
