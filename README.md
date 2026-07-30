# 📊 Data Validation UX

A professional web application for validating and comparing Excel, CSV, PDF, and Database files with intelligent column matching and detailed reporting.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![Node](https://img.shields.io/badge/node-14+-green)

---

## 🚀 Quick Start (One-Click Installation)

### Prerequisites

1. **Python 3.8+** - [Download here](https://www.python.org/downloads/)
   - ⚠️ During installation, check ✅ "Add Python to PATH"

2. **Node.js 14+** - [Download here](https://nodejs.org/)
   - npm comes automatically with Node.js

### Installation Steps

**Step 1:** Extract the project to any folder (e.g., `C:\DataValidationUX`)

**Step 2:** Double-click `INSTALL.bat`
   - Installs all dependencies automatically
   - Wait for "Installation Successful!" message
   - Takes 2-5 minutes

**Step 3:** Double-click `START.bat`
   - Starts both backend and frontend servers
   - Opens application in browser automatically
   - URL: http://localhost:5173

**Step 4:** To stop, double-click `STOP.bat`

**That's it!** 🎉

---

## 📦 What You Can Do

### Validation Types

✅ **Excel** - Single file & Batch validation  
✅ **CSV** - Single file & Batch validation (3-5x faster than Excel)  
✅ **PDF** - Single file validation  
✅ **Database** - Coming soon  

### Key Features

📋 **Column Differences List** - Shows which columns have mismatches  
📝 **Metadata Tracking** - Category, Dev Cycle, Developer, QA, Business User  
📊 **Dashboard & History** - Real-time metrics with filtering  
📈 **Detailed Reports** - Excel reports with color-coded differences  
🎯 **Smart Matching** - Handles case/space differences automatically  

---

## 📖 How to Use

### Excel/CSV Single Validation

1. Click **Excel** or **CSV** → **Single** in left menu
2. Upload source file and target file
3. Enter report name (auto-generated)
4. **(Optional)** Fill metadata fields:
   - Category (e.g., "Financial Reports")
   - Dev Cycle (e.g., "Sprint 24")
   - Developer, QA, Business User
5. Click **Start Validation**
6. Download report when complete

### Batch Validation

1. Click **Excel** or **CSV** → **Batch**
2. Upload multiple file pairs
3. Enter pattern (default: `BOBJ,PBI`)
4. Click **Start Validation**
5. Download index report + individual reports

### Understanding Reports

**OVERVIEW Sheet:**
- Summary statistics
- Match percentage
- **📋 COLUMNS WITH DIFFERENCES** - Lists problematic columns
- **📋 VALIDATION METADATA** - Shows your metadata

**Comparison Sheet:**
- Side-by-side comparison
- Yellow highlighting = differences
- "COLUMN MISSING" for missing columns

---

## 🎨 Dashboard

- **Metrics**: Today, Weekly, Monthly, All Time
- **Filter**: By type (Excel, CSV, PDF, Database)
- **Tables**: Show Category & Developer metadata
- **Search**: Find validations quickly

---

## 🔧 Troubleshooting

### Backend Won't Start
```bash
# Check Python
python --version

# Install dependencies manually
cd backend
pip install -r requirements.txt
```

### Frontend Won't Start
```bash
# Check Node.js
node --version

# Install dependencies manually
cd frontend
npm install
```

### Port Already in Use
- Restart computer, or
- Run `STOP.bat` to kill existing servers

### Validation Stuck
- Restart: Close servers, run `START.bat` again
- Try smaller files first
- Check file isn't corrupted

---

## 📁 Project Structure

```
DataValidationUX/
├── INSTALL.bat         # Install dependencies
├── START.bat          # Start application
├── STOP.bat           # Stop application
├── README.md          # This file
├── backend/           # Python FastAPI backend
│   ├── app/          # API routes & services
│   ├── jobs_data/    # Job storage
│   └── requirements.txt
└── frontend/          # React + TypeScript
    ├── src/          # Source code
    └── package.json
```

---

## 🔒 Data Privacy

- All data processed **locally** on your machine
- No data sent to external servers
- Files stored temporarily in `backend/temp_uploads/`
- Job history stored in `backend/jobs_data/`

**To Clear Data:**
```bash
# Delete uploaded files
rd /s /q backend\temp_uploads
mkdir backend\temp_uploads

# Delete job history
rd /s /q backend\jobs_data
mkdir backend\jobs_data
```

---

## 📊 Performance

| File Type | Rows | Time | Memory |
|-----------|------|------|--------|
| CSV | 1K | 2-3 sec | 50MB |
| CSV | 100K | 10-20 sec | 500MB |
| CSV | 1M | 1-3 min | 2GB |
| Excel | 1K | 3-5 sec | 100MB |
| Excel | 100K | 30-60 sec | 1.5GB |

**Note:** CSV is 3-5x faster than Excel

---

## 💡 Tips

1. **Use consistent file naming** for batch validation
2. **Fill metadata fields** for better tracking
3. **Use key columns** if row order differs
4. **Start small** then scale to larger files
5. **Check reports** in Excel for detailed analysis

---

## 📝 Version 1.0.0

**Features:**
- Excel, CSV, PDF validation
- Dashboard with metrics
- Metadata tracking
- Column differences list
- Smart column matching
- Real-time progress

**Tech Stack:**
- Backend: Python, FastAPI, Pandas
- Frontend: React, TypeScript, Material-UI

---

## 🆘 Need Help?

Check these files:
- `COMPLETE_FEATURE_SUMMARY.md` - Full feature list
- `METADATA_FEATURE_COMPLETE.md` - Metadata guide
- `QUICK_FIX_GUIDE.md` - Common fixes

---

## 📜 License

MIT License - Free to use and modify

---

## ✅ Quick Start Checklist

- [ ] Installed Python 3.8+ (with "Add to PATH")
- [ ] Installed Node.js 14+
- [ ] Extracted project
- [ ] Ran INSTALL.bat (wait for success)
- [ ] Ran START.bat
- [ ] Application opened in browser
- [ ] Tested with sample files

**Ready to validate!** 🎉

---

**Application URL:** http://localhost:5173  
**Backend API:** http://localhost:8000  
**Health Check:** http://localhost:8000/health
