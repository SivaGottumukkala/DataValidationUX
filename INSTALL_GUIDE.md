# Installation Guide - Data Validation UX

**Complete installation guide for fresh Windows machines**

---

## Prerequisites

Your machine needs:
- Windows 10/11 (64-bit)
- 2 GB free disk space
- Administrator privileges (for installing software)
- Internet connection (for downloading installers)

---

## Step-by-Step Installation

### **Step 1: Download Installers**

Download the following installers (included in package or download separately):

#### **A. Python 3.11 or higher**
- Download: https://www.python.org/downloads/
- File: `python-3.11.x-amd64.exe` (~30 MB)
- Version: 3.11.0 or higher

#### **B. Node.js 20.x LTS or higher**
- Download: https://nodejs.org/
- File: `node-v20.x.x-x64.msi` (~35 MB)
- Version: 20.x.x LTS (includes npm)

---

### **Step 2: Install Python**

1. **Run** `python-3.11.x-amd64.exe`

2. **CRITICAL: Check "Add Python to PATH"**
   ```
   [✓] Add Python 3.11 to PATH
   [✓] Install launcher for all users
   ```

3. **Click** "Install Now" (recommended installation)

4. **Wait** for installation to complete (~2 minutes)

5. **Verify Installation:**
   ```cmd
   # Open Command Prompt (cmd)
   python --version
   
   # Should output:
   Python 3.11.x
   ```

**If Python not found:**
- You forgot to check "Add Python to PATH"
- Uninstall Python and reinstall with PATH option checked
- OR manually add to PATH:
  - Search "Environment Variables"
  - Edit "Path" variable
  - Add `C:\Users\YourName\AppData\Local\Programs\Python\Python311`

---

### **Step 3: Install Node.js**

1. **Run** `node-v20.x.x-x64.msi`

2. **Click** "Next" through the wizard (use defaults)

3. **Accept** license agreement

4. **Install** (default location is fine)

5. **Wait** for installation (~2 minutes)

6. **Verify Installation:**
   ```cmd
   # Open NEW Command Prompt (cmd)
   node --version
   npm --version
   
   # Should output:
   v20.x.x
   10.x.x
   ```

**If Node not found:**
- Close and reopen Command Prompt
- Restart computer if still not working
- Node.js installer should add to PATH automatically

---

### **Step 4: Extract Application Package**

1. **Extract** `DataValidationUX-Package.zip` to a folder
   - Example: `C:\DataValidationUX\`
   - **IMPORTANT:** Avoid paths with spaces or special characters
   - **AVOID:** `C:\My Projects\Data Validation\` (has spaces)
   - **GOOD:** `C:\DataValidationUX\` or `C:\Projects\DataValidationUX\`

2. **Verify Structure:**
   ```
   C:\DataValidationUX\
   ├── backend\
   ├── frontend\
   ├── SETUP.bat
   ├── START.bat
   ├── STOP.bat
   └── (other files)
   ```

---

### **Step 5: Run Setup Script**

1. **Navigate** to extracted folder
   ```cmd
   cd C:\DataValidationUX
   ```

2. **Run Setup:**
   - **Option A:** Double-click `SETUP.bat`
   - **Option B:** From cmd: `SETUP.bat`

3. **Follow Prompts:**
   ```
   [1/7] Checking Python installation...
   [OK] Python 3.11.x found
   
   [2/7] Checking Node.js installation...
   [OK] Node.js v20.x.x found
   
   [3/7] Upgrading pip...
   [OK] pip upgraded
   
   [4/7] Installing Python dependencies...
   This may take 3-5 minutes...
   [OK] Python dependencies installed
   
   [5/7] Installing Node.js dependencies...
   This may take 3-5 minutes...
   [OK] Node.js dependencies installed
   
   [6/7] Initializing database...
   [OK] Database ready
   
   [7/7] Running system tests...
   [OK] SQLAlchemy tests passed
   [OK] Alembic tests passed
   
   Installation Complete!
   ```

4. **Total Time:** 5-10 minutes (depending on internet speed)

---

### **Step 6: Start Application**

1. **Run START.bat:**
   - **Option A:** Double-click `START.bat`
   - **Option B:** From cmd: `START.bat`

2. **Wait for Servers to Start** (~30-60 seconds)
   ```
   Starting Backend Server...
   [OK] Backend running on http://127.0.0.1:8000
   
   Starting Frontend Server...
   [OK] Frontend running on http://localhost:3000
   
   Application is running!
   Open browser to: http://localhost:3000
   ```

3. **Open Browser:**
   - Go to: http://localhost:3000
   - You should see the Data Validation UX dashboard

4. **Keep Command Windows Open**
   - Two CMD windows will stay open (backend + frontend)
   - **DO NOT CLOSE** these windows while using the app
   - Minimize them if needed

---

### **Step 7: Stop Application**

When done using the application:

1. **Run STOP.bat:**
   - Double-click `STOP.bat`
   - OR press `Ctrl+C` in both CMD windows

2. **Verify Stopped:**
   ```
   Stopping backend server...
   [OK] Backend stopped
   
   Stopping frontend server...
   [OK] Frontend stopped
   ```

---

## Troubleshooting Installation

### **Problem: Python not found**

**Error:**
```
'python' is not recognized as an internal or external command
```

**Solution:**
1. Reinstall Python with "Add Python to PATH" checked
2. Restart Command Prompt
3. Run `SETUP.bat` again

---

### **Problem: Node not found**

**Error:**
```
'node' is not recognized as an internal or external command
```

**Solution:**
1. Restart Command Prompt
2. If still not working, restart computer
3. Verify installation: Control Panel → Programs → Node.js
4. Reinstall if needed

---

### **Problem: pip install fails**

**Error:**
```
ERROR: Could not install packages due to an OSError
```

**Solution:**
```cmd
# Try with --user flag
cd backend
pip install -r requirements.txt --user

