# Quick Reference - Data Validation UX

**One-page reference for installation and usage**

---

## 🚀 For External Testers - Quick Start

### **What You Need to Install (2 items):**

**1. Python 3.11+**
- Download: https://www.python.org/downloads/
- File: `python-3.11.9-amd64.exe`
- ⚠️ **CRITICAL**: Check "Add Python to PATH" during install!

**2. Node.js 20.x+**
- Download: https://nodejs.org/
- File: `node-v20.11.0-x64.msi`

### **Installation Steps (5 minutes):**

```
1. Extract ZIP to C:\DataValidationUX\
2. Run installers\python-3.11.9-amd64.exe (check PATH!)
3. Run installers\node-v20.11.0-x64.msi
4. Double-click SETUP.bat (wait 10 minutes)
5. Double-click START.bat
6. Open http://localhost:3000
```

**Done! Total time: 15-20 minutes**

---

## 📦 For Package Creator - Create Package

### **To Create Distribution Package:**

```cmd
cd C:\MyProjects\DataValidationUX
CREATE_PACKAGE.bat
```

### **Then:**

1. Download installers to `DataValidationUX-Package\installers\`:
   - `python-3.11.9-amd64.exe`
   - `node-v20.11.0-x64.msi`

2. Create ZIP:
   - Right-click `DataValidationUX-Package` folder
   - Send to → Compressed (zipped) folder

3. Share:
   - Email, cloud storage, or USB

**Package size: ~150 MB**

---

## 📋 What Gets Installed

### **Manual (User installs):**
- ✅ Python 3.11+ (~100 MB)
- ✅ Node.js 20.x+ (~50 MB)

### **Automatic (SETUP.bat installs):**
- ✅ 64 Python packages (~500 MB)
- ✅ 400+ Node.js packages (~300 MB)
- ✅ SQLite database
- ✅ Alembic migrations

**Total: 466 packages, ~1.2 GB**

---

## 🔧 Key Commands

### **Verify Installation:**
```cmd
python --version    # Should show 3.11.x
node --version      # Should show v20.x.x
npm --version       # Should show 10.x.x
```

### **Run Application:**
```cmd
START.bat           # Start servers
STOP.bat            # Stop servers
REINSTALL.bat       # Fix problems
```

### **Database:**
```cmd
cd backend
python test_sqlalchemy.py   # Test database
python test_alembic.py       # Test migrations
python -m alembic current    # Check version
```

---

## 📂 Package Structure

```
DataValidationUX-Package/
├── installers/
│   ├── python-3.11.9-amd64.exe
│   └── node-v20.11.0-x64.msi
├── application/
│   ├── backend/                # Python FastAPI
│   └── frontend/               # React app
├── docs/
│   ├── INSTALL_GUIDE.md
│   ├── USER_GUIDE.md
│   └── TROUBLESHOOTING.md
├── SETUP.bat                   # Automated setup
├── START.bat                   # Start app
├── STOP.bat                    # Stop app
└── README.txt                  # Quick start
```

---

## 🌐 Application URLs

```
Backend:  http://localhost:8000
Frontend: http://localhost:3000
API Docs: http://localhost:8000/docs
```

---

## 📊 System Requirements

**Minimum:**
- Windows 10 64-bit
- 4 GB RAM
- 2 GB disk space
- Dual-core CPU

**Recommended:**
- Windows 11 64-bit
- 8 GB RAM
- 5 GB disk space
- Quad-core CPU
- SSD

---

## 🔍 Troubleshooting

### **Python not found:**
```cmd
# Reinstall with PATH checked
# Or manually add to PATH
```

### **Node not found:**
```cmd
# Restart Command Prompt
# Or restart computer
```

### **SETUP.bat fails:**
```cmd
# Check Python: python --version
# Check Node: node --version
# Run REINSTALL.bat
```

### **Application won't start:**
```cmd
# Stop and restart
STOP.bat
START.bat

