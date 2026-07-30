# 📖 User Guide - Data Validation UX

Complete step-by-step guide for using the application.

---

## 🚀 First Time Setup

### 1. Install Prerequisites

**Python 3.8+:**
1. Go to https://www.python.org/downloads/
2. Download latest Python 3.x
3. Run installer
4. ✅ **IMPORTANT:** Check "Add Python to PATH"
5. Click Install
6. Verify: Open Command Prompt, type `python --version`

**Node.js 14+:**
1. Go to https://nodejs.org/
2. Download LTS version
3. Run installer (use defaults)
4. Verify: Open Command Prompt, type `node --version`

### 2. Install Application

1. Extract `DataValidationUX.zip` to a folder (e.g., `C:\DataValidationUX`)
2. Open the folder
3. **Double-click `INSTALL.bat`**
4. Wait 2-5 minutes
5. Look for "Installation Successful!" message

### 3. Start Application

1. **Double-click `START.bat`**
2. Two terminal windows will open (Backend and Frontend)
3. Browser will open automatically to http://localhost:5173
4. You'll see the Dashboard

**⚠️ Keep both terminal windows open while using the app!**

### 4. Stop Application

**Option 1:** Double-click `STOP.bat`  
**Option 2:** Close both terminal windows

---

## 📊 Using Excel Single Validation

### Step-by-Step

**1. Navigate to Excel Validation**
- Click **Excel** in left sidebar
- Click **Single**

**2. Upload Files**
- **Source File**: Click or drag your BOBJ file
- **Target File**: Click or drag your PBI file
- Supported formats: `.xlsx`, `.xls`

**3. Configure Validation**
- **Report Name**: Auto-filled (you can edit)
- **Key Column** (Optional): Enter if row order differs
  - Example: `ID`, `Employee_ID`, `Order_Number`
  - Leave blank if rows are in same order

**4. Add Metadata** (Optional but recommended)
- **Category**: Type of validation (e.g., "Financial", "Operations")
- **Dev Cycle**: Sprint or release (e.g., "Sprint 24", "Q2 2026")
- **Developer**: Your name
- **QA**: QA tester name
- **Business User**: Stakeholder name

**5. Start Validation**
- Click **Start Validation** button
- Watch progress bar (0% → 30% → 100%)
- Typically takes 5-60 seconds depending on file size

**6. Download Report**
- Click **Download Report** button when complete
- File opens in Excel
- File saved to your Downloads folder

**7. Review Report**
- **OVERVIEW**: Check statistics and column analysis
- **Comparison**: See differences highlighted in yellow
- **Source/Target**: View original data

---

## 📋 Using CSV Single Validation

**Same steps as Excel**, but:
- Navigate to **CSV** → **Single**
- Upload `.csv` files
- **3-5x faster** than Excel!
- Report still outputs as Excel file

---

## 📦 Using Batch Validation

### When to Use Batch

- You have multiple file pairs to validate
- Files follow naming pattern (e.g., BOBJ_Report1, PBI_Report1)
- Want to process them all at once

### Step-by-Step

**1. Navigate to Batch**
- Click **Excel** → **Batch** (or **CSV** → **Batch**)

**2. Upload All Files**
- Click upload zone
- Select ALL files (both BOBJ and PBI files)
- Example: 6 files = 3 pairs

**3. Enter Pairing Pattern**
- Default: `BOBJ,PBI`
- System pairs files with "BOBJ" with files containing "PBI"
- Custom patterns: `Source,Target` or `Old,New`

**4. Add Metadata** (Optional)
- Same fields as single validation
- Applied to ALL pairs

**5. Start Batch Validation**
- Click **Start Validation**
- System detects pairs (e.g., "3 pairs detected")
- Processes all pairs in parallel
- Takes longer for multiple pairs

**6. Download Reports**
- **Index Report**: Summary of all pairs
- **Individual Reports**: Click to download each pair's report

---

## 📊 Understanding the Dashboard

### Metrics Cards

**Today**
- Files validated today
- Success/failure counts

**This Week**
- Last 7 days
- Rolling window

**This Month**
- Last 30 days
- Rolling window

