# Demo Excel Files - Complete Specification

**Comprehensive demo data created for client presentation**

---

## Files Created

### 1. DEMO_SOURCE_DATA.xlsx
**Location:** `backend/DEMO_SOURCE_DATA.xlsx`

**Contains 3 sheets:**

| Sheet Name | Rows | Columns | Description |
|------------|------|---------|-------------|
| **Employee_Records** | 10,000 | 10 | Complete employee database |
| **Department_Master** | 1,000 | 10 | Department information |
| **Project_Assignments** | 5,000 | 10 | Project-employee assignments |

---

### 2. DEMO_TARGET_DATA.xlsx
**Location:** `backend/DEMO_TARGET_DATA.xlsx`

**Contains 3 sheets (with DIFFERENT names and columns):**

| Sheet Name | Rows | Columns | Description |
|------------|------|---------|-------------|
| **Employees** | 9,980 | 10 | Modified employee data (50 deleted, 30 added) |
| **Departments** | 1,000 | 10 | Modified department data |
| **Projects** | 5,000 | 10 | Modified project data |

---

## Sheet 1: Employee Data

### SOURCE Sheet: "Employee_Records" (10,000 rows)

**Columns:**
1. `Employee_ID` - EMP00001 to EMP10000
2. `First_Name` - Common first names
3. `Last_Name` - Common last names
4. `Email` - emp00001@company.com format
5. `Department` - Sales, Engineering, HR, Finance, etc. (10 departments)
6. `Job_Title` - Manager, Senior Developer, Analyst, etc.
7. `Salary` - $40,000 to $150,000
8. `Hire_Date` - 2015-2025 date range
9. `Location` - 10 US cities
10. `Status` - Active (90%), On Leave (5%), Inactive (5%)

### TARGET Sheet: "Employees" (9,980 rows)

**Column Name Changes:**
- `Employee_ID` → `EmpID` ✓
- `First_Name` → `FirstName` ✓
- `Last_Name` → `LastName` ✓
- `Email` → `Email_Address` ✓
- `Department` → `Dept` ✓
- `Job_Title` → `Position` ✓
- `Hire_Date` → `JoinDate` ✓
- `Location` → `Office_Location` ✓
- `Salary` - Same ✓
- `Status` - Same ✓

**Data Changes:**
- **500 mismatches (5%):**
  - Salary changes: ±$5,000
  - Department changes
  - Status changes (Terminated)
  - Email changes (prefix added)
  - Location changes
- **50 rows deleted** - Missing in target
- **30 rows added** - EMP10001-EMP10030 (new employees)

**Expected Match Rate:** ~95%

---

## Sheet 2: Department Data

### SOURCE Sheet: "Department_Master" (1,000 rows)

**Columns:**
1. `Department_Code` - DEPT0001 to DEPT1000
2. `Department_Name` - Department name with region
3. `Manager_Name` - Manager full name
4. `Budget` - $100,000 to $5,000,000
5. `Employee_Count` - 5 to 200 employees
6. `Cost_Center` - CC1000 to CC9999
7. `Location` - 10 US cities
8. `Established_Date` - 2010-2020 date range
9. `Division` - North America, Europe, Asia Pacific, Latin America
10. `Status` - Active (85%), Closed (10%), Pending (5%)

### TARGET Sheet: "Departments" (1,000 rows)

**Column Name Changes:**
- `Department_Code` → `DeptCode` ✓
- `Department_Name` → `DeptName` ✓
- `Manager_Name` → `ManagerName` ✓
- `Employee_Count` → `TotalEmployees` ✓
- `Cost_Center` → `CostCenter` ✓
- `Established_Date` → `EstDate` ✓
- `Budget` - Same ✓
- `Location` - Same ✓
- `Division` - Same ✓
- `Status` - Same ✓

**Data Changes:**
- **100 mismatches (10%):**
  - Budget changes: ±$100,000
  - Employee count changes: ±10-20
  - Manager name changes

**Expected Match Rate:** ~90%

---

## Sheet 3: Project Assignment Data

### SOURCE Sheet: "Project_Assignments" (5,000 rows)

**Columns:**
1. `Project_ID` - PRJ00001 to PRJ05000
2. `Project_Name` - 10 project types (Website Redesign, CRM Implementation, etc.)
3. `Employee_ID` - References Employee_ID (EMP00001-EMP10000)
4. `Start_Date` - 2023 date range
5. `End_Date` - 2024 date range
6. `Hours_Allocated` - 10 to 500 hours
7. `Project_Status` - In Progress (50%), Completed (30%), On Hold (15%), Cancelled (5%)
8. `Budget_Allocated` - $10,000 to $500,000
9. `Priority` - High, Medium, Low
10. `Department` - Same 10 departments

### TARGET Sheet: "Projects" (5,000 rows)

**Column Name Changes:**
- `Project_ID` → `ProjectID` ✓
- `Project_Name` → `ProjectName` ✓
- `Employee_ID` → `EmpID` ✓
- `Start_Date` → `StartDate` ✓
- `End_Date` → `EndDate` ✓
- `Hours_Allocated` → `AllocatedHours` ✓
- `Project_Status` → `Status` ✓
- `Budget_Allocated` → `ProjectBudget` ✓
- `Priority` - Same ✓
- `Department` → `Dept` ✓

**Data Changes:**
- **400 mismatches (8%):**
  - Status changes (Completed, Cancelled, Delayed)
  - Hours changes: ±50-100
  - Budget changes: ±$50,000
  - Priority changes (Critical, Low)

