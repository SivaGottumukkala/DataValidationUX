# 🚨 QUICK FIX GUIDE - Get System Working NOW

## Step 1: Start Backend (2 minutes)

**Double-click this file:**
```
C:\MyProjects\DataValidationUX\START_BACKEND.bat
```

**Wait for:**
```
Application startup complete.
```

✅ **Leave this window OPEN**

---

## Step 2: Start Frontend (1 minute)

**Double-click this file:**
```
C:\MyProjects\DataValidationUX\START_FRONTEND.bat
```

**Wait for:**
```
Local: http://localhost:5173/
```

✅ **Leave this window OPEN**

---

## Step 3: Test (30 seconds)

**Open browser:**
```
http://localhost:5173
```

You should see:
- ✅ Dashboard with data (your 30 jobs)
- ✅ Navigation menu working
- ✅ CSV/Excel validation pages accessible

---

## 🔧 If Backend Won't Start

### Error: "Python not found"
**Fix:**
```bash
where python
```
If nothing shows, install Python from https://python.org

### Error: "No module named 'uvicorn'"
**Fix:**
```bash
cd C:\MyProjects\DataValidationUX\backend
pip install -r requirements.txt
```

If no requirements.txt:
```bash
pip install uvicorn fastapi python-multipart pandas openpyxl
```

### Error: "Address already in use"
**Fix:**
```bash
netstat -ano | findstr :8000
taskkill /PID <number> /F
```
Then start backend again.

---

## 🔧 If Frontend Won't Start

### Error: "Node not found"
**Fix:** Install Node.js from https://nodejs.org

### Error: "npm command not found"
**Fix:** Restart terminal after installing Node.js

### Error: Missing dependencies
**Fix:**
```bash
cd C:\MyProjects\DataValidationUX\frontend
npm install
```

---

## ✅ Verify Everything Works

### Test 1: Backend Health
Open: http://localhost:8000/health

**Should see:**
```json
{"status": "healthy", ...}
```

### Test 2: Dashboard Data
Open: http://localhost:8000/api/stats

**Should see:**
```json
{"daily": {...}, "weekly": {...}, ...}
```

### Test 3: Frontend
Open: http://localhost:5173

**Should see:**
- Dashboard with metrics
- Your validation history
- Navigation menu

---

## 🎯 Test CSV Validation

1. Go to **CSV Validation** → **Single File**
2. Upload two small CSV files
3. Click **Start Validation**
4. Should see:
   - Progress bar appears immediately
   - Status changes: Queued → Processing → Completed
   - Download button appears

---

## 📞 Still Having Issues?

### Quick Diagnostics

**Check Backend:**
```bash
curl http://localhost:8000/health
```

**Check Frontend:**
Open http://localhost:5173 in browser

**Check Ports:**
```bash
netstat -ano | findstr ":8000 :5173 :3000"
```

### Common Issues Fixed

| Problem | Cause | Solution |
|---------|-------|----------|
| Button stuck "Starting..." | Backend not running | Start backend using START_BACKEND.bat |
| Dashboard empty | Backend not running | Start backend, refresh page |
| CSV timeout | Backend crashed | Check backend terminal for errors |
| No routes | Import error | Check backend terminal for Python errors |

---

## 💾 Your Data is Safe

All 30 validation jobs are stored in:
```
C:\MyProjects\DataValidationUX\backend\jobs_data\
```

Once backend starts, they will appear in dashboard automatically.

---

## 🚀 Quick Test Command

Run this to verify backend works:
```bash
cd C:\MyProjects\DataValidationUX\backend
python -c "from app.services.validation_service import ValidationService; s = ValidationService(); print(f'✅ Backend OK: {len(s.jobs)} jobs loaded')"
```

Should output:
```
✅ Backend OK: 30 jobs loaded
```

---

## 🆘 Emergency Reset

If nothing works:

```bash
# Kill all processes
taskkill /F /IM python.exe
taskkill /F /IM node.exe

# Clean and restart
cd C:\MyProjects\DataValidationUX\backend
pip install --upgrade uvicorn fastapi

cd C:\MyProjects\DataValidationUX\frontend
npm install

# Start fresh
# Double-click START_BACKEND.bat
# Double-click START_FRONTEND.bat
```

---

## ✅ Success Checklist

- [ ] Backend terminal shows "Application startup complete"
- [ ] Frontend terminal shows "Local: http://localhost:5173"
- [ ] http://localhost:8000/health returns "healthy"
- [ ] http://localhost:5173 shows dashboard
- [ ] Dashboard shows your 30 jobs
- [ ] CSV validation works without timeout

**All checked? System is working! 🎉**
