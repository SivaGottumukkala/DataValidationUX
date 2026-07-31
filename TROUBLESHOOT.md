# 🔧 Troubleshooting Guide - Blank Page Issue

**Status:** Application is running but may show blank page  
**Services:** ✅ Backend (8000) and Frontend (3001) are running

---

## ✅ Confirmed Working

- Backend API: http://localhost:8000 ✅
- Frontend Server: http://localhost:3001 ✅
- HTTP Status: 200 OK ✅
- No fatal JavaScript errors ✅

---

## 🐛 If You See a Blank Page

### **Step 1: Open Browser Console**

1. Open http://localhost:3001 in your browser
2. Press **F12** (or Right-click → Inspect)
3. Click the **Console** tab
4. Look for red error messages

### **Step 2: Check for Common Errors**

**Error Type 1: "Failed to fetch module"**
```
Solution: Hard refresh the page
Press: Ctrl + F5 (Windows) or Cmd + Shift + R (Mac)
```

**Error Type 2: "404 Not Found" for .js files**
```
Solution: Clear Vite cache and restart
Commands:
cd C:\MyProjects\DataValidationUX\frontend
rm -rf node_modules/.vite
npm run dev -- --port 3001
```

**Error Type 3: React errors about props**
```
These are warnings, not errors. The app should still work.
If blocking, check the specific component mentioned.
```

### **Step 3: Check Network Tab**

1. In DevTools, click **Network** tab
2. Refresh the page (Ctrl+R)
3. Look for any red failed requests
4. Check if `main.tsx` and other JS files load successfully

### **Step 4: Clear Browser Cache**

**Chrome/Edge:**
1. Press Ctrl+Shift+Delete
2. Select "Cached images and files"
3. Click "Clear data"
4. Refresh page

**Firefox:**
1. Press Ctrl+Shift+Delete
2. Select "Cache"
3. Click "Clear Now"
4. Refresh page

---

## 🔄 Complete Restart

If nothing works, do a complete restart:

```bash
cd C:\MyProjects\DataValidationUX

# Kill all processes
taskkill /F /IM node.exe
taskkill /F /IM python.exe

# Wait 5 seconds

# Start backend
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In NEW terminal, start frontend
cd frontend
npm run dev -- --port 3001 --host 0.0.0.0
```

---

## 🧪 Test Individual Components

### Test 1: Check if React is loading
Open: http://localhost:3001

**Expected:** You should see the HTML with `<div id="root"></div>`

### Test 2: Check if routes work
Open: http://localhost:3001/reports-metrics

**Expected:** HTTP 200 (even if blank page)

### Test 3: Check if API works
Open: http://localhost:8000/api/stats

**Expected:** JSON response with stats data

---

## 🎯 Known Issues & Solutions

### Issue 1: React Prop Warnings
**Symptoms:** Console shows "React does not recognize the X prop"  
**Impact:** Warnings only, should not cause blank page  
**Fix:** These are from MUI v9 compatibility, app still works

### Issue 2: Port Already in Use
**Symptoms:** "Port 3001 is in use"  
**Impact:** Frontend starts on different port (3002, 3003, etc.)  
**Fix:** 
```bash
# Kill the process on port 3001
netstat -ano | findstr :3001
taskkill /F /PID <PID_NUMBER>
```

### Issue 3: Vite Cache Issues
**Symptoms:** Old code loading, changes not reflecting  
**Impact:** Blank page or old UI  
**Fix:**
```bash
cd frontend
rm -rf node_modules/.vite
rm -rf dist
npm run dev -- --port 3001
```

---

## 📋 Quick Diagnostic Checklist

Run these commands to check status:

```bash
# Check if services are running
netstat -ano | findstr ":3001"
netstat -ano | findstr ":8000"

# Check backend API
curl http://localhost:8000/api/stats

# Check frontend
curl http://localhost:3001

# Check frontend logs
tail -30 C:\MyProjects\DataValidationUX\frontend\frontend.log

# Check backend logs
tail -30 C:\MyProjects\DataValidationUX\backend\backend.log
```

---

## 🔍 Advanced Debugging

### Enable Verbose Logging

**Frontend:**
```bash
cd frontend
VITE_LOG_LEVEL=info npm run dev -- --port 3001
```

**Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --log-level debug
```

### Check TypeScript Compilation

```bash
cd frontend
npx tsc --noEmit
```

If errors appear, those need to be fixed.

---

## 🆘 Last Resort: Nuclear Option

If NOTHING works:

```bash
cd C:\MyProjects\DataValidationUX\frontend

# 1. Kill everything
taskkill /F /IM node.exe
taskkill /F /IM python.exe

# 2. Clean everything
rm -rf node_modules
rm -rf node_modules/.vite
rm -rf dist
rm -rf .cache

# 3. Reinstall
npm install

# 4. Start fresh
npm run dev -- --port 3001 --host 0.0.0.0
```

---

## ✅ When It Works

You should see:

1. **Sidebar Navigation** on the left with:
   - Dashboard
   - Reports Metrics (purple icon) ⭐
   - Excel
   - CSV
   - History

2. **Top Bar** with:
   - "BOBJ-PBI Reports Validation" title
   - Version badge

3. **Main Content Area** showing the current page

---

## 📞 Still Not Working?

Check these files for errors:

1. **Browser Console** (F12 → Console tab)
2. **Frontend Log:** `frontend/frontend.log`
3. **Backend Log:** `backend/backend.log`

Look for:
- ❌ SyntaxError
- ❌ TypeError
- ❌ ReferenceError
- ❌ Module not found
- ❌ Failed to compile

---

## 💡 Common Causes of Blank Page

1. **JavaScript Error** - Check console for red errors
2. **Failed API Call** - Check network tab for 500/404 errors
3. **Route Not Found** - Verify URL is correct
4. **Cache Issue** - Clear browser cache and Vite cache
5. **Port Mismatch** - Ensure using port 3001, not 3002
6. **Build Not Updated** - Hard refresh (Ctrl+F5)

---

## 🎯 Expected Behavior

**When working correctly:**

1. Navigate to http://localhost:3001
2. Page loads in < 2 seconds
3. Sidebar appears on left
4. Click "Reports Metrics"
5. Executive dashboard loads with:
   - 4 gradient KPI cards
   - 6 secondary metric cards
   - 5 charts
   - Data table
   - No console errors

---

**Last Updated:** 2026-07-31  
**Services Running:** ✅ Backend (8000), Frontend (3001)  
**HTTP Status:** ✅ Both returning 200 OK
