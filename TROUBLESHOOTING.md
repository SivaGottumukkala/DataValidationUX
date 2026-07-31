# 🔧 Installation Troubleshooting Guide

**Common installation errors and how to fix them**

---

## 🚨 Error 1: 'vite' is not recognized

### **Error Message:**
```
'vite' is not recognized as an internal or external command,
operable program or batch file.
```

### **Cause:**
Node modules were not installed properly in the frontend folder.

### **Fix:**

**Option 1: Run REINSTALL.bat** (Easiest)
```batch
1. Double-click REINSTALL.bat
2. Wait for it to complete
3. Try START.bat again
```

**Option 2: Manual Fix**
```batch
1. Open Command Prompt as Administrator
2. cd C:\Path\To\DataValidationUX\frontend
3. rmdir /s /q node_modules
4. del package-lock.json
5. npm install --legacy-peer-deps
6. npm run dev
```

**Option 3: Install vite separately**
```batch
cd frontend
npm install vite --save-dev
npm install
```

---

## 🚨 Error 2: No module named uvicorn

### **Error Message:**
```
C:\Users\xxx\AppData\Local\Programs\Python\Python314\python.exe: 
No module named uvicorn
```

### **Cause:**
Python packages (uvicorn, fastapi, etc.) not installed.

### **Fix:**

**Option 1: Run REINSTALL.bat** (Easiest)
```batch
1. Double-click REINSTALL.bat
2. Wait for Python packages to install
3. Try START.bat again
```

**Option 2: Manual Fix**
```batch
1. Open Command Prompt as Administrator
2. cd C:\Path\To\DataValidationUX\backend
3. python -m pip install --upgrade pip
4. python -m pip install -r requirements.txt
5. python -m uvicorn app.main:app
```

**Option 3: Install uvicorn directly**
```batch
pip install uvicorn fastapi pandas openpyxl python-multipart
```

---

## 🚨 Error 3: Python is not installed or not in PATH

### **Error Message:**
```
[ERROR] Python is not installed or not in PATH
```

### **Fix:**

**Step 1: Install Python**
```
1. Go to https://www.python.org/downloads/
2. Download Python 3.8 or higher
3. Run installer
4. ⚠️ IMPORTANT: Check "Add Python to PATH"
5. Click Install
```

**Step 2: Verify Installation**
```batch
1. Open NEW Command Prompt
2. Type: python --version
3. Should show: Python 3.x.x
```

**Step 3: If still not working**
```
1. Search for "Environment Variables" in Windows
2. Click "Environment Variables"
3. Under "System variables", find "Path"
4. Click "Edit"
5. Click "New"
6. Add: C:\Users\YourName\AppData\Local\Programs\Python\Python3xx
7. Add: C:\Users\YourName\AppData\Local\Programs\Python\Python3xx\Scripts
8. Click OK
9. Restart Command Prompt
```

---

## 🚨 Error 4: Node.js is not installed

### **Error Message:**
```
[ERROR] Node.js is not installed or not in PATH
```

### **Fix:**

**Step 1: Install Node.js**
```
1. Go to https://nodejs.org/
2. Download LTS version (recommended)
3. Run installer (use default settings)
4. Restart computer
```

**Step 2: Verify Installation**
```batch
1. Open Command Prompt
2. Type: node --version
3. Should show: v14.x.x or higher
4. Type: npm --version
5. Should show: 6.x.x or higher
```

---

## 🚨 Error 5: Permission Denied / Access Denied

### **Error Message:**
```
[ERROR] Access is denied
[ERROR] Permission denied
```

### **Fix:**

**Option 1: Run as Administrator**
```
1. Right-click INSTALL.bat
2. Select "Run as administrator"
3. Click Yes on UAC prompt
```

**Option 2: Change Folder Permissions**
```
1. Right-click DataValidationUX folder
2. Properties → Security → Edit
3. Select your username
4. Check "Full control"
5. Click OK
```

**Option 3: Move to Different Location**
```
1. Move DataValidationUX folder to C:\
2. So path becomes: C:\DataValidationUX
3. Run INSTALL.bat from there
```

---

## 🚨 Error 6: Internet Connection Issues

### **Error Message:**
```
[ERROR] Failed to download packages
Could not fetch URL https://pypi.org/...
```

### **Fix:**

**Option 1: Check Internet**
```
1. Open browser
2. Try visiting https://pypi.org/
3. Try visiting https://www.npmjs.com/
4. If can't access, fix your internet
```

**Option 2: Use Mobile Hotspot**
```
1. Connect to mobile hotspot
2. Disable corporate VPN if active
3. Try installation again
```

