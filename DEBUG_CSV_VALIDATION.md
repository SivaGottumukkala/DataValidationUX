# CSV Validation Debug Guide

## Step-by-Step Debugging

### 1. Open Browser Console (F12)

Before clicking "Start Validation", open the browser console to see all logs.

### 2. Click "Start Validation"

You should see these console messages in order:

```
🚀 Starting CSV validation...
Source file: your_file.csv
Target file: your_file2.csv
Output name: report_name
📤 Sending validation request...
✅ Got response: {job_id: "...", status: "queued", message: "..."}
Job ID: abc-123-def
Status: queued
✅ State updated - polling should start
🔄 Starting status polling for job: abc-123-def
📡 Polling status...
📊 Status response: {status: "processing", progress: 30, message: "Running validation..."}
📡 Polling status...
📊 Status response: {status: "completed", progress: 100, message: "Completed"}
🎉 Job completed! Fetching results...
```

### 3. If You See This - It's Working ✅

- Console shows all the emoji logs
- Progress bar appears on screen
- Status changes from "queued" → "processing" → "completed"

### 4. If Console Shows Error ❌

#### Error: "Failed to fetch" or Network Error
**Problem**: Backend not running or CORS issue

**Fix**:
```bash
# Check backend is running
curl http://localhost:8000/api/health

# If not, start it:
cd C:\MyProjects\DataValidationUX\backend
python -m uvicorn app.main:app --reload
```

#### Error: "404 Not Found"
**Problem**: API endpoint doesn't exist

**Fix**: Check if `/api/validate/csv/single` endpoint is registered
```bash
curl -X POST http://localhost:8000/api/validate/csv/single
```

#### Error: Job stays "queued" forever
**Problem**: Background task not starting

**Check backend terminal** for:
```
✓ Starting validation job abc-123
✓ Job abc-123 status set to processing
```

If you DON'T see these, the job isn't starting.

### 5. Backend Debug

Open a terminal and watch backend logs:

```bash
cd C:\MyProjects\DataValidationUX\backend

# Option 1: Run backend in foreground to see logs
python -m uvicorn app.main:app --reload --log-level debug

# Option 2: Tail the log file (if using nohup)
tail -f backend.log
```

Expected backend logs:
```
✓ Starting validation job abc-123-def
✓ Job abc-123-def status set to processing  
✓ Changed to job directory: temp_uploads/abc-123-def
✓ Calling CLI validation for temp_uploads/.../source.csv and temp_uploads/.../target.csv
Testing CSV validation...
====================================================================================================
SMART ROW-BY-ROW VALIDATION (Intelligent Column Matching)
====================================================================================================
✓ CLI validation returned: True
```

### 6. Check Job File

Jobs are saved as JSON files:

```bash
cd C:\MyProjects\DataValidationUX\backend\jobs_data
ls -lt | head -5  # Show most recent jobs
cat <JOB_ID>.json  # View specific job
```

Job file should show:
```json
{
  "job_id": "abc-123",
  "status": "processing",  // or "completed" or "failed"
  "progress": 50,
  "message": "Running validation...",
  "error": null  // or error message if failed
}
```

### 7. Manual API Test

Test the API directly with curl:

```bash
# Create test files
echo "name,age" > test1.csv
echo "john,25" >> test1.csv
echo "name,age" > test2.csv  
echo "john,25" >> test2.csv

# Test validation
curl -X POST http://localhost:8000/api/validate/csv/single \
  -F "source_file=@test1.csv" \
  -F "target_file=@test2.csv" \
  -F "output_name=test"

# Should return:
# {"job_id":"...","status":"queued","message":"..."}

# Check job status (replace JOB_ID)
curl http://localhost:8000/api/jobs/JOB_ID/status
```

### 8. Common Issues & Solutions

| Symptom | Cause | Solution |
|---------|-------|----------|
| Button stays "Starting..." | Request hanging | Check network tab, verify backend responding |
| No console logs at all | JS error before logs | Check for red errors in console |
| Logs stop at "📤 Sending..." | Backend timeout | Check backend is running, no firewall blocking |
| Job stays "queued" | Background task not starting | Check backend terminal for errors |
| Job goes to "failed" immediately | Validation error | Check job's `error` field in JSON |
| Progress bar doesn't appear | React state issue | Verify `jobId` and `status` are set |

### 9. Nuclear Option - Full Reset

If nothing works, reset everything:

```bash
# Stop all servers
pkill -f uvicorn
pkill -f vite

# Clear all jobs
rm -rf C:\MyProjects\DataValidationUX\backend\jobs_data/*
rm -rf C:\MyProjects\DataValidationUX\backend\temp_uploads/*

# Restart backend
cd C:\MyProjects\DataValidationUX\backend
python -m uvicorn app.main:app --reload

# Restart frontend  
cd C:\MyProjects\DataValidationUX\frontend
npm run dev

# Try again with simple test files
```

### 10. Report Issue

If still not working, capture and share:

1. **Browser console output** (copy all emoji logs)
2. **Backend terminal output** (the ✓ messages)
3. **Job JSON file** (`cat jobs_data/<JOB_ID>.json`)
4. **Network tab** (F12 → Network → find the POST request → Copy as cURL)

---

## Quick Test Script

Run this to verify everything works:

```bash
cd C:\MyProjects\DataValidationUX\backend

# Create test files
cat > test_source.csv << EOF
Name,Age,City
John,25,NYC
Jane,30,LA
EOF

cat > test_target.csv << EOF
Name,Age,City
John,25,NYC
Jane,30,LA
EOF

# Test direct validation
python -c "
import validate_row_by_row_smart as validator
validator.validate_smart('test_source.csv', 'test_target.csv', 'quick_test')
print('✓✓✓ Direct validation works!')
"

# Test via API (assuming backend is running)
curl -X POST http://localhost:8000/api/validate/csv/single \
  -F "source_file=@test_source.csv" \
  -F "target_file=@test_target.csv" \
  -F "output_name=api_test" \
  -v

echo "If you see job_id above, API works!"
```

If direct validation works but API doesn't, the issue is in the API layer.
If API works but UI doesn't, the issue is in the frontend.
