# PDF Validation Guide

**Location:** `C:\MyProjects\DataValidationUX\backend\`  
**Created:** 2026-07-29  
**Status:** ✅ Ready for use

---

## 📋 Overview

PDF validation works exactly like Excel validation, but for PDF reports. The system:
1. Extracts tables from source and target PDFs
2. Compares data row-by-row
3. Generates Excel reports with differences highlighted
4. Supports batch processing of multiple PDF pairs

---

## 🚀 Quick Start

### Install Required Library

**Before first use, install pdfplumber:**

```bash
cd C:\MyProjects\DataValidationUX\backend
pip install pdfplumber
```

Or install all dependencies:

```bash
pip install -r requirements.txt
```

---

## 💻 Single PDF Pair Validation

### Command

```bash
cd C:\MyProjects\DataValidationUX\backend
python validate_pdf_reports.py "source.pdf" "target.pdf" "output_name"
```

### Example

```bash
python validate_pdf_reports.py ^
  "C:\Reports\BOBJ_Monthly_Report.pdf" ^
  "C:\Reports\PBI_Monthly_Report.pdf" ^
  "Monthly_Report_Validation"
```

### What It Does

1. **Extracts Tables:** Scans both PDFs page-by-page, extracts all tables
2. **Matches Tables:** Compares tables by page number and position
3. **Compares Data:** Row-by-row comparison of table data
4. **Generates Report:** Excel file with:
   - OVERVIEW sheet (summary statistics)
   - Detail sheets for each table comparison
   - Yellow highlights for differences

### Output

**File:** `Monthly_Report_Validation_PDF_Validation_20260729_123456.xlsx`

**Location:** `C:\MyProjects\DataValidationUX\backend\`

---

## 📦 Batch PDF Validation

### Command

```bash
cd C:\MyProjects\DataValidationUX\backend
python batch_validate_pdf_folder.py "C:\path\to\pdf\folder"
```

### Example

```bash
python batch_validate_pdf_folder.py "C:\Users\Siva.Gottumukkala\Downloads\Reports"
```

### What It Does

1. **Scans Folder:** Finds all PDF files in the folder
2. **Auto-Matches:** Pairs source (BOBJ_, Src_) with target (PBI_, PowerBI_)
3. **Validates Each Pair:** Runs validation on each matched pair
4. **Generates Reports:**
   - Individual validation report per pair
   - Index report summarizing all validations

### Output

**Files:**
- `Report1_PDF_Validation_20260729_123456.xlsx`
- `Report2_PDF_Validation_20260729_123456.xlsx`
- `PDF_Validation_Index_20260729_123456.xlsx` (summary)

**Location:** `C:\MyProjects\DataValidationUX\backend\`

---

## 🎯 Custom Patterns

### Default Patterns

**Source:** `BOBJ_`, `Src_`, `Source_`, `source_`  
**Target:** `PBI_`, `PowerBI_`, `Target_`, `target_`

### Using Custom Patterns

```bash
python batch_validate_pdf_folder.py "C:\Reports" --pattern "MySource_,MyTarget_"
```

### Multiple Patterns (OR logic)

```bash
python batch_validate_pdf_folder.py "C:\Reports" --pattern "BOBJ_|Source_,PBI_|Target_"
```

---

## 📊 Report Structure

### OVERVIEW Sheet

| Field | Description |
|-------|-------------|
| Generated | Timestamp of report creation |
| TABLE SUMMARY | List of all tables compared |
| Page | PDF page number |
| Table | Table number on that page |
| Source Rows | Number of rows in source table |
| Target Rows | Number of rows in target table |
| Common Cols | Columns present in both |
| Missing Cols | Columns in source but not target |
| Match % | Percentage of identical rows |
| Status | MATCH (green) or DIFFERENT (red) |

### Detail Sheets (Per Table)

**Sheet Name:** `Page1_Table1`, `Page2_Table1`, etc.

**Contents:**
1. **Metrics Section:**
   - Source/Target row counts
   - Identical vs Different rows
   - Match percentage

2. **Column Analysis:**
   - Common columns count
   - Missing columns (red highlight)
   - Extra columns (yellow highlight)

3. **Row Differences:**
   - Row number
   - Column name
   - Source value (yellow)
   - Target value (yellow)

---

## 🔍 How It Works

### Table Extraction

```python
# pdfplumber extracts tables from each PDF page
with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages:
        tables = page.extract_tables()
        # Convert to DataFrame for comparison
