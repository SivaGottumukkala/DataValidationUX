# Installation Requirements - Complete List

**Everything that needs to be installed for Data Validation UX framework**

---

## Base Software Requirements (Must Install Manually)

### **1. Python 3.11 or Higher**

**Version:** 3.11.0 or higher (Recommended: 3.11.9)

**Download:**
- Official site: https://www.python.org/downloads/
- Direct link: https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe
- Size: ~30 MB

**Installation:**
```
⚠️ CRITICAL: Check "Add Python to PATH" during installation!

Installation options:
[✓] Install launcher for all users (recommended)
[✓] Add Python 3.11 to PATH  ← MUST CHECK THIS!

Click "Install Now"
```

**What gets installed:**
- Python interpreter (python.exe)
- pip (package manager)
- Standard library
- Python Launcher

**Installed to:**
- `C:\Users\<Username>\AppData\Local\Programs\Python\Python311\`
- OR `C:\Program Files\Python311\`

---

### **2. Node.js 20.x LTS or Higher**

**Version:** 20.11.0 or higher (Recommended: 20.11.0 LTS)

**Download:**
- Official site: https://nodejs.org/
- Direct link: https://nodejs.org/dist/v20.11.0/node-v20.11.0-x64.msi
- Size: ~35 MB

**Installation:**
```
Run installer and click "Next" through wizard
Accept license agreement
Use default installation directory
```

**What gets installed:**
- Node.js runtime
- npm (Node Package Manager)
- npx (Node Package Runner)

**Installed to:**
- `C:\Program Files\nodejs\`

---

## Python Packages (Installed via SETUP.bat)

**Total: 64 packages | Size: ~500 MB**

### **Core Framework (9 packages)**

1. **fastapi==0.115.5** - Web framework for backend API
2. **uvicorn[standard]==0.32.1** - ASGI server to run FastAPI
3. **pydantic==2.10.3** - Data validation using Python type hints
4. **pydantic-settings==2.6.1** - Settings management
5. **python-multipart==0.0.17** - File upload support
6. **python-dotenv==1.0.1** - Environment variable management
7. **aiofiles==24.1.0** - Async file operations
8. **httpx==0.27.2** - HTTP client (async compatible)
9. **jinja2==3.1.4** - Template engine for reports

### **Database Layer (10 packages)**

10. **sqlalchemy==2.0.36** - SQL ORM (Object-Relational Mapping)
11. **alembic==1.14.0** - Database migration tool
12. **psycopg2-binary==2.9.10** - PostgreSQL adapter (future support)
13. **PyMySQL==1.1.1** - MySQL adapter (future support)
14. **redis==5.2.0** - Redis client for caching
15. **celery==5.4.0** - Distributed task queue

**Database adapters (commented out, install if needed):**
- cx-Oracle==8.3.0 (Oracle database)
- pyodbc==5.2.0 (ODBC databases)
- ibm-db==3.2.3 (IBM DB2)
- IfxPy==3.0.5 (Informix)

### **Data Processing (8 packages)**

16. **pandas==2.2.3** - Data manipulation and analysis
17. **numpy==2.1.3** - Numerical computing
18. **openpyxl==3.1.5** - Excel file reading/writing (.xlsx)
19. **xlrd==2.0.1** - Excel file reading (.xls)
20. **pyarrow==18.1.0** - Apache Arrow for fast data processing
21. **pdfplumber==0.11.4** - PDF table extraction
22. **Levenshtein==0.26.1** - Fast string matching
23. **python-Levenshtein==0.26.1** - Levenshtein backend

### **String Matching (3 packages)**

24. **jellyfish==1.1.0** - Phonetic encoding and string comparison
25. **fuzzywuzzy==0.18.0** - Fuzzy string matching

### **AI/GenAI Integration (2 packages)**

26. **anthropic==0.40.0** - Claude AI API client
27. **openai==1.57.0** - OpenAI API client

### **Security & Authentication (3 packages)**

28. **python-jose[cryptography]==3.3.0** - JWT tokens
29. **passlib[bcrypt]==1.7.4** - Password hashing
30. **email-validator==2.2.0** - Email validation

### **Reporting & Visualization (4 packages)**

31. **reportlab==4.2.5** - PDF report generation
32. **plotly==5.24.1** - Interactive charts
33. **kaleido==0.2.1** - Static image export for Plotly

### **Monitoring & Logging (2 packages)**

34. **python-json-logger==3.2.1** - JSON log formatting
35. **prometheus-client==0.21.0** - Metrics and monitoring

### **Testing (3 packages)**

36. **pytest==9.1.1** - Testing framework
37. **pytest-asyncio==0.24.0** - Async test support
38. **pytest-cov==7.1.0** - Code coverage

### **Dependencies (Auto-installed, ~32 packages)**

These are automatically installed as dependencies:
- click, typing-extensions, starlette, anyio
- colorama, sniffio, h11, websockets
- greenlet, mako, markupsafe
- python-dateutil, pytz, tzdata
- pillow, et-xmlfile, defusedxml
- cryptography, cffi, pycparser
- bcrypt, pyyaml, multidict
- idna, certifi, charset-normalizer
- urllib3, attrs, exceptiongroup
- iniconfig, packaging, pluggy
- tomli, coverage
- ... and more

**Total Python packages: ~64**

---

## Node.js Packages (Installed via SETUP.bat)

**Total: 400+ packages | Size: ~300 MB**

### **Core Framework (9 packages)**

1. **react==19.2.8** - UI framework
2. **react-dom==19.2.8** - React DOM rendering
3. **vite==8.1.5** - Build tool and dev server
4. **typescript==5.7.3** - TypeScript compiler
5. **@vitejs/plugin-react==4.3.4** - React plugin for Vite
6. **react-router-dom==7.18.2** - Client-side routing
7. **axios==1.19.0** - HTTP client
8. **zustand==5.0.14** - State management
9. **@tanstack/react-query==5.101.4** - Data fetching/caching

### **UI Components (4 packages)**

10. **@mui/material==9.2.0** - Material-UI components
11. **@mui/icons-material==9.2.0** - Material-UI icons
12. **@emotion/react==11.14.0** - CSS-in-JS (MUI dependency)
13. **@emotion/styled==11.14.1** - Styled components (MUI dependency)

### **Forms & File Upload (2 packages)**

14. **react-hook-form==7.83.0** - Form validation
15. **react-dropzone==19.1.1** - Drag-and-drop file upload

### **Charts & Visualization (2 packages)**

16. **chart.js==4.5.1** - Chart library
17. **react-chartjs-2==5.3.1** - React wrapper for Chart.js

### **Development Tools (7 packages)**

18. **@types/react==19.2.8** - TypeScript types for React
19. **@types/react-dom==19.2.8** - TypeScript types for React DOM
20. **@typescript-eslint/eslint-plugin==8.20.0** - TypeScript linting
21. **@typescript-eslint/parser==8.20.0** - TypeScript parser
22. **eslint==9.18.2** - JavaScript linter
23. **eslint-plugin-react-hooks==5.1.0** - React hooks linting
24. **eslint-plugin-react-refresh==0.4.18** - React refresh linting

### **Dependencies (Auto-installed, ~380 packages)**

These are automatically installed as dependencies:
- @babel/runtime, @emotion/cache, @emotion/serialize
- @popperjs/core, @mui/core-engine, @mui/system
- react-is, prop-types, clsx, hoist-non-react-statics
- tslib, scheduler, loose-envify
- file-selector, attr-accept
- @kurkle/color, @types/estree, @types/json-schema
- acorn, ajv, ansi-regex, ansi-styles
- argparse, array-includes, array-union
- balanced-match, brace-expansion, braces
- chalk, color-convert, color-name
- combined-stream, concat-map, cross-spawn
- debug, deep-is, delayed-stream
- ... and ~350 more packages

**Total Node.js packages: ~400**

---

## Database (Auto-created)

### **SQLite Database**

**File:** `backend/validations.db`

**What's created:**
```sql
Tables:
- jobs (main validation jobs)
- job_metadata (job metadata)
- job_results (validation results)
- job_batch_results (batch validation results)
- alembic_version (migration tracking)

