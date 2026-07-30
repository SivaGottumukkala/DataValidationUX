# 🧪 Frontend ↔ Backend Integration Test

**Purpose:** Verify that the React frontend can communicate with the FastAPI backend  
**Date:** 2026-07-30  
**Status:** Ready to test

---

## 🎯 What We're Testing

1. ✅ Frontend starts successfully (React + Vite)
2. ✅ Backend starts successfully (FastAPI)
3. ✅ Frontend can call backend API
4. ✅ API proxy works (port 3000 → 8000)
5. ✅ CORS is configured correctly
6. ✅ Health check endpoint responds

---

## 🚀 How to Run the Test

### Step 1: Start the Backend

Open **Terminal 1** (Command Prompt or PowerShell):

```bash
cd C:\MyProjects\DataValidationUX\backend
python -m uvicorn app.main:app --reload --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Verify Backend:**
- Open browser: http://localhost:8000
- Should see: `{"message": "Welcome to DataValidationUX", ...}`
- API Docs: http://localhost:8000/api/docs

---

### Step 2: Start the Frontend

Open **Terminal 2** (separate terminal):

```bash
cd C:\MyProjects\DataValidationUX\frontend
npm run dev
```

**Expected Output:**
```
VITE v8.1.5  ready in 525 ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

---

### Step 3: Open the Frontend in Browser

**URL:** http://localhost:3000

**What You Should See:**

1. **Page Title:** "Data Validation UX - Phase 7"

2. **Frontend Status Section:**
   - ✅ React App Running
   - URL: http://localhost:3000
   - Framework: React 19 + TypeScript + Vite

3. **Backend Status Section:**
   - Should change from "Checking..." to "✅ Connected!"
   - Should display backend response JSON:
     ```json
     {
       "status": "healthy",
       "app_name": "DataValidationUX",
       "version": "1.0.0",
       "environment": "development"
     }
     ```

4. **Progress Summary:**
   - List of completed tasks
   - Progress: 36% (4/11 tasks)

---

## ✅ Success Indicators

### Frontend Working:
- ✅ Page loads without errors
- ✅ React components render
- ✅ Styles applied correctly

### Backend Working:
- ✅ "✅ Connected!" message appears
- ✅ Backend response JSON displayed
- ✅ No error messages

### Integration Working:
- ✅ Frontend successfully calls `/health` endpoint
- ✅ API proxy routes request to backend
- ✅ Response displayed in frontend
- ✅ No CORS errors in browser console

---

## ❌ Common Issues & Solutions

### Issue 1: Backend Not Connected

**Symptom:**
```
Backend Status: ❌ Cannot connect
Error: Failed to fetch
```

**Solution:**
1. Check if backend is running (Terminal 1)
2. Verify backend URL: http://localhost:8000
3. Check if port 8000 is available
4. Restart backend if needed

---

### Issue 2: CORS Errors

**Symptom:**
```
CORS policy: No 'Access-Control-Allow-Origin' header
```

**Solution:**
- This shouldn't happen because Vite proxy handles CORS
- If it occurs, check `vite.config.ts` proxy settings
- Verify proxy is routing `/health` to backend

---

### Issue 3: Port Already in Use

**Symptom:**
```
Error: listen EADDRINUSE: address already in use :::3000
```

**Solution:**
```bash
# Kill process on port 3000 (Windows)
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or change port in vite.config.ts
server: { port: 3001 }
```

---

### Issue 4: Module Not Found

**Symptom:**
```
Error: Cannot find module 'react'
```

**Solution:**
```bash
cd C:\MyProjects\DataValidationUX\frontend
npm install
```

---

## 🔍 Advanced Testing

### Test API Endpoints

Once basic integration works, test the validation endpoints:

**1. Test Excel Single Validation Endpoint**

Open browser console (F12) and run:

```javascript
const formData = new FormData();
// This will fail without actual files, but tests if endpoint is reachable
fetch('/api/validate/excel/single', {
  method: 'POST',
  body: formData
})
  .then(r => r.json())
  .then(d => console.log('Response:', d))
  .catch(e => console.error('Error:', e))
```

**Expected:** Error about missing files (means endpoint is working)

---

**2. Test Job Status Endpoint**

```javascript
fetch('/api/jobs/test-123/status')
  .then(r => r.json())
  .then(d => console.log('Response:', d))
  .catch(e => console.error('Error:', e))
```

**Expected:** 404 error (job not found - but endpoint works)

---

**3. Test Job History Endpoint**

```javascript
fetch('/api/jobs')
  .then(r => r.json())
  .then(d => console.log('Jobs:', d))
  .catch(e => console.error('Error:', e))
```

**Expected:** `{"jobs": [], "total": 0}` (empty history)

---

## 📊 Verification Checklist

Before moving to Task 5, verify:

- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Frontend displays "✅ Connected!" message
- [ ] Backend JSON response displayed correctly
- [ ] No errors in browser console (F12)
- [ ] No errors in terminal windows
- [ ] Health check endpoint works (`/health`)
- [ ] API endpoints are accessible (`/api/*`)
- [ ] Proxy configuration working (3000 → 8000)

---

## 🎉 What Success Means

If all checks pass:

✅ **Backend is fully functional** - All 9 API endpoints working  
✅ **Frontend is properly configured** - React, Vite, proxy all working  
✅ **Integration is complete** - Frontend can talk to backend  
✅ **Ready for Task 5** - Can start building UI components  

---

## 📸 Expected Screenshots

### Successful Integration Test

```
┌──────────────────────────────────────────────────┐
│  Data Validation UX - Phase 7                    │
│                                                   │
│  Frontend ↔ Backend Integration Test             │
│                                                   │
│  Frontend Status:                                │
│  ✅ React App Running                            │
│  URL: http://localhost:3000                      │
│                                                   │
│  Backend Status:                                 │
│  ✅ Connected!                                   │
│                                                   │
│  Backend Response:                               │
│  {                                               │
│    "status": "healthy",                          │
│    "app_name": "DataValidationUX",              │
│    "version": "1.0.0",                           │
│    "environment": "development"                  │
│  }                                               │
│                                                   │
│  Progress: 36% (4/11 tasks)                      │
└──────────────────────────────────────────────────┘
```

---

## 🔜 After Successful Test

Once integration test passes:

**Next: Task 5 - Build Excel Single Validation UI**

This will involve:
1. Installing UI dependencies (Material-UI, Axios, etc.)
2. Creating API client module
3. Building file upload component
4. Building validation form
5. Building results display
6. Creating the full page

**Estimated Time:** 4-5 hours

---

## 💡 Tips

**Keep Both Terminals Open:**
- Terminal 1: Backend (FastAPI)
- Terminal 2: Frontend (Vite)

**Browser DevTools:**
- Press F12 to open
- Check Console tab for errors
- Check Network tab to see API calls

**Hot Reload:**
- Both frontend and backend support hot reload
- Changes are reflected automatically
- No need to restart servers

---

## 📝 Test Results Template

Use this to document your test results:

```
INTEGRATION TEST RESULTS
Date: 2026-07-30
Tester: [Your Name]

Backend:
[ ] Started successfully
[ ] Health check works
[ ] API docs accessible
Port: 8000

Frontend:
[ ] Started successfully  
[ ] Page loads
[ ] No console errors
Port: 3000

Integration:
[ ] Frontend connects to backend
[ ] Backend response displayed
[ ] No CORS errors
[ ] All checks passed

Status: PASS / FAIL
Notes: 

Next Steps:
[ ] Proceed to Task 5
```

---

**Ready to test! Follow the steps above and let me know the results.** 🚀