```

**Features:**
- Handles multi-page PDFs
- Extracts multiple tables per page
- Auto-detects table headers
- Cleans whitespace and empty cells

### Comparison Logic

1. **Match by Position:**
   - Page 1, Table 1 in source → Page 1, Table 1 in target
   - Page 2, Table 1 in source → Page 2, Table 1 in target

2. **Column Matching:**
   - Identifies common columns
   - Flags missing columns (in source, not in target)
   - Flags extra columns (in target, not in source)

3. **Row Comparison:**
   - Compares rows positionally (row 1 vs row 1)
   - Only compares values in common columns
   - Highlights differences

### Data Cleaning

```python
# Clean headers
headers = [str(h).strip() if h else f'Column_{i}' for i, h in enumerate(headers)]

# Clean cell values
df = df.applymap(lambda x: str(x).strip() if x else '')
```

---

## ⚙️ Advanced Usage

### Check PDF Contents First

```bash
python validate_pdf_reports.py "report.pdf" "report.pdf" "test"
```

This self-comparison shows:
- How many pages
- How many tables per page
- Table structure and columns

### Validate Specific Pages (Future Enhancement)

Currently validates all pages. For large PDFs, extract specific pages first:

```bash
# Use a PDF tool to extract pages 1-5
# Then validate the extracted PDF
```

---

## 🐛 Troubleshooting

### Error: No tables found in PDF

**Cause:** PDF doesn't contain structured tables, or tables aren't recognized

**Solutions:**
1. Check if PDF contains actual tables (not just text)
2. Try a different PDF tool (Adobe Acrobat) to verify tables
3. PDF may be image-based (scanned) - needs OCR first

### Error: ModuleNotFoundError: No module named 'pdfplumber'

**Solution:**
```bash
pip install pdfplumber
```

### Error: Comparison shows all differences

**Causes:**
- Tables have different structures
- Column names differ
- Data formatted differently (spaces, case)

**Solution:** Check detail sheets to see exact differences

### Warning: Missing columns

**Meaning:** Target PDF missing columns present in source

**Action:** Check if:
- Tables aligned correctly (same page/position)
- Column headers match
- This is expected (intentional column removal)

---

## 📈 Performance

### Processing Time

| PDF Size | Pages | Tables | Time |
|----------|-------|--------|------|
| Small | 1-5 | 1-5 | 5-10 sec |
| Medium | 5-20 | 10-30 | 20-40 sec |
| Large | 20-50 | 50+ | 1-2 min |

### Memory Usage

- Small PDFs: 50-100 MB
- Large PDFs: 200-500 MB

### Tips for Large PDFs

1. Split into smaller PDFs by page range
2. Validate in batches
3. Close other applications to free memory

---

## 🎨 Report Customization

### Color Scheme

- 🔵 **Blue (4472C4):** Headers
- 🟢 **Green (90EE90):** Success, matches
- 🟡 **Yellow (FFFF00):** Data differences
- 🔴 **Red (FFB6C1):** Failures, missing columns

### Sheet Naming

- `OVERVIEW` - Summary of all tables
- `Page1_Table1` - First table on page 1
- `Page2_Table1` - First table on page 2
- etc.

**Note:** Excel limit is 31 characters for sheet names

---

## 📝 Examples

### Example 1: Single Report

**Scenario:** Compare one BOBJ report with one PBI report

```bash
cd C:\MyProjects\DataValidationUX\backend

python validate_pdf_reports.py ^
  "C:\Reports\BOBJ_Sales_Report_Q1.pdf" ^
  "C:\Reports\PBI_Sales_Report_Q1.pdf" ^
  "Sales_Q1_Validation"
```

**Output:**
- `Sales_Q1_Validation_PDF_Validation_20260729_143022.xlsx`

---

### Example 2: Batch Validation

**Scenario:** Validate all reports in a folder

**Folder Structure:**
```
C:\Reports\Q1\
├── BOBJ_Sales_Report.pdf
├── PBI_Sales_Report.pdf
├── BOBJ_Inventory_Report.pdf
├── PBI_Inventory_Report.pdf
└── BOBJ_Financial_Report.pdf
└── PBI_Financial_Report.pdf
```

**Command:**
```bash
python batch_validate_pdf_folder.py "C:\Reports\Q1"
```

**Output:**
- `Sales_Report_PDF_Validation_20260729_143022.xlsx`
- `Inventory_Report_PDF_Validation_20260729_143045.xlsx`
- `Financial_Report_PDF_Validation_20260729_143110.xlsx`
- `PDF_Validation_Index_20260729_143110.xlsx` (summary)

---

### Example 3: Custom Patterns

**Scenario:** PDFs named `Report_Source_*.pdf` and `Report_Target_*.pdf`

```bash
python batch_validate_pdf_folder.py "C:\Reports" --pattern "Source,Target"
```

**Matches:**
- `Report_Source_Sales.pdf` → `Report_Target_Sales.pdf`
- `Report_Source_Inventory.pdf` → `Report_Target_Inventory.pdf`

---

## 🔗 Integration with Excel Validation

### Use Both Excel and PDF Validation

**Scenario:** Some reports are Excel, some are PDF

**Solution 1: Separate Runs**
```bash
# Validate Excel files
python batch_validate_folder.py "C:\Reports\Excel"