Indexes:
- idx_jobs_created_at
- idx_jobs_status
- idx_jobs_type
- idx_jobs_completed_at
- idx_metadata_job_id
- idx_results_job_id
```

**Size:** Starts at ~100 KB, grows with data

**Location:** `C:\MyProjects\DataValidationUX\backend\validations.db`

---

## Complete Disk Space Breakdown

| Component | Size |
|-----------|------|
| **Base Software** | |
| Python 3.11 installer | 30 MB |
| Python 3.11 installed | 100 MB |
| Node.js 20.x installer | 35 MB |
| Node.js 20.x installed | 50 MB |
| **Application** | |
| Backend source code | 5 MB |
| Frontend source code | 3 MB |
| Documentation | 2 MB |
| **Dependencies** | |
| Python packages (64) | 500 MB |
| Node.js packages (400+) | 300 MB |
| **Runtime** | |
| SQLite database | 1-100 MB |
| Temp uploads | 0-500 MB |
| Generated reports | 0-100 MB |
| Logs | 0-50 MB |
| **Total Required** | **~1.2 GB** |
| **Total with temp data** | **~1.8 GB** |

---

## Installation Time Breakdown

| Step | Time |
|------|------|
| Download Python installer | 1-2 min |
| Install Python | 2 min |
| Download Node.js installer | 1-2 min |
| Install Node.js | 2 min |
| Extract application package | 1 min |
| **Manual steps total** | **~8 min** |
| | |
| Upgrade pip | 30 sec |
| Install Python packages (64) | 3-5 min |
| Install Node.js packages (400+) | 3-5 min |
| Initialize database | 10 sec |
| Run tests | 30 sec |
| **Automated setup total** | **~8 min** |
| | |
| **TOTAL INSTALLATION TIME** | **~15-20 min** |

---

## System Requirements

### **Operating System**

**Required:**
- Windows 10 64-bit (version 1909 or higher)
- OR Windows 11 64-bit

**Not supported:**
- Windows 7, 8, 8.1 (deprecated)
- Windows 10 32-bit
- Windows Server (untested, may work)

### **Hardware**

**Minimum:**
- Processor: Dual-core 2.0 GHz
- RAM: 4 GB
- Disk: 2 GB free space
- Display: 1280x720

**Recommended:**
- Processor: Quad-core 2.5 GHz or higher
- RAM: 8 GB or higher
- Disk: 5 GB free space (SSD preferred)
- Display: 1920x1080

### **Network**

**During Installation:**
- Internet connection required for downloading:
  - Python packages from PyPI
  - Node.js packages from npm registry
- Bandwidth: ~800 MB download
- Speed: Broadband recommended

**During Runtime:**
- No internet required (runs locally)
- Optional: Internet for AI features (if enabled)

### **Permissions**

**Required:**
- Administrator rights to install Python and Node.js
- Write permissions to installation directory
- Firewall exceptions for localhost ports 3000 and 8000

---

## Optional Software

### **1. Git for Windows (Optional)**

**Purpose:** Version control

**Download:** https://git-scm.com/download/win

**Size:** ~50 MB

**When needed:**
- If you want to track code changes
- If you want to push to GitHub/GitLab
- If working in team environment

**Not needed for:**
- Running the application
- Using the application

### **2. VS Code (Optional)**

**Purpose:** Code editor

**Download:** https://code.visualstudio.com/

**Size:** ~100 MB

**When needed:**
- If you want to modify code
- If you want to debug issues
- If you want to customize application

**Not needed for:**
- Running the application
- Using the application

### **3. DB Browser for SQLite (Optional)**

**Purpose:** View/edit SQLite database

**Download:** https://sqlitebrowser.org/

**Size:** ~10 MB

**When needed:**
- If you want to browse database
- If you want to run SQL queries
- If you want to export data

**Not needed for:**
- Running the application
- Using the application

### **4. 7-Zip (Optional)**

**Purpose:** ZIP file creation/extraction

**Download:** https://www.7-zip.org/

**Size:** ~2 MB

**When needed:**
- For package creation (CREATE_PACKAGE.bat)
- For advanced ZIP operations

**Not needed for:**
- Running the application
- Basic ZIP extraction (Windows built-in works)

---

## What SETUP.bat Installs Automatically

When you run `SETUP.bat`, it automatically installs:

✅ **All Python packages (64 packages):**
```cmd
pip install -r backend/requirements.txt
```

Installs:
- FastAPI, uvicorn, pydantic
- SQLAlchemy, alembic
- pandas, numpy, openpyxl
- All dependencies (~64 total)

✅ **All Node.js packages (400+ packages):**
```cmd
npm install --legacy-peer-deps
```

Installs:
- React, React DOM, Vite
- Material-UI, Emotion
- TypeScript, ESLint
- All dependencies (~400 total)

✅ **Database initialization:**
- Creates validations.db
- Creates tables and indexes
- Runs Alembic migrations

✅ **System verification:**
- Tests SQLAlchemy connection
- Tests Alembic migrations
- Verifies system ready

---

## What You Must Install Manually

### **Before running SETUP.bat:**

❌ **Python 3.11+**
- Download installer
- Run installer
- **CHECK "Add Python to PATH"**
- Verify: `python --version`

❌ **Node.js 20.x+**
- Download installer
- Run installer
- Verify: `node --version`
- Verify: `npm --version`

### **That's it!**

Everything else is automatic via SETUP.bat.

---

## Installation Order

**Correct order:**

1. ✅ Install Python 3.11+
2. ✅ Install Node.js 20.x+
3. ✅ Extract application package
4. ✅ Run SETUP.bat (automatic)
5. ✅ Run START.bat
6. ✅ Use application

**Wrong order (will fail):**

❌ Run SETUP.bat before Python installed
❌ Run SETUP.bat before Node.js installed
❌ Skip Python PATH configuration
❌ Install packages manually (unnecessary)

---

## Verification Commands

### **After Installing Python:**
```cmd
python --version
# Should show: Python 3.11.x

