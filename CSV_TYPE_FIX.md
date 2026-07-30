# ✅ CSV Type Classification Fix

## Issue
When validating CSV files, they were appearing as "excel" type in the Dashboard and Validation History instead of "csv".

## Root Cause
The CSV validation routes (`/api/validate/csv/single` and `/api/validate/csv/batch`) were calling the **same backend functions** as Excel validation:
- `validation_service.validate_excel_single()`
- `validation_service.validate_excel_batch()`

These functions **hardcoded** the job type as `'excel-single'` and `'excel-batch'`.

## The Fix

### 1. Updated `validation_service.py`

**Added `validation_type` parameter** to both functions:

```python
async def validate_excel_single(
    self,
    job_id: str,
    source_path: str,
    target_path: str,
    output_name: str,
    key_column: Optional[str] = None,
    validation_type: str = 'excel-single',  # ← NEW PARAMETER
) -> None:
    """
    Start Excel/CSV single file validation job
    
    Args:
        validation_type: Type of validation ('excel-single' or 'csv-single')
    """
    self.jobs[job_id] = {
        'job_id': job_id,
        'type': validation_type,  # ← NOW USES PARAMETER INSTEAD OF HARDCODED 'excel-single'
        # ... rest of job data
    }
```

Same change for `validate_excel_batch()` with default `'excel-batch'`.

### 2. Updated `validation_routes.py`

**CSV routes now pass the correct type:**

```python
# CSV Single Validation (line ~368)
await validation_service.validate_excel_single(
    job_id=job_id,
    source_path=str(source_path),
    target_path=str(target_path),
    output_name=output_name,
    key_column=key_column,
    validation_type='csv-single',  # ← PASSES CSV TYPE
)

# CSV Batch Validation (line ~424)
await validation_service.validate_excel_batch(
    job_id=job_id,
    folder_path=str(job_dir),
    pattern=pattern,
    validation_type='csv-batch',  # ← PASSES CSV TYPE
)
```

## Result

✅ **Excel validations** → Show as `excel-single` or `excel-batch`  
✅ **CSV validations** → Show as `csv-single` or `csv-batch`  
✅ **Dashboard type filter** → Now correctly separates Excel and CSV jobs  
✅ **Validation History** → Shows accurate type for each job  

## Testing

1. **Restart backend:**
   ```bash
   Double-click: RESTART_EVERYTHING.bat
   ```

2. **Upload CSV files:**
   - Go to: CSV Validation → Single File
   - Upload two CSV files
   - Click Start Validation

3. **Check Dashboard:**
   - Go to Dashboard
   - Click type filter dropdown
   - Select "CSV"
   - Should see your CSV validation job

4. **Check Validation History:**
   - Go to Validation History
   - Your CSV job should show type: `csv-single`

5. **Verify old jobs still work:**
   - Excel validations from before should still show as `excel`
   - CSV validations created **after this fix** will show as `csv`

## Backward Compatibility

✅ **Existing Excel validations** continue to work (default parameter value)  
✅ **No breaking changes** to API or function signatures  
✅ **Old job files** in `jobs_data/` remain valid  

## Files Changed

1. `backend/app/services/validation_service.py`
   - Lines 58-86: Added `validation_type` parameter to `validate_excel_single()`
   - Lines 88-116: Added `validation_type` parameter to `validate_excel_batch()`

2. `backend/app/api/validation_routes.py`
   - Lines 367-374: CSV single route passes `validation_type='csv-single'`
   - Lines 423-428: CSV batch route passes `validation_type='csv-batch'`

---

**Status:** ✅ **FIXED** - CSV files now correctly classified as "csv" type!