# Check ports not in use
netstat -ano | findstr :8000
netstat -ano | findstr :3000
```

---

## 📖 Documentation Files

| File | Purpose |
|------|---------|
| **INSTALLATION_REQUIREMENTS.md** | Complete list of everything installed |
| **INSTALL_GUIDE.md** | Step-by-step installation guide |
| **USER_GUIDE.md** | How to use the application |
| **TROUBLESHOOTING.md** | Common issues and fixes |
| **DEPLOYMENT_COMPLETE.md** | Deployment package guide |
| **SQLITE_IMPLEMENTED.md** | Database documentation |
| **SQLALCHEMY_COMPLETE.md** | ORM documentation |
| **ALEMBIC_GUIDE.md** | Migration documentation |
| **QUICK_REFERENCE.md** | This file |

---

## 🎯 Common Use Cases

### **Single File Validation:**
1. Navigate to "Excel Single"
2. Upload source file
3. Upload target file
4. Click "Start Validation"
5. Download report

### **Batch Validation:**
1. Prepare folder with file pairs:
   - `*_source.xlsx` / `*_target.xlsx`
2. Navigate to "Excel Batch"
3. Select folder
4. Click "Start Batch Validation"
5. Download consolidated report

### **View History:**
1. Navigate to "History"
2. Filter by status/type/date
3. Click job to view details
4. Download past reports

---

## 💾 Database Files

```
backend/validations.db         # Main database
backend/validations.db-shm     # Shared memory
backend/validations.db-wal     # Write-ahead log
backend/jobs_data/*.json.migrated  # Backup files
```

**Backup:**
```cmd
copy backend\validations.db backups\validations_%date%.db
```

---

## 🔄 Migration Commands

```cmd
cd backend

# Check current version
python -m alembic current

# View history
python -m alembic history

# Create migration
python -m alembic revision --autogenerate -m "Description"

# Apply migrations
python -m alembic upgrade head

# Rollback
python -m alembic downgrade -1
```

---

## 📞 Support Resources

**Installation Issues:**
- Check `docs\INSTALL_GUIDE.md`
- Run `REINSTALL.bat`
- Verify Python/Node versions

**Application Issues:**
- Check `docs\TROUBLESHOOTING.md`
- Check CMD windows for errors
- Verify files not password-protected

**Database Issues:**
- Run `python test_sqlalchemy.py`
- Run `python test_alembic.py`
- Check `backend\validations.db` exists

---

## ✅ Success Checklist

Installation successful when:
- [ ] `python --version` shows 3.11+
- [ ] `node --version` shows v20.x+
- [ ] SETUP.bat completes without errors
- [ ] START.bat starts both servers
- [ ] Browser opens to http://localhost:3000
- [ ] Dashboard page loads
- [ ] Can upload and validate files
- [ ] Can download reports

---

## 📊 Package Statistics

| Metric | Value |
|--------|-------|
| **Python packages** | 64 |
| **Node.js packages** | 400+ |
| **Total packages** | 466 |
| **Installation time** | 15-20 min |
| **Disk space** | 1.2 GB |
| **Package size** | 150 MB |
| **Manual steps** | 4 |
| **Automated steps** | 100+ |

---

## 🎓 Key Points

**For Testers:**
- Only install Python and Node.js manually
- SETUP.bat does everything else automatically
- Keep CMD windows open while using app
- Use STOP.bat before closing

**For Creators:**
- Run CREATE_PACKAGE.bat to build package
- Include Python and Node.js installers
- Test on clean VM before distributing
- Total package size: ~150 MB

**For Users:**
- Files must be .xlsx, .xls, or .csv
- Batch files need _source/_target naming
- Reports downloadable as Excel files
- All data stored in SQLite database

---

## 🚀 Quick Start Commands

```cmd
# Create package
CREATE_PACKAGE.bat

# Install (for tester)
SETUP.bat

# Use application
START.bat
# (opens http://localhost:3000)

# Stop application
STOP.bat

# Troubleshoot
REINSTALL.bat
```

---

**Everything you need on one page! 📄✨**