**Option 3: Configure Proxy** (If behind corporate firewall)
```batch
:: For pip
set HTTP_PROXY=http://proxy.company.com:8080
set HTTPS_PROXY=http://proxy.company.com:8080
pip install -r requirements.txt

:: For npm
npm config set proxy http://proxy.company.com:8080
npm config set https-proxy http://proxy.company.com:8080
npm install
```

---

## 🚨 Error 7: Port Already in Use

### **Error Message:**
```
[ERROR] Port 8000 is already in use
[ERROR] Port 5173 is already in use
```

### **Fix:**

**Option 1: Run STOP.bat**
```
1. Double-click STOP.bat
2. Wait 10 seconds
3. Try START.bat again
```

**Option 2: Kill Processes Manually**
```batch
1. Open Task Manager (Ctrl+Shift+Esc)
2. Find "python.exe" → End Task
3. Find "node.exe" → End Task
4. Try START.bat again
```

**Option 3: Use Different Ports**
```batch
:: Edit START.bat, change:
python -m uvicorn app.main:app --port 8001

:: Frontend will auto-detect available port
```

---

## 🚨 Error 8: Antivirus Blocking Installation

### **Error Message:**
```
Installation freezes
Packages won't download
```

### **Fix:**

**Temporarily Disable Antivirus**
```
1. Open Windows Security
2. Virus & threat protection
3. Manage settings
4. Turn off Real-time protection (temporarily)
5. Run INSTALL.bat
6. Turn protection back ON after install
```

**Add Exception**
```
1. Open your antivirus
2. Add exception for:
   - C:\Path\To\DataValidationUX
   - python.exe
   - node.exe
3. Run INSTALL.bat
```

---

## 🚨 Error 9: Long Path Names (Windows)

### **Error Message:**
```
[ERROR] The system cannot find the path specified
Path too long
```

### **Fix:**

**Option 1: Move to Shorter Path**
```
Bad:  C:\Users\username\Downloads\DataValidationUX 2\DataValidationUX\...
Good: C:\DataValidationUX\...
```

**Option 2: Enable Long Paths**
```
1. Press Win+R
2. Type: regedit
3. Navigate to: HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem
4. Set LongPathsEnabled = 1
5. Restart computer
```

---

## 🚨 Error 10: Missing Dependencies After Install

### **Error Message:**
```
ModuleNotFoundError: No module named 'fastapi'
Cannot find module 'react'
```

### **Fix:**

**Run REINSTALL.bat**
```
This will force reinstall all packages
```

**Or Manual Reinstall:**
```batch
:: Backend
cd backend
pip install --force-reinstall -r requirements.txt

:: Frontend  
cd frontend
npm install --force
```

---

## 📋 Installation Checklist

Before asking for help, verify:

- [ ] Python 3.8+ installed
- [ ] Python added to PATH
- [ ] Node.js 14+ installed
- [ ] npm available
- [ ] Internet connection working
- [ ] Not behind firewall/proxy (or configured)
- [ ] Antivirus not blocking
- [ ] Running as Administrator
- [ ] Path is not too long
- [ ] Folder has write permissions

---

## 🛠️ Quick Fixes Summary

| Problem | Quick Fix |
|---------|-----------|
| vite not found | Run `REINSTALL.bat` |
| uvicorn not found | Run `REINSTALL.bat` |
| Python not found | Install Python, check PATH |
| Node not found | Install Node.js |
| Permission denied | Run as Administrator |
| Port in use | Run `STOP.bat` first |
| Install fails | Run as Administrator + disable antivirus |
| Path too long | Move folder to C:\ |

---

## 🆘 Still Not Working?

### **Collect This Information:**

1. **Python version:**
   ```batch
   python --version
   ```

2. **Node version:**
   ```batch
   node --version
   npm --version
   ```

3. **Error message:**
   - Copy the full error from command prompt
   - Take screenshot

4. **Installation log:**
   - Run: `INSTALL_FIXED.bat > install_log.txt 2>&1`
   - Share install_log.txt

5. **System info:**
   - Windows version
   - User permissions (Admin or Standard)
   - Corporate machine or personal

### **Contact:**
- Check README.md for support info
- Include all information above
- Attach install_log.txt

---

## ✅ Success Indicators

**You know installation worked when:**

1. ✅ `INSTALL.bat` completes without errors
2. ✅ `START.bat` opens 2 command windows
3. ✅ Browser opens automatically
4. ✅ You see the dashboard
5. ✅ No error messages in command windows

---

## 🎯 Post-Installation Test

**Quick test to verify everything works:**

```
1. Run START.bat
2. Wait for browser to open
3. Click "Excel" → "Single"
4. Try uploading a test file
5. If upload works, installation is successful! ✅
```

---

**Most issues are fixed by running REINSTALL.bat or installing as Administrator!**
