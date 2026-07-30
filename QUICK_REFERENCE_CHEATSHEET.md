# 🚀 Quick Reference Cheatsheet

**Copy-paste ready code snippets for all reusable functions and components**

---

## 📋 Table of Contents

- [Backend Reusables](#backend-reusables)
  - [ValidationService](#validationservice)
  - [CLIIntegration](#cliintegration)
  - [ValidationOrchestrator](#validationorchestrator)
  - [ColumnCaseValidator](#columncasevalidator)
  - [RowMatcher](#rowmatcher)
  - [RowHasher](#rowhasher)
- [Frontend Reusables](#frontend-reusables)
  - [validationApi](#validationapi)
  - [FileUploadZone](#fileuploadzone)
  - [ValidationProgress](#validationprogress)
  - [ValidationResults](#validationresults)
  - [AppLayout](#applayout)
- [Common Patterns](#common-patterns)
- [API Endpoints](#api-endpoints)

---

## 🔧 Backend Reusables

### ValidationService

**Purpose:** Manage validation job lifecycle (create, process, complete)

#### Create Excel Single Validation Job

```python
from app.services.validation_service import ValidationService

service = ValidationService()

# Start validation
await service.validate_excel_single(
    job_id='abc-123',
    source_path='/path/to/source.xlsx',
    target_path='/path/to/target.xlsx',
    output_name='My_Report',
    key_column='Employee_ID',  # Optional
    validation_type='excel-single',
    metadata={
        'category': 'Finance',
        'dev_cycle': 'Sprint 24',
        'developer': 'John Doe',
        'qa': 'Jane Smith',
        'business_user': 'Bob Johnson'
    }
)
```

#### Get Job Status

```python
# Check if job is done
status = await service.get_job_status('abc-123')

print(status.status)    # 'queued', 'processing', 'completed', 'failed'
print(status.progress)  # 0-100
print(status.message)   # Status message
```

#### Get Job Results

```python
# Get validation results
result = await service.get_job_result('abc-123')

print(result.status)                    # 'completed'
print(result.results['match_percentage'])  # 95.5
print(result.results['identical_rows'])    # 955
print(result.results['different_rows'])    # 45
```

#### Get Statistics

```python
# Dashboard statistics
stats = await service.get_statistics()

print(stats['daily']['jobs'])      # Today's job count
print(stats['weekly']['jobs'])     # This week's job count
print(stats['monthly']['jobs'])    # This month's job count
print(stats['by_type']['excel-single'])  # Excel single count
```

---

### CLIIntegration

**Purpose:** Bridge between API and Python validation scripts

#### Run Excel Validation

```python
from app.services.cli_integration import CLIIntegration

cli = CLIIntegration()

# Run validation
result = cli.run_excel_single_validation(
    source_path='source.xlsx',
    target_path='target.xlsx',
    output_name='My_Report',
    key_column='ID',  # Optional
    metadata={
        'category': 'Finance',
        'developer': 'John'
    }
)

if result['success']:
    print(f"Report: {result['report_path']}")
    print(f"Match %: {result['results']['match_percentage']}")
else:
    print(f"Error: {result['error']}")
```

#### Run CSV Validation

```python
# Same interface for CSV
result = cli.run_csv_single_validation(
    source_path='source.csv',
    target_path='target.csv',
    output_name='CSV_Report',
    key_column='Employee_ID',
    metadata={'category': 'HR'}
)
```

#### Run Batch Validation

```python
# Batch validation
result = cli.run_excel_batch_validation(
    folder_path='/path/to/files',
    pattern='BOBJ,PBI',  # Pairing pattern
    working_dir='/path/to/workdir'
)

print(f"Pairs detected: {result['pairs_count']}")
print(f"Reports: {result['batch_results']}")
```

---

### ValidationOrchestrator

**Purpose:** Coordinate column and row validation

#### Validate DataFrames

```python
from app.validators.validation_orchestrator import ValidationOrchestrator
import pandas as pd

orchestrator = ValidationOrchestrator()

# Load data
source_df = pd.read_excel('source.xlsx')
target_df = pd.read_excel('target.xlsx')

# Run validation
result = orchestrator.validate(
    source=source_df,
    target=target_df,
    key_columns=['Employee_ID']  # Optional
)

# Check results
print(result['status'])  # 'PASS', 'WARNING', or 'FAIL'
print(result['column_validation'])  # Column analysis
print(result['row_validation'])     # Row comparison
print(result['summary'])            # Summary stats
```

#### Validate Text Files

```python
# For text file comparison
result = orchestrator.validate_files(
    source_file='source.txt',
    target_file='target.txt',
    diff_level='line'  # 'line', 'word', or 'character'
)

print(result['status'])          # 'PASS' or 'FAIL'
print(result['text_validation'])  # Diff results
```

---

### ColumnCaseValidator

**Purpose:** Smart column name matching (handles case/space differences)

#### Basic Usage

```python
from app.validators.column_case_validator import ColumnCaseValidator

validator = ColumnCaseValidator(case_sensitive=True)

source_cols = ['Employee_ID', 'First Name', 'BOL No']
target_cols = ['Employee_ID', 'first name', 'Bol No']

result = validator.validate(source_cols, target_cols)

# Check matches
print(result['exact_matches'])     # ['Employee_ID']
print(result['case_mismatches'])   # [('First Name', 'first name'), ...]
print(result['missing_columns'])   # []
print(result['extra_columns'])     # []
print(result['match_status'])      # 'WARNING' (case differences)
```

#### Get Column Mapping

```python
# Get mapping for renaming
mapping = result.get('column_mapping', {})
# {'first name': 'First Name', 'Bol No': 'BOL No'}

# Use to align DataFrames
target_aligned = target_df.rename(columns=mapping)
```

#### Check if Columns Match

```python
# Quick check
if result['match_status'] == 'EXACT':
    print("Perfect match!")
elif result['match_status'] == 'WARNING':
    print("Minor differences (case/space)")
else:
    print("Columns missing!")
```

---

### RowMatcher

**Purpose:** Compare rows between DataFrames

#### Match Rows by Position

```python
from app.validators.row_matcher import RowMatcher

matcher = RowMatcher()

result = matcher.match_rows(
    source_df=source_df,
    target_df=target_df,
    key_columns=None  # Compare by position
)

print(result['matching_rows'])      # 950
print(result['different_rows'])     # 50
print(result['missing_in_target'])  # 5
print(result['extra_in_target'])    # 3
```

#### Match Rows by Key Column

```python
# Match by Employee_ID
result = matcher.match_rows(
    source_df=source_df,
    target_df=target_df,
    key_columns=['Employee_ID']
)

# Get specific differences
for diff in result['differences'][:10]:  # First 10
    print(f"Row {diff['row']}, Col {diff['column']}")
    print(f"  Source: {diff['source_value']}")
    print(f"  Target: {diff['target_value']}")
```

#### Match with Multiple Key Columns

```python
# Composite key
result = matcher.match_rows(
    source_df=source_df,
    target_df=target_df,
    key_columns=['Department', 'Employee_ID']
)
```

---

### RowHasher

**Purpose:** Fast row comparison using hashing

#### Hash a Row

```python
from app.utils.row_hasher import RowHasher

hasher = RowHasher()

# Hash a row
row_values = ['John', 'Doe', 30, 'Engineering']
hash1 = hasher.hash_row(row_values)

# Hash another row
row_values2 = ['john', 'doe', 30, 'engineering']
hash2 = hasher.hash_row(row_values2)

# Hashes are case-insensitive
print(hash1 == hash2)  # True
```

#### Hash DataFrame Rows

```python
# Hash all rows in DataFrame
hashes = []
for idx, row in df.iterrows():
    hash_val = hasher.hash_row(row.tolist())
    hashes.append(hash_val)

# Quick identical row check
from collections import Counter
hash_counts = Counter(hashes)
duplicates = [h for h, count in hash_counts.items() if count > 1]
print(f"Duplicate rows: {len(duplicates)}")
```

#### Compare Two DataFrames

```python
# Hash both DataFrames
source_hashes = {hasher.hash_row(row.tolist()): idx 
                 for idx, row in source_df.iterrows()}
target_hashes = {hasher.hash_row(row.tolist()): idx 
                 for idx, row in target_df.iterrows()}

# Find identical rows (by hash)
identical = set(source_hashes.keys()) & set(target_hashes.keys())
print(f"Identical rows: {len(identical)}")

# Find rows only in source
only_in_source = set(source_hashes.keys()) - set(target_hashes.keys())
print(f"Only in source: {len(only_in_source)}")
```

---

## ⚛️ Frontend Reusables

### validationApi

**Purpose:** All API calls centralized in one place

#### Validate Excel Single

```typescript
import { validationApi } from '@/api/validation'

// Validate single Excel pair
const response = await validationApi.validateExcelSingle(
  sourceFile,      // File object
  targetFile,      // File object
  'My_Report',     // Output name
  'Employee_ID',   // Key column (optional)
  {                // Metadata (optional)
    category: 'Finance',
    devCycle: 'Sprint 24',
    developer: 'John Doe',
    qa: 'Jane Smith',
    businessUser: 'Bob Johnson'
  }
)

console.log(response.job_id)  // "abc-123-def-456"
```

#### Validate CSV Single

```typescript
// Same interface for CSV
const response = await validationApi.validateCsvSingle(
  sourceFile,
  targetFile,
  'CSV_Report',
  'ID',
  { category: 'HR', developer: 'Alice' }
)
```

#### Validate Excel Batch

```typescript
// Batch validation
const files = [file1, file2, file3, file4]  // File objects

const response = await validationApi.validateExcelBatch(
  files,
  'BOBJ,PBI'  // Pairing pattern
)
```

#### Get Job Status

```typescript
// Poll for status
const status = await validationApi.getJobStatus(jobId)

console.log(status.status)    // 'queued', 'processing', 'completed'
console.log(status.progress)  // 0-100
console.log(status.message)   // Status message
```

#### Get Job Result

```typescript
// Get results when complete
const result = await validationApi.getJobResult(jobId)

console.log(result.results.match_percentage)  // 95.5
console.log(result.results.identical_rows)    // 955
console.log(result.results.different_rows)    // 45
```

#### Download Report

```typescript
import { saveAs } from 'file-saver'

// Download main report
const blob = await validationApi.downloadReport(jobId)
saveAs(blob, 'My_Report.xlsx')

// Download specific batch report
const batchBlob = await validationApi.downloadBatchReport(
  jobId,
  'Report_Pair_1.xlsx'
)
saveAs(batchBlob, 'Report_Pair_1.xlsx')
```

#### Get Statistics

```typescript
// Dashboard statistics
const stats = await validationApi.getStatistics()

console.log(stats.daily.jobs)       // Today's jobs
console.log(stats.weekly.jobs)      // This week
console.log(stats.monthly.jobs)     // This month
console.log(stats.by_type['excel-single'])  // Excel count
```

#### Get Job History

```typescript
// Get recent jobs
const jobs = await validationApi.getJobHistory(50)  // Last 50 jobs

jobs.forEach(job => {
  console.log(job.job_id)
  console.log(job.status)
  console.log(job.match_percentage)
  console.log(job.created_at)
})
```

---

### FileUploadZone

**Purpose:** Drag & drop file upload component

#### Basic Usage

```tsx
import FileUploadZone from '@/components/file/FileUploadZone'

function MyPage() {
  const [file, setFile] = useState<File | null>(null)

  return (
    <FileUploadZone
      accept=".xlsx,.xls"
      multiple={false}
      onFileChange={(files) => setFile(files[0])}
      label="Source File (BOBJ)"
      file={file}
    />
  )
}
```

#### Multiple Files

```tsx
const [files, setFiles] = useState<File[]>([])

<FileUploadZone
  accept=".xlsx,.xls"
  multiple={true}
  onFileChange={setFiles}
  label="Upload Multiple Files"
  files={files}
/>
```

#### CSV Files

```tsx
<FileUploadZone
  accept=".csv"
  multiple={false}
  onFileChange={(files) => setCsvFile(files[0])}
  label="CSV File"
  file={csvFile}
/>
```

#### PDF Files

```tsx
<FileUploadZone
  accept=".pdf"
  multiple={false}
  onFileChange={(files) => setPdfFile(files[0])}
  label="PDF Document"
  file={pdfFile}
/>
```

#### Custom Styling

```tsx
<FileUploadZone
  accept=".xlsx"
  multiple={false}
  onFileChange={setFile}
  label="Upload Excel"
  file={file}
  sx={{ minHeight: 200, border: '2px dashed blue' }}
/>
```

---

### ValidationProgress

**Purpose:** Real-time progress bar with auto-polling

#### Basic Usage

```tsx
import ValidationProgress from '@/components/validation/ValidationProgress'

function MyPage() {
  const [jobId, setJobId] = useState<string | null>(null)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<string>('')

  return (
    <>
      {jobId && !result && !error && (
        <ValidationProgress
          jobId={jobId}
          onComplete={(result) => {
            setResult(result)
            console.log('Validation complete!')
          }}
          onError={(error) => {
            setError(error)
            console.log('Validation failed:', error)
          }}
        />
      )}
    </>
  )
}
```

#### Custom Polling Interval

```tsx
// Default is 2000ms (2 seconds)
<ValidationProgress
  jobId={jobId}
  onComplete={handleComplete}
  onError={handleError}
  pollInterval={1000}  // Poll every 1 second
/>
```

#### With Loading State

```tsx
const [isValidating, setIsValidating] = useState(false)

// Start validation
const handleStart = async () => {
  setIsValidating(true)
  const response = await validationApi.validateExcelSingle(...)
  setJobId(response.job_id)
}

// On complete
const handleComplete = (result: any) => {
  setIsValidating(false)
  setResult(result)
}

return (
  <>
    <Button onClick={handleStart} disabled={isValidating}>
      Start Validation
    </Button>
    
    {isValidating && (
      <ValidationProgress
        jobId={jobId}
        onComplete={handleComplete}
        onError={(err) => {
          setIsValidating(false)
          setError(err)
        }}
      />
    )}
  </>
)
```

---

### ValidationResults

**Purpose:** Display validation results with metrics

#### Basic Usage

```tsx
import ValidationResults from '@/components/validation/ValidationResults'

function MyPage() {
  const [result, setResult] = useState<any>(null)

  return (
    <>
      {result && (
        <ValidationResults
          result={result}
          onDownload={handleDownloadReport}
        />
      )}
    </>
  )
}
```

#### With Download Handler

```tsx
const handleDownloadReport = async () => {
  try {
    const blob = await validationApi.downloadReport(jobId!)
    saveAs(blob, `${outputName}.xlsx`)
  } catch (error) {
    console.error('Download failed:', error)
  }
}

<ValidationResults
  result={result}
  onDownload={handleDownloadReport}
/>
```

#### Access Result Data

```tsx
// result object structure
{
  status: 'completed',
  results: {
    match_percentage: 95.5,
    sheets_validated: 1,
    total_rows: 1000,
    identical_rows: 955,
    different_rows: 45,
    missing_columns: 0,
    extra_columns: 0,
    sheet_results: [
      {
        sheet_name: 'Sheet1',
        match_percentage: 95.5,
        identical_rows: 955,
        different_rows: 45
      }
    ],
    columns_with_differences: ['Amount', 'Status']
  },
  report_filename: 'My_Report_20260730.xlsx',
  metadata: {
    category: 'Finance',
    developer: 'John'
  }
}
```

---

### AppLayout

**Purpose:** Consistent sidebar layout for all pages

#### Basic Usage

```tsx
import AppLayout from '@/components/layout/AppLayout'

function App() {
  return (
    <AppLayout>
      {/* Your page content here */}
      <Dashboard />
    </AppLayout>
  )
}
```

#### With Routing

```tsx
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'

function App() {
  return (
    <Router>
      <AppLayout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/history" element={<ValidationHistory />} />
          <Route path="/excel-single" element={<ExcelSingleValidation />} />
        </Routes>
      </AppLayout>
    </Router>
  )
}
```

#### Navigation Structure

```typescript
// Sidebar menu is defined in AppLayout
const navigationItems = [
  {
    title: 'Dashboard',
    icon: <DashboardIcon />,
    path: '/'
  },
  {
    title: 'Excel',
    icon: <DescriptionIcon />,
    children: [
      { title: 'Single', path: '/excel-single' },
      { title: 'Batch', path: '/excel-batch' }
    ]
  },
  // ... more items
]
```

---

## 🎨 Common Patterns

### Pattern 1: Complete Validation Flow

```tsx
function ExcelSingleValidation() {
  // State
  const [sourceFile, setSourceFile] = useState<File | null>(null)
  const [targetFile, setTargetFile] = useState<File | null>(null)
  const [outputName, setOutputName] = useState('')
  const [keyColumn, setKeyColumn] = useState('')
  const [metadata, setMetadata] = useState({
    category: '',
    devCycle: '',
    developer: ''
  })
  const [isValidating, setIsValidating] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState('')

  // Handler: Start Validation
  const handleStartValidation = async () => {
    if (!sourceFile || !targetFile) return
    
    setIsValidating(true)
    setError('')
    
    try {
      const response = await validationApi.validateExcelSingle(
        sourceFile,
        targetFile,
        outputName,
        keyColumn,
        metadata
      )
      setJobId(response.job_id)
    } catch (err: any) {
      setError(err.message)
      setIsValidating(false)
    }
  }

  // Handler: Complete
  const handleComplete = (result: any) => {
    setResult(result)
    setIsValidating(false)
  }

  // Handler: Error
  const handleError = (error: string) => {
    setError(error)
    setIsValidating(false)
  }

  // Handler: Download
  const handleDownload = async () => {
    const blob = await validationApi.downloadReport(jobId!)
    saveAs(blob, `${outputName}.xlsx`)
  }

  return (
    <Container>
      {/* File Upload */}
      <FileUploadZone
        accept=".xlsx,.xls"
        multiple={false}
        onFileChange={(files) => setSourceFile(files[0])}
        label="Source File"
        file={sourceFile}
      />
      
      <FileUploadZone
        accept=".xlsx,.xls"
        multiple={false}
        onFileChange={(files) => setTargetFile(files[0])}
        label="Target File"
        file={targetFile}
      />

      {/* Configuration */}
      <TextField
        label="Report Name"
        value={outputName}
        onChange={(e) => setOutputName(e.target.value)}
        fullWidth
      />

      <TextField
        label="Key Column (Optional)"
        value={keyColumn}
        onChange={(e) => setKeyColumn(e.target.value)}
        fullWidth
      />

      {/* Metadata */}
      <TextField
        label="Category"
        value={metadata.category}
        onChange={(e) => setMetadata({...metadata, category: e.target.value})}
        fullWidth
      />

      {/* Start Button */}
      <Button
        variant="contained"
        onClick={handleStartValidation}
        disabled={!sourceFile || !targetFile || !outputName || isValidating}
      >
        Start Validation
      </Button>

      {/* Progress */}
      {isValidating && (
        <ValidationProgress
          jobId={jobId}
          onComplete={handleComplete}
          onError={handleError}
        />
      )}

      {/* Results */}
      {result && (
        <ValidationResults
          result={result}
          onDownload={handleDownload}
        />
      )}

      {/* Error */}
      {error && (
        <Alert severity="error">{error}</Alert>
      )}
    </Container>
  )
}
```

---

### Pattern 2: Backend Validation Job

```python
from app.services.validation_service import ValidationService
from app.services.cli_integration import CLIIntegration
import uuid

async def create_validation_job(source_path, target_path, output_name):
    # Initialize service
    service = ValidationService()
    cli = CLIIntegration()
    
    # Generate job ID
    job_id = str(uuid.uuid4())
    
    # Create job
    await service.validate_excel_single(
        job_id=job_id,
        source_path=source_path,
        target_path=target_path,
        output_name=output_name,
        key_column=None,
        metadata={'category': 'Test'}
    )
    
    # Wait for completion (or poll in production)
    while True:
        status = await service.get_job_status(job_id)
        if status.status == 'completed':
            break
        elif status.status == 'failed':
            raise Exception(status.message)
        await asyncio.sleep(2)
    
    # Get results
    result = await service.get_job_result(job_id)
    return result
```

---

### Pattern 3: Custom Validator

```python
from app.validators.validation_orchestrator import ValidationOrchestrator
import pandas as pd

def validate_custom(source_file, target_file):
    """Custom validation with specific requirements"""
    
    # Load data
    source_df = pd.read_excel(source_file)
    target_df = pd.read_excel(target_file)
    
    # Custom preprocessing
    source_df = source_df[source_df['Status'] == 'Active']
    target_df = target_df[target_df['Status'] == 'Active']
    
    # Validate
    orchestrator = ValidationOrchestrator()
    result = orchestrator.validate(
        source=source_df,
        target=target_df,
        key_columns=['ID']
    )
    
    # Custom post-processing
    if result['status'] == 'FAIL':
        # Send alert
        send_alert(f"Validation failed: {result['summary']}")
    
    return result
```

---

### Pattern 4: Batch Processing

```python
from pathlib import Path

async def process_folder(folder_path, pattern='BOBJ,PBI'):
    """Process all file pairs in a folder"""
    
    service = ValidationService()
    job_id = str(uuid.uuid4())
    
    # Start batch validation
    await service.validate_excel_batch(
        job_id=job_id,
        folder_path=folder_path,
        pattern=pattern
    )
    
    # Wait for completion
    while True:
        status = await service.get_job_status(job_id)
        if status.status in ['completed', 'failed']:
            break
        await asyncio.sleep(5)
    
    # Get results
    result = await service.get_job_result(job_id)
    
    # Process each pair result
    for pair in result.results.get('batch_results', []):
        if pair['success']:
            print(f"✓ {pair['report_name']}: {pair['results']['match_percentage']}%")
        else:
            print(f"✗ {pair['report_name']}: {pair['error']}")
```

---

## 🌐 API Endpoints

### Quick Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/validate/excel/single` | Start Excel single validation |
| POST | `/api/validate/excel/batch` | Start Excel batch validation |
| POST | `/api/validate/csv/single` | Start CSV single validation |
| POST | `/api/validate/csv/batch` | Start CSV batch validation |
| POST | `/api/validate/pdf/single` | Start PDF validation |
| GET | `/api/jobs/{job_id}/status` | Get job status |
| GET | `/api/jobs/{job_id}/result` | Get job result |
| GET | `/api/jobs/{job_id}/download` | Download report |
| GET | `/api/jobs/{job_id}/download/{name}` | Download batch report |
| GET | `/api/jobs` | Get job history |
| GET | `/api/stats` | Get statistics |
| DELETE | `/api/jobs/{job_id}` | Cancel job |

### cURL Examples

#### Start Validation

```bash
curl -X POST http://localhost:8000/api/validate/excel/single \
  -F "source_file=@source.xlsx" \
  -F "target_file=@target.xlsx" \
  -F "output_name=My_Report" \
  -F "category=Finance" \
  -F "developer=John"
```

#### Get Status

```bash
curl http://localhost:8000/api/jobs/{job_id}/status
```

#### Download Report

```bash
curl http://localhost:8000/api/jobs/{job_id}/download \
  -o report.xlsx
```

---

## 🎯 Pro Tips

### Tip 1: Auto-generate Report Name

```typescript
// Generate timestamp-based report name
const generateReportName = (prefix: string = 'Report') => {
  const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
  return `${prefix}_${timestamp}`
}

const outputName = generateReportName('Finance')
// "Finance_2026-07-30T12-34-56-789Z"
```

### Tip 2: Validate File Before Upload

```typescript
const validateFile = (file: File, maxSize: number = 100 * 1024 * 1024) => {
  // Check size (100MB default)
  if (file.size > maxSize) {
    throw new Error(`File too large. Max size: ${maxSize / 1024 / 1024}MB`)
  }
  
  // Check extension
  const ext = file.name.split('.').pop()?.toLowerCase()
  if (!['xlsx', 'xls'].includes(ext || '')) {
    throw new Error('Invalid file type. Only .xlsx and .xls allowed')
  }
  
  return true
}
```

### Tip 3: Retry Failed Jobs

```typescript
const retryValidation = async (jobId: string, maxRetries: number = 3) => {
  for (let i = 0; i < maxRetries; i++) {
    try {
      const result = await validationApi.getJobResult(jobId)
      return result
    } catch (error) {
      if (i === maxRetries - 1) throw error
      await new Promise(resolve => setTimeout(resolve, 2000 * (i + 1)))
    }
  }
}
```

### Tip 4: Batch Download Reports

```typescript
const downloadAllReports = async (batchResult: any, jobId: string) => {
  const reports = batchResult.results.batch_results
  
  for (const report of reports) {
    if (report.success) {
      const blob = await validationApi.downloadBatchReport(
        jobId,
        report.report_name
      )
      saveAs(blob, `${report.report_name}.xlsx`)
      
      // Wait 500ms between downloads
      await new Promise(resolve => setTimeout(resolve, 500))
    }
  }
}
```

### Tip 5: Custom Error Handler

```typescript
const handleValidationError = (error: any) => {
  if (error.response?.status === 413) {
    return 'Files too large. Try with smaller files.'
  } else if (error.response?.status === 400) {
    return error.response.data.detail || 'Invalid request'
  } else if (error.response?.status === 500) {
    return 'Server error. Please try again.'
  } else if (error.code === 'ECONNABORTED') {
    return 'Request timeout. Server may be busy.'
  } else {
    return error.message || 'Unknown error occurred'
  }
}
```

---

## 📚 Related Files

- **Backend Services**: `backend/app/services/`
- **Backend Validators**: `backend/app/validators/`
- **Frontend API**: `frontend/src/api/validation.ts`
- **Frontend Components**: `frontend/src/components/`
- **Validation Script**: `backend/validate_row_by_row_smart.py`

---

## 🔗 Additional Resources

- **PROJECT_ARCHITECTURE_GUIDE.md** - Full architecture explanation
- **VALIDATION_IMPLEMENTATION_EXPLAINED.md** - How validation works
- **COMPLETE_FEATURE_SUMMARY.md** - All features list
- **USER_GUIDE.md** - End-user documentation

---

**Happy Coding! 🚀**