pip --version
# Should show: pip 24.x.x from ... (python 3.11)

python -m pip list
# Should show: pip, setuptools, etc.
```

### **After Installing Node.js:**
```cmd
node --version
# Should show: v20.x.x

npm --version
# Should show: 10.x.x

npm config get prefix
# Should show: C:\Users\...\AppData\Roaming\npm
```

### **After Running SETUP.bat:**
```cmd
cd backend
pip list | wc -l
# Should show: ~64 packages

cd ../frontend
dir node_modules | find /C /V ""
# Should show: ~400 folders

cd ..
dir backend\validations.db
# Should exist: validations.db
```

---

## Troubleshooting Installation

### **Problem: Python not found**

**Check:**
```cmd
python --version
```

**If not found:**
1. Reinstall Python with "Add Python to PATH" checked
2. Manually add to PATH:
   - System Properties → Environment Variables
   - Edit "Path"
   - Add: `C:\Users\<Username>\AppData\Local\Programs\Python\Python311`
   - Add: `C:\Users\<Username>\AppData\Local\Programs\Python\Python311\Scripts`

### **Problem: Node not found**

**Check:**
```cmd
node --version
npm --version
```

**If not found:**
1. Restart Command Prompt
2. Restart computer
3. Reinstall Node.js
4. Check installed: Control Panel → Programs → Node.js

### **Problem: pip install fails**

**Solutions:**
```cmd
# Upgrade pip
python -m pip install --upgrade pip