**All Time**
- Total across all validations
- Updates based on filter

### Filter by Type

Click dropdown at top:
- **All Types**: Show everything
- **Excel**: Only Excel validations
- **CSV**: Only CSV validations
- **PDF**: Only PDF validations
- **Database**: Only database validations

**Note:** All metrics update when you change the filter!

### Recent Activity Tables

Three expandable sections:
- Today's Validations
- This Week's Validations
- This Month's Validations

**Each shows:**
- Time, Type, Source File, Target File
- **Category**, **Developer** (your metadata!)
- Status

**Features:**
- Click to expand/collapse
- Search box (find by filename or type)
- Pagination (25 per page)

---

## 📜 Using Validation History

### Purpose
View all past validations with search and filter.

### Features

**Three Time Periods:**
- Today's Validations
- This Week's Validations
- This Month's Validations

**For Each Job:**
- Date, Time, Type
- Source and Target filenames
- Category, Developer (metadata)
- Status, Match %
- **Download button** (for completed jobs)

**Actions:**
- **Filter by Type**: Dropdown at top
- **Search**: Find by filename
- **Download**: Click download icon

---

## 📈 Understanding Reports

### OVERVIEW Sheet

**Summary Section:**
- Total rows (source vs target)
- Rows compared
- Identical rows
- Different rows
- Match percentage

**📋 VALIDATION METADATA** (if you filled it)
- Category, Dev Cycle, Developer, QA, Business User
- Helps track who did what and why

**Column Analysis:**
- **Exact Matches**: Columns with identical names
- **Matched with WARNINGS**: Minor differences (case/space)
  - Example: "BOL No" vs "Bol No"
  - Data IS compared correctly!
- **Truly Missing**: Columns in source but not target
- **Extra in Target**: Columns in target but not source

**📋 COLUMNS WITH DIFFERENCES:**
- Lists specific columns that have mismatches
- Shows total count
- Quick way to identify problem areas

### Source/Target Sheets

- Full data from each file
- All columns and rows
- No modifications

### Comparison Sheet

**Format:**
- Alternating SOURCE and TARGET rows
- Side-by-side comparison

**Highlighting:**
- **Yellow** = Different values
- **"COLUMN MISSING"** = Column doesn't exist in that file

**Shows first 100 differences** (for performance)

**Warnings:**
If columns are missing/extra:
- **⚠️ COLUMN MISMATCH - ALL ROWS AFFECTED** (red banner)
- Explains that ALL rows have differences due to structure mismatch

---

## 🎯 Tips & Best Practices

### File Naming

**Good:**
```
BOBJ_Report1.xlsx, PBI_Report1.xlsx
BOBJ_Report2.xlsx, PBI_Report2.xlsx
```

**Bad:**
```
Report1_BOBJ.xlsx, Report1_PBI.xlsx
data_old.xlsx, data_new.xlsx
```

**Why:** Consistent prefixes work better with batch validation

### When to Use Key Columns

**Use Key Column when:**
- Rows are in different order
- Source has 100 rows, target has 100 rows, but order changed
- You have a unique identifier (ID, Employee_ID, etc.)

**Don't use Key Column when:**
- Rows are already in same order
- Files are simple position-based comparisons

**Example:**
```
Source (Key: ID):
ID | Name | Amount
1  | John | 100
2  | Jane | 200

Target (Key: ID - different order):
ID | Name | Amount
2  | Jane | 200
1  | John | 100
```
With Key Column = "ID", system matches correctly!

### Metadata Best Practices

**Category Examples:**
- Financial Reports
- HR Data
- Sales Analysis
- Inventory
- Operations

**Dev Cycle Examples:**
- Sprint 24
- Q2 2026
- Release 3.5
- Phase 2

**Why Fill Metadata:**
- Track who did what
- Organize validations by category
- Search in Dashboard
- Audit trail
- Appears in reports for documentation

### Performance Tips

**For Faster Processing:**
1. **Use CSV instead of Excel** (3-5x faster)
2. **Close other applications** when processing large files
3. **Start with small files** to test
4. **Use batch validation** for multiple pairs (processes in parallel)