# Or upgrade pip first
python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

### **Problem: npm install fails**

**Error:**
```
npm ERR! code ERESOLVE
npm ERR! ERESOLVE unable to resolve dependency tree
```

**Solution:**
```cmd
cd frontend

# Clean and reinstall
rmdir /s /q node_modules
del package-lock.json
npm cache clean --force
npm install --legacy-peer-deps
```

---

### **Problem: Vite not recognized**

**Error:**
```
'vite' is not recognized as an internal or external command
```

**Solution:**
Run `REINSTALL.bat` or:
```cmd
cd frontend
rmdir /s /q node_modules
npm install --legacy-peer-deps
```

---

### **Problem: Port already in use**

**Error:**
```
Error: listen EADDRINUSE: address already in use :::8000
```

**Solution:**
1. Run `STOP.bat` to kill existing processes
2. OR manually:
   ```cmd
   # Kill process on port 8000 (backend)
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   
   # Kill process on port 3000 (frontend)
   netstat -ano | findstr :3000
   taskkill /PID <PID> /F
   ```

---

### **Problem: Antivirus blocking installation**

**Error:**
```
Access denied / Permission denied
```

**Solution:**
1. Temporarily disable antivirus
2. Run `SETUP.bat` as Administrator (right-click → Run as administrator)
3. Add folder to antivirus exclusions
4. Re-enable antivirus

---

### **Problem: Long path issues**

**Error:**
```
The system cannot find the path specified
```

**Solution:**
1. Move application to shorter path (e.g., `C:\DataValidationUX\`)
2. Enable long paths in Windows:
   - Run `regedit`
   - Navigate to: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem`
   - Set `LongPathsEnabled` to `1`
   - Restart computer

---

## Installation Checklist

Use this checklist to track your installation:

- [ ] Downloaded Python 3.11+ installer
- [ ] Downloaded Node.js 20.x+ installer
- [ ] Installed Python (with PATH option)
- [ ] Verified Python: `python --version`
- [ ] Installed Node.js
- [ ] Verified Node: `node --version`
- [ ] Verified npm: `npm --version`
- [ ] Extracted application package
- [ ] Verified folder structure
- [ ] Ran `SETUP.bat`
- [ ] Setup completed successfully
- [ ] Ran `START.bat`
- [ ] Opened browser to http://localhost:3000
- [ ] Saw dashboard page
- [ ] Application working

---

## System Requirements

### **Minimum:**
- Windows 10 64-bit
- 4 GB RAM
- 2 GB free disk space
- Dual-core processor

### **Recommended:**
- Windows 11 64-bit
- 8 GB RAM
- 5 GB free disk space
- Quad-core processor
- SSD storage

---

## Installation Time

| Step | Time |
|------|------|
| Download installers | 5-10 minutes |
| Install Python | 2 minutes |
| Install Node.js | 2 minutes |
| Extract package | 1 minute |
| Run SETUP.bat | 5-10 minutes |
| Start application | 1 minute |
| **Total** | **15-25 minutes** |

---

## Disk Space Requirements

| Component | Size |
|-----------|------|
| Python installer | 30 MB |
| Node.js installer | 35 MB |
| Application source | 10 MB |
| Python dependencies | 500 MB |
| Node.js dependencies | 300 MB |
| Database (runtime) | 1-100 MB |
| **Total** | **~1 GB** |

---

## Network Requirements

Installation requires internet for:
- Downloading installers (if not included)
- Installing Python packages (from PyPI)
- Installing Node.js packages (from npm registry)

**Offline Installation:**
- Possible with pre-downloaded installers
- Requires dependency cache (advanced)
- See `OFFLINE_INSTALLATION.md` for details

---

## Next Steps

After successful installation:

1. **Read User Guide:** `USER_GUIDE.md`
2. **Try Sample Validation:** Upload test files
3. **Explore Features:** Dashboard, history, reports
4. **Customize Settings:** Metadata, output names

---

## Support

**If installation fails:**

1. Check `TROUBLESHOOTING.md`
2. Review error messages carefully
3. Verify Python and Node.js are in PATH
4. Try running individual commands manually
5. Contact support with:
   - Error messages (copy full text)
   - Python version: `python --version`
   - Node version: `node --version`
   - Windows version: `winver`
   - Steps you tried

---

## Success Criteria

Installation is successful when:

✅ SETUP.bat completes without errors
✅ START.bat starts both servers
✅ Browser opens to http://localhost:3000
✅ Dashboard page loads
✅ No error messages in CMD windows

**You're ready to use Data Validation UX! 🎉**