**Expected Match Rate:** ~92%

---

## Mismatch Summary

### Overall Statistics

| Sheet | Source Rows | Target Rows | Mismatches | Match Rate |
|-------|-------------|-------------|------------|------------|
| Employee | 10,000 | 9,980 | ~500 (5%) | ~95% |
| Department | 1,000 | 1,000 | ~100 (10%) | ~90% |
| Project | 5,000 | 5,000 | ~400 (8%) | ~92% |

### Key Differences

**1. Sheet Names:**
- Employee_Records → Employees
- Department_Master → Departments
- Project_Assignments → Projects

**2. Column Names:**
- **ALL columns renamed** in each sheet
- Demonstrates system handles schema changes

**3. Data Changes:**
- Salary/budget variations
- Status changes
- Date changes
- Count/hours changes
- Row additions and deletions

---

## Demo Script Using These Files

### Single Sheet Validation

**Use Case 1: Employee Data**
```
Source: DEMO_SOURCE_DATA.xlsx → Sheet: Employee_Records
Target: DEMO_TARGET_DATA.xlsx → Sheet: Employees
Key Column: Employee_ID (or EmpID in target)
Expected Result: ~95% match, 500 mismatches, 50 missing, 30 extra
```

**Use Case 2: Department Data**
```
Source: DEMO_SOURCE_DATA.xlsx → Sheet: Department_Master
Target: DEMO_TARGET_DATA.xlsx → Sheet: Departments
Key Column: Department_Code (or DeptCode in target)
Expected Result: ~90% match, 100 mismatches
```

**Use Case 3: Project Data**
```
Source: DEMO_SOURCE_DATA.xlsx → Sheet: Project_Assignments
Target: DEMO_TARGET_DATA.xlsx → Sheet: Projects
Key Column: Project_ID (or ProjectID in target)
Expected Result: ~92% match, 400 mismatches
```

---

## Performance Expectations

### Processing Time

| Sheet | Rows | Estimated Time |
|-------|------|----------------|
| Employee_Records | 10,000 | 30-45 seconds |
| Department_Master | 1,000 | 5-10 seconds |
| Project_Assignments | 5,000 | 15-25 seconds |

**Total validation time: ~1-2 minutes per sheet**

### File Sizes

- DEMO_SOURCE_DATA.xlsx: ~1.5 MB
- DEMO_TARGET_DATA.xlsx: ~1.5 MB
- Generated reports: ~2-3 MB each

---

## Demo Talking Points

### Data Complexity

✅ **Large Scale:**
- 10,000 employee records
- Real-world data volumes
- Multiple related datasets

✅ **Schema Changes:**
- All column names different
- System handles mapping
- Shows flexibility

✅ **Multiple Sheet Types:**
- Employee transactional data
- Department master data
- Project assignment data
- Demonstrates versatility

### Validation Features Demonstrated

✅ **Intelligent Matching:**
- Handles renamed columns
- Uses key column (ID) matching
- Detects additions/deletions

✅ **Comprehensive Results:**
- Match percentages
- Mismatch details
- Missing/extra rows
- Column-by-column comparison

✅ **Professional Reporting:**
- Excel report with multiple sheets
- Color-coded differences
- Summary statistics
- Audit-ready output

---

## Using for Demo

### Step 1: Navigate to Excel Single

**Action:**
- Go to http://localhost:3001
- Click "Excel Single"

### Step 2: Upload Files

**Source:**
- Select: `backend/DEMO_SOURCE_DATA.xlsx`

**Target:**
- Select: `backend/DEMO_TARGET_DATA.xlsx`

### Step 3: Configure

**Output Name:** 
```
Employee_Validation_Demo
```

**Key Column:**
```
Employee_ID
```

**Metadata (optional):**
- Category: `HR Data`
- Developer: `Demo User`
- Dev Cycle: `Q4 2026`

### Step 4: Start Validation

**Click:** "Start Validation"

**Expected:**
- Processing: 30-45 seconds
- Progress updates
- Completion with statistics

### Step 5: View Results

**Expected Results:**
```
Match Percentage: ~95%
Matched Rows: ~9,500
Mismatched Rows: ~500
Source Only: 50
Target Only: 30
```

### Step 6: Download Report

**Report contains:**
- Summary sheet
- Matched rows
- Mismatched rows (highlighted)
- Source-only rows
- Target-only rows
- Statistics

---

## File Location

```
C:\MyProjects\DataValidationUX\backend\
├── DEMO_SOURCE_DATA.xlsx    (Source file - 10K+1K+5K rows)
├── DEMO_TARGET_DATA.xlsx    (Target file - modified data)
├── create_demo_files.py     (Generator script)
└── DEMO_FILES_INFO.md       (This documentation)
```

---

## Regenerating Files

If you need to regenerate with different data:

```cmd
cd backend
python create_demo_files.py
```

This will overwrite existing files with new random data.

---

## Summary

✅ **2 Excel files created**
✅ **3 sheets each** (different names)
✅ **16,000 total rows** (10K + 1K + 5K)
✅ **~1,000 intentional mismatches** (5-10%)
✅ **All columns renamed** (schema changes)
✅ **Row additions/deletions** (50 deleted, 30 added)
✅ **Realistic business data** (employees, departments, projects)
✅ **Ready for client demo** 🎯

**Files are located in backend/ directory and ready to use!**