**File Size Limits:**
- CSV: Up to 10 million rows
- Excel: Up to 1 million rows (Excel limitation)
- Files > 100MB may be slow

---

## 🔍 Common Scenarios

### Scenario 1: Identical Files

**What you'll see:**
- Match %: 100%
- Identical rows: All rows
- Different rows: 0
- No differences section

**Report shows:**
- All green
- "0 differences found"

### Scenario 2: Column Name Differences Only

**Example:**
- Source: "BOL No"
- Target: "Bol No" (case difference)

**What you'll see:**
- **Matched with WARNINGS** section
- Message: "Column NAMES differ (case/space) BUT row DATA is compared correctly"
- ✓ Values in these columns ARE matched
- If data matches: 100% identical

**Meaning:** Column names formatted differently, but data is the same!

### Scenario 3: Missing Columns

**Example:**
- Source has columns: ID, Name, Amount
- Target has columns: ID, Name

**What you'll see:**
- **⚠️ COLUMN MISMATCH** (red banner)
- Missing from target: 1 column (Amount)
- Result: 0% identical (ALL rows different)
- Every row shows "COLUMN MISSING" for Amount

**Meaning:** Files have different structure, data can't be fully compared

### Scenario 4: Data Differences

**Example:**
- Same columns in both files
- Row 1: Amount differs (100 vs 150)
- Row 2: Name differs (John vs Jon)

**What you'll see:**
- Match %: 0% (0/2 identical)
- Different rows: 2
- **📋 COLUMNS WITH DIFFERENCES**: Amount, Name

**Report shows:**
- Yellow highlighting on different cells
- Source value vs Target value side-by-side

---

## 🔧 Troubleshooting

### "Start Validation" Button Does Nothing

**Fix:**
1. Check both files uploaded (green checkmarks)
2. Check report name filled
3. Open browser console (F12) - look for errors
4. Refresh page and try again

### Validation Stuck at 30%

**Fix:**
1. Wait 2-3 minutes (large files take time)
2. If still stuck:
   - Close START.bat windows
   - Run START.bat again
   - Try validation again

### Download Button Not Working

**Fix:**
1. Check validation status is "completed" (green)
2. Refresh page
3. Check browser console (F12) for errors
4. Check Downloads folder - file might already be there

### Report Shows Wrong Results

**Check:**
1. Did you upload correct files?
2. Are files corrupted? (try opening in Excel first)
3. Is key column spelled correctly?
4. Are column names what you expect?

### Backend/Frontend Won't Start

**Fix:**
1. Run STOP.bat
2. Wait 10 seconds
3. Run START.bat again
4. If still fails:
   - Check Python: `python --version`
   - Check Node: `node --version`
   - Re-run INSTALL.bat

---

## ❓ FAQ

**Q: Can I validate files on a schedule?**
A: Not currently. Run manually when needed.

**Q: Where are my reports stored?**
A: Downloads folder + `backend/temp_uploads/`

**Q: Can others access my validation results?**
A: No, everything is local on your machine.

**Q: What if my files have millions of rows?**
A: CSV handles up to 10M rows. Excel limited to 1M (Excel limitation).

**Q: Can I compare 3 files at once?**
A: No, only 2 files (source vs target).

**Q: Does it work on Mac/Linux?**
A: Currently Windows only. Mac/Linux support possible with modifications.

**Q: Can I customize the report format?**
A: Not from UI. Can modify Python backend code.

**Q: What if column names are completely different?**
A: System won't auto-match. Files must have similar column names.

**Q: Can I pause a validation?**
A: No, but you can close browser and it continues in background.

---

## 📞 Getting Help

**Check these files:**
- `README.md` - Quick start guide
- `COMPLETE_FEATURE_SUMMARY.md` - Full feature list
- `METADATA_FEATURE_COMPLETE.md` - Metadata details
- `COLUMN_WARNING_CLARIFICATION.md` - Column matching explained

**Still stuck?**
1. Check browser console (F12) for errors
2. Check backend terminal for errors
3. Try with smaller test files
4. Re-run INSTALL.bat
5. Restart computer

---

**Happy Validating!** 🎉