# Clear cache
pip cache purge

# Install with user flag
pip install -r requirements.txt --user

# Install without cache
pip install -r requirements.txt --no-cache-dir
```

### **Problem: npm install fails**

**Solutions:**
```cmd
# Clear cache
npm cache clean --force

# Remove node_modules
rmdir /s /q node_modules
del package-lock.json

# Reinstall
npm install --legacy-peer-deps

# Try different registry
npm config set registry https://registry.npmjs.org/
npm install --legacy-peer-deps
```

---

## Summary

### **Manual Installation (2 items):**
1. ✅ Python 3.11+ with PATH
2. ✅ Node.js 20.x+

### **Automatic Installation (464 items):**
- 64 Python packages
- 400 Node.js packages
- SQLite database
- Alembic migrations

### **Total Items Installed:** 466

### **Total Size:** ~1.2 GB

### **Total Time:** ~15-20 minutes

---

## Quick Reference

**Installers needed:**
```
python-3.11.9-amd64.exe  (~30 MB)
node-v20.11.0-x64.msi    (~35 MB)
```

**Commands to verify:**
```cmd
python --version   # 3.11+ required
node --version     # v20.x+ required
npm --version      # 10.x+ included with Node
```

**Installation command:**
```cmd
SETUP.bat   # Installs everything automatically
```

**That's everything that gets installed! 📦**