# Validate PDF files
python batch_validate_pdf_folder.py "C:\Reports\PDF"
```

**Solution 2: Mixed Folder**
```bash
# Excel files with .xlsx
python batch_validate_folder.py "C:\Reports"

# PDF files with .pdf
python batch_validate_pdf_folder.py "C:\Reports"
```

Both generate separate reports - no conflict.

---

## 📋 Command Reference

### Single PDF Validation

```bash
python validate_pdf_reports.py <source.pdf> <target.pdf> <output_name>
```

**Parameters:**
- `source.pdf` - Path to source PDF file
- `target.pdf` - Path to target PDF file
- `output_name` - Name for output report (no extension)

**Output:**
- `{output_name}_PDF_Validation_{timestamp}.xlsx`

---

### Batch PDF Validation

```bash
python batch_validate_pdf_folder.py <folder_path> [--pattern "src,tgt"]
```

**Parameters:**
- `folder_path` - Folder containing PDF files
- `--pattern` (optional) - Custom source/target patterns

**Output:**
- Multiple validation reports
- One index report

---

## 🎯 Best Practices

### 1. Naming Convention

**Recommended:**
- Source: `BOBJ_ReportName.pdf`
- Target: `PBI_ReportName.pdf`

**Avoid:**
- Random names: `report1.pdf`, `report2.pdf`
- Same prefix: `Report_v1.pdf`, `Report_v2.pdf`

### 2. Folder Organization

```
Reports/
├── Source/
│   ├── BOBJ_Report1.pdf
│   └── BOBJ_Report2.pdf
└── Target/
    ├── PBI_Report1.pdf
    └── PBI_Report2.pdf
```

Or:

```
Reports/
├── BOBJ_Report1.pdf
├── PBI_Report1.pdf
├── BOBJ_Report2.pdf
└── PBI_Report2.pdf
```

### 3. Pre-Validation Checks

Before running batch validation:

```bash
# List PDF files
dir "C:\Reports\*.pdf"

# Check file sizes (large files take longer)
dir "C:\Reports\*.pdf" /o:s
```

### 4. Review Process

1. Run validation
2. Open index report first (quick overview)
3. Review failed validations
4. Open detailed reports for differences
5. Share reports with stakeholders

---

## 🆚 PDF vs Excel Validation

### When to Use PDF Validation

✅ Reports generated as PDF only  
✅ Published reports in PDF format  
✅ Read-only report snapshots  
✅ Reports with formatted layouts  

### When to Use Excel Validation

✅ Source data in Excel format  
✅ Reports with formulas/calculations  
✅ Data requiring cell-level analysis  
✅ Reports with multiple tabs/sheets  

### Can Use Both

If you have both formats:
1. Validate Excel source files with Excel validation
2. Validate PDF published reports with PDF validation
3. Compare results for consistency

---

## 📞 Support & Documentation

**Main Documentation:**
- `PROJECT_STATUS.md` - Complete project status
- `PDF_VALIDATION_GUIDE.md` - This file
- `BATCH_VALIDATION_GUIDE.txt` - Excel validation guide

**Scripts Location:**
```
C:\MyProjects\DataValidationUX\backend\
├── validate_pdf_reports.py       # Single PDF validation
├── batch_validate_pdf_folder.py  # Batch PDF validation
├── validate_row_by_row_smart.py  # Excel validation
└── batch_validate_folder.py      # Batch Excel validation
```

**All Reports Location:**
```
C:\MyProjects\DataValidationUX\backend\
```

---

## ✅ Checklist for PDF Validation

- [ ] pdfplumber installed (`pip install pdfplumber`)
- [ ] Source PDFs in correct location
- [ ] Target PDFs in correct location
- [ ] PDFs follow naming convention (BOBJ_, PBI_)
- [ ] Sufficient disk space for reports
- [ ] Reviewed example command
- [ ] Ready to run validation!

---

## 🚀 Quick Commands Copy-Paste

**Install Dependencies:**
```bash
cd C:\MyProjects\DataValidationUX\backend
pip install pdfplumber
```

**Single PDF Validation:**
```bash
python validate_pdf_reports.py "source.pdf" "target.pdf" "output_name"
```

**Batch PDF Validation:**
```bash
python batch_validate_pdf_folder.py "C:\Users\Siva.Gottumukkala\Downloads\Reports"
```

**Open Reports Folder:**
```bash
explorer C:\MyProjects\DataValidationUX\backend
```

---

**Ready to validate PDFs! 🎯**
