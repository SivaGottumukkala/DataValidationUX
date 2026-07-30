# 🏗️ Project Architecture & Implementation Guide

**Data Validation UX - Complete Technical Overview**

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture Pattern](#architecture-pattern)
3. [Backend Structure](#backend-structure)
4. [Frontend Structure](#frontend-structure)
5. [Reusable Components & Functions](#reusable-components--functions)
6. [Data Flow](#data-flow)
7. [Key Design Decisions](#key-design-decisions)

---

## 🎯 Project Overview

### What This Application Does

**Data Validation UX** is a web-based platform that compares two files (Excel, CSV, or PDF) and generates detailed reports highlighting differences.

**Core Features:**
- Single file pair validation (Excel, CSV, PDF)
- Batch validation (multiple file pairs at once)
- Smart column matching (handles case/space differences)
- Metadata tracking (Category, Developer, Dev Cycle, QA, Business User)
- Real-time progress tracking
- Dashboard with metrics and history
- Professional Excel reports with color-coded differences

**Tech Stack:**
- **Backend**: Python 3.8+, FastAPI, Pandas, OpenPyXL
- **Frontend**: React 18, TypeScript, Material-UI (MUI), Vite
- **Communication**: REST API + polling for progress

---

## 🏛️ Architecture Pattern

### Pattern: **3-Layer Architecture**

```
┌─────────────────────────────────────────────┐
│           FRONTEND (React + TS)             │
│  ┌─────────────────────────────────────┐   │
│  │  Pages (UI Components)              │   │
│  │  ↓                                   │   │
│  │  API Layer (validationApi)          │   │
│  │  ↓                                   │   │
│  │  HTTP Client (Axios)                │   │
│  └─────────────────────────────────────┘   │
└────────────────┬────────────────────────────┘
                 │ REST API
                 │ (JSON/FormData)
┌────────────────▼────────────────────────────┐
│           BACKEND (FastAPI)                 │
│  ┌─────────────────────────────────────┐   │
│  │  API Routes (validation_routes.py)  │   │
│  │  ↓                                   │   │
│  │  Service Layer (ValidationService)  │   │
│  │  ↓                                   │   │
│  │  CLI Integration (Python Scripts)   │   │
│  │  ↓                                   │   │
│  │  Validators & Utilities             │   │
│  └─────────────────────────────────────┘   │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│           DATA LAYER                        │
│  • jobs_data/         (Job records JSON)    │
│  • temp_uploads/      (Uploaded files)      │
│  • Generated reports  (Excel files)         │
└─────────────────────────────────────────────┘
```

### Why This Architecture?

✅ **Separation of Concerns**: Each layer has a single responsibility  
✅ **Reusability**: Services and validators can be used independently  
✅ **Testability**: Each layer can be tested in isolation  
✅ **Scalability**: Easy to add new validation types  
✅ **Maintainability**: Clear structure, easy to locate code  

---

## 🔧 Backend Structure

### Directory Structure

```
backend/
├── app/
│   ├── main.py                    # FastAPI application entry point
│   ├── api/
│   │   └── validation_routes.py   # API endpoints
│   ├── services/
│   │   ├── validation_service.py  # Business logic
│   │   └── cli_integration.py     # Python script integration
│   ├── validators/
│   │   ├── validation_orchestrator.py  # Main validation coordinator
│   │   ├── row_matcher.py             # Row comparison logic
│   │   └── column_case_validator.py   # Column name validation
│   ├── models/
│   │   └── validation_models.py   # Pydantic models (API contracts)
│   ├── utils/
│   │   ├── row_hasher.py          # Row hashing for comparison
│   │   └── text_file_processor.py # Text file comparison
│   ├── core/
│   │   └── config.py              # Configuration settings
│   └── db/
│       └── connectors/            # Database connectors (future)
├── requirements.txt               # Python dependencies
├── validate_row_by_row_smart.py   # CLI script for validation
└── tests/                         # Unit tests
```

### Key Backend Components

#### 1. **main.py** - Application Entry Point

```python
# Creates FastAPI app with:
# - CORS middleware for frontend communication
# - Health check endpoint
# - API documentation (Swagger/ReDoc)
# - Static file serving

app = FastAPI(title="Data Validation UX", version="1.0.0")
```

**Purpose**: Bootstrap the application, configure middleware, register routes.

---

#### 2. **validation_routes.py** - API Endpoints

**Endpoints:**

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/validate/excel/single` | Start Excel single validation |
| POST | `/validate/excel/batch` | Start Excel batch validation |
| POST | `/validate/csv/single` | Start CSV single validation |
| POST | `/validate/csv/batch` | Start CSV batch validation |
| POST | `/validate/pdf/single` | Start PDF validation |
| GET | `/jobs/{job_id}/status` | Get job progress |
| GET | `/jobs/{job_id}/result` | Get job result |
| GET | `/jobs/{job_id}/download` | Download report |
| GET | `/jobs` | Get job history |
| GET | `/stats` | Get dashboard statistics |

**Example Endpoint:**

```python
@router.post("/validate/excel/single", response_model=FileValidationResponse)
async def validate_excel_single(
    source_file: UploadFile,
    target_file: UploadFile,
    output_name: str = Form(...),
    key_column: Optional[str] = Form(None),
    category: Optional[str] = Form(None),
    dev_cycle: Optional[str] = Form(None),
    developer: Optional[str] = Form(None),
    qa: Optional[str] = Form(None),
    business_user: Optional[str] = Form(None),
    validation_service: ValidationService = Depends(get_validation_service)
):
    # 1. Save uploaded files
    # 2. Create job with unique ID
    # 3. Start async validation
    # 4. Return job ID immediately
```

**Pattern**: Non-blocking async endpoints  
**Why**: Validations can take 30-60 seconds for large files, so we return job ID immediately and let frontend poll for status.

---

#### 3. **validation_service.py** - Business Logic

**Key Methods:**

```python
class ValidationService:
    def __init__(self):
        # Initialize directories
        self.jobs_dir = Path("backend/jobs_data")
        self.upload_dir = Path("backend/temp_uploads")
        self.jobs = {}  # In-memory job storage
        
    async def validate_excel_single(self, job_id, source, target, ...):
        # 1. Create job record
        # 2. Run validation in background (asyncio.create_task)
        # 3. Update job status as validation progresses
        
    def get_job_status(self, job_id):
        # Return current job status (queued/processing/completed/failed)
        
    def get_job_result(self, job_id):
        # Return validation results with metrics
        
    def get_statistics(self):
        # Calculate dashboard metrics (today/weekly/monthly)
```

**Responsibilities:**
- Job lifecycle management (create, update, complete)
- Async task orchestration
- Job persistence (save to JSON files)
- Statistics calculation

**Reusable Pattern**: All validation types use the same service structure:
1. Create job → 2. Save files → 3. Run validation → 4. Update status → 5. Save report

---

#### 4. **validation_orchestrator.py** - Validation Coordinator

**Purpose**: Central hub that coordinates all validation logic.

```python
class ValidationOrchestrator:
    def __init__(self):
        self.row_matcher = RowMatcher()              # Row comparison
        self.column_validator = ColumnCaseValidator()  # Column validation
        self.text_processor = TextFileProcessor()      # Text comparison
        
    def validate(self, source_df, target_df, key_columns=None):
        # Step 1: Validate columns (names, case differences)
        column_result = self.column_validator.validate(...)
        
        # Step 2: Align columns if case mismatches
        if column_result.has_warnings:
            target_aligned = align_columns(target_df, mapping)
            
        # Step 3: Match rows (by position or key column)
        row_result = self.row_matcher.match_rows(...)
        
        # Step 4: Determine overall status (PASS/WARNING/FAIL)
        status = self._determine_status(column_result, row_result)
        
        return {
            "status": status,
            "column_validation": column_result,
            "row_validation": row_result
        }
```

**Why This Design?**
- **Single Responsibility**: Each validator handles one concern
- **Composability**: Easy to add new validators
- **Testability**: Test each validator independently

---

#### 5. **cli_integration.py** - Python Script Bridge

**Purpose**: Runs existing Python CLI scripts (e.g., `validate_row_by_row_smart.py`) from the API.

```python
class CLIIntegration:
    def run_excel_validation(self, source, target, output, key_column):
        # Build command: python validate_row_by_row_smart.py ...
        # Run subprocess
        # Parse output
        # Return results
```

**Why Use This?**
- Leverage existing, battle-tested validation scripts
- No need to rewrite complex logic
- Can still be called from command line

---

#### 6. **Reusable Validators**

##### **ColumnCaseValidator** - Smart Column Matching

```python
class ColumnCaseValidator:
    def validate(self, source_cols, target_cols):
        """
        Compares column names intelligently:
        - Exact matches
        - Case-insensitive matches (BOL No vs bol no)
        - Space/underscore differences (First_Name vs First Name)
        - Truly missing columns
        """
        return {
            "exact_matches": [...],
            "case_mismatches": [...],  # WARNING but still compared
            "missing_columns": [...],  # ERROR
            "extra_columns": [...]     # INFO
        }
```

**Reusable For**: Any validation where column names might differ slightly.

##### **RowMatcher** - Row Comparison Engine

```python
class RowMatcher:
    def match_rows(self, source_df, target_df, key_columns=None):
        """
        Compares rows:
        - By position (row 0 vs row 0) if no key_columns
        - By key column values if provided (Employee_ID)
        - Handles missing/extra rows
        - Identifies differing values
        """
        return {
            "matching_rows": 850,
            "different_rows": 150,
            "missing_in_target": 5,
            "extra_in_target": 3,
            "differences": [
                {"row": 1, "column": "Amount", "source": 100, "target": 150}
            ]
        }
```

**Reusable For**: Any row-by-row comparison (Excel, CSV, Database).

##### **RowHasher** - Fast Row Comparison

```python
class RowHasher:
    def hash_row(self, row_values):
        """
        Creates hash of row values for fast comparison
        - Handles None/NaN
        - Case-insensitive
        - Ignores whitespace
        """
        return "hash_abc123"
```

**Use Case**: Quickly identify identical rows without cell-by-cell comparison.

---

#### 7. **Pydantic Models** - API Contracts

```python
# validation_models.py

class FileValidationResponse(BaseModel):
    job_id: str
    message: str
    status: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str  # queued, processing, completed, failed
    progress: int  # 0-100
    message: str

class JobResultResponse(BaseModel):
    job_id: str
    status: str
    result: dict  # Validation results
    report_path: Optional[str]
    metadata: Optional[dict]
```

**Purpose**: Type-safe API contracts between frontend and backend.  
**Benefit**: Auto-generated API docs, validation, IDE autocomplete.

---

## ⚛️ Frontend Structure

### Directory Structure

```
frontend/
├── src/
│   ├── main.tsx                  # React entry point
│   ├── App.tsx                   # Main app component + routing
│   ├── pages/                    # Page components (one per route)
│   │   ├── Dashboard.tsx
│   │   ├── ValidationHistory.tsx
│   │   ├── ExcelSingleValidation.tsx
│   │   ├── ExcelBatchValidation.tsx
│   │   ├── CsvSingleValidation.tsx
│   │   ├── CsvBatchValidation.tsx
│   │   └── PdfValidation.tsx
│   ├── components/               # Reusable components
│   │   ├── layout/
│   │   │   └── AppLayout.tsx     # Sidebar + header layout
│   │   ├── common/
│   │   │   ├── LoadingSpinner.tsx
│   │   │   └── ErrorDisplay.tsx
│   │   ├── file/
│   │   │   └── FileUploadZone.tsx
│   │   └── validation/
│   │       ├── ValidationProgress.tsx
│   │       ├── ValidationResults.tsx
│   │       └── BatchValidationResults.tsx
│   ├── api/                      # API layer
│   │   ├── client.ts             # Axios instance
│   │   └── validation.ts         # API functions
│   ├── types/
│   │   └── api.ts                # TypeScript types
│   └── theme.ts                  # MUI theme customization
├── package.json
└── vite.config.ts
```

### Key Frontend Components

#### 1. **App.tsx** - Main Application

```tsx
function App() {
  return (
    <Router>
      <AppLayout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="history" element={<ValidationHistory />} />
          <Route path="excel-single" element={<ExcelSingleValidation />} />
          <Route path="excel-batch" element={<ExcelBatchValidation />} />
          <Route path="csv-single" element={<CsvSingleValidation />} />
          <Route path="csv-batch" element={<CsvBatchValidation />} />
          <Route path="pdf-single" element={<PdfValidation />} />
        </Routes>
      </AppLayout>
    </Router>
  )
}
```

**Pattern**: Single Page Application (SPA) with client-side routing.

---

#### 2. **Reusable API Layer** - `validation.ts`

**All API calls centralized in one file:**

```typescript
export const validationApi = {
  // Validate Excel Single
  validateExcelSingle: async (
    sourceFile: File,
    targetFile: File,
    outputName: string,
    keyColumn?: string,
    metadata?: MetadataType
  ): Promise<FileValidationResponse> => {
    const formData = new FormData()
    formData.append('source_file', sourceFile)
    formData.append('target_file', targetFile)
    formData.append('output_name', outputName)
    if (keyColumn) formData.append('key_column', keyColumn)
    // Add metadata fields...
    
    return apiClient.post('/validate/excel/single', formData)
  },
  
  // Get job status (for polling)
  getJobStatus: async (jobId: string) => {
    return apiClient.get(`/jobs/${jobId}/status`)
  },
  
  // Download report
  downloadReport: async (jobId: string): Promise<Blob> => {
    return apiClient.get(`/jobs/${jobId}/download`, { responseType: 'blob' })
  },
  
  // Get statistics for Dashboard
  getStatistics: async () => {
    return apiClient.get('/stats')
  }
}
```

**Reusability**: Every page uses these same functions—no duplicate API logic.

---

#### 3. **Reusable Components**

##### **FileUploadZone** - Drag & Drop Upload

```tsx
// Used in ALL validation pages (Excel, CSV, PDF, single, batch)

<FileUploadZone
  accept=".xlsx,.xls"
  multiple={false}
  onFileChange={(files) => setSourceFile(files[0])}
  label="Source File (BOBJ)"
  file={sourceFile}
/>
```

**Features:**
- Drag & drop or click to upload
- File type validation
- Visual feedback (green checkmark when uploaded)
- Single or multiple file support

**Reusable For**: Any file upload scenario.

---

##### **ValidationProgress** - Real-time Progress Bar

```tsx
<ValidationProgress
  jobId={jobId}
  onComplete={(result) => {
    setValidationResult(result)
    setIsValidating(false)
  }}
  onError={(error) => {
    setError(error)
    setIsValidating(false)
  }}
/>
```

**How It Works:**
1. Component receives `jobId`
2. Starts polling backend every 2 seconds
3. Updates progress bar (0% → 30% → 100%)
4. Calls `onComplete` when done
5. Calls `onError` if failed

**Reusable For**: Any long-running async operation.

---

##### **AppLayout** - Sidebar Navigation

```tsx
// Wraps all pages with consistent sidebar + header

<AppLayout>
  {children}  {/* Page content goes here */}
</AppLayout>
```

**Features:**
- Collapsible sidebar
- Navigation groups (Excel, CSV, PDF, etc.)
- Active route highlighting
- Responsive (mobile-friendly)

---

#### 4. **Page Pattern** - All Validation Pages Follow This

**Structure:**

```tsx
function ExcelSingleValidation() {
  // 1. STATE
  const [sourceFile, setSourceFile] = useState<File | null>(null)
  const [targetFile, setTargetFile] = useState<File | null>(null)
  const [outputName, setOutputName] = useState('')
  const [keyColumn, setKeyColumn] = useState('')
  const [metadata, setMetadata] = useState({...})
  const [isValidating, setIsValidating] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  
  // 2. HANDLERS
  const handleStartValidation = async () => {
    setIsValidating(true)
    setError('')
    
    const response = await validationApi.validateExcelSingle(
      sourceFile!, targetFile!, outputName, keyColumn, metadata
    )
    
    setJobId(response.job_id)
  }
  
  const handleDownloadReport = async () => {
    const blob = await validationApi.downloadReport(jobId!)
    saveAs(blob, `${outputName}.xlsx`)
  }
  
  // 3. RENDER
  return (
    <Container>
      {/* File Upload Section */}
      <FileUploadZone ... />
      <FileUploadZone ... />
      
      {/* Configuration Section */}
      <TextField label="Report Name" value={outputName} onChange={...} />
      <TextField label="Key Column" value={keyColumn} onChange={...} />
      
      {/* Metadata Section */}
      <TextField label="Category" ... />
      <TextField label="Developer" ... />
      
      {/* Action Section */}
      <Button onClick={handleStartValidation}>Start Validation</Button>
      
      {/* Progress Section */}
      {isValidating && <ValidationProgress jobId={jobId} onComplete={...} />}
      
      {/* Results Section */}
      {result && <ValidationResults result={result} onDownload={handleDownloadReport} />}
    </Container>
  )
}
```

**Pattern Benefits:**
- Consistent user experience across all pages
- Easy to add new validation types (copy-paste-modify)
- All business logic in one place
- Clear separation of concerns

---

## 🔄 Data Flow

### Example: Excel Single Validation

```
USER ACTION                    FRONTEND                     BACKEND
────────────────────────────────────────────────────────────────────────

1. Upload files
2. Enter metadata
3. Click "Start"
                          ┌──────────────────────┐
                          │ validationApi.       │
                          │ validateExcelSingle()│
                          └──────┬───────────────┘
                                 │
                                 │ HTTP POST (FormData)
                                 │ /validate/excel/single
                                 │
                          ┌──────▼───────────────┐
                          │ validation_routes.py │
                          │ @router.post(...)    │
                          └──────┬───────────────┘
                                 │
                          ┌──────▼───────────────┐
                          │ ValidationService    │
                          │ .validate_excel_     │
                          │  single()            │
                          └──────┬───────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │ Create job record       │
                    │ job_id = uuid.uuid4()   │
                    │ status = 'queued'       │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ Save files to           │
                    │ temp_uploads/           │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ asyncio.create_task()   │
                    │ Run validation in BG    │
                    └────────────┬────────────┘
                                 │
                    ◄────────────┘
                    Return job_id immediately
                          ┌──────▲───────────────┐
                          │ { job_id: "abc123" } │
                          └──────┬───────────────┘
                                 │
                          ┌──────▼───────────────┐
                          │ ValidationProgress   │
                          │ component            │
                          └──────┬───────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ Poll /jobs/{id}/status  │
                    │ every 2 seconds         │
                    └────────────┬────────────┘
                                 │
                        ┌────────┴────────┐
                        │ status: queued  │
                        │ progress: 0     │
                        └────────┬────────┘
                                 │
                        ┌────────┴────────┐
                        │ status: process │
                        │ progress: 30    │
                        └────────┬────────┘
                                 │
                        ┌────────┴────────┐
                        │ status: complete│
                        │ progress: 100   │
                        └────────┬────────┘
                                 │
                          ┌──────▼───────────────┐
                          │ ValidationProgress   │
                          │ calls onComplete()   │
                          └──────┬───────────────┘
                                 │
                          ┌──────▼───────────────┐
                          │ Show "Download"      │
                          │ button               │
                          └──────────────────────┘

4. Click "Download"
                          ┌──────────────────────┐
                          │ validationApi.       │
                          │ downloadReport()     │
                          └──────┬───────────────┘
                                 │
                                 │ GET /jobs/{id}/download
                                 │ responseType: 'blob'
                                 │
                          ┌──────▼───────────────┐
                          │ Return Excel file    │
                          │ (binary data)        │
                          └──────┬───────────────┘
                                 │
                          ┌──────▼───────────────┐
                          │ saveAs(blob, name)   │
                          │ Browser downloads    │
                          └──────────────────────┘
```

---

## 🎯 Key Design Decisions

### 1. **Async Job Pattern**

**Problem**: Validations take 30-60 seconds for large files.  
**Solution**: Return job ID immediately, let frontend poll for status.

**Why Better Than:**
- ❌ Synchronous wait: Frontend hangs, bad UX
- ❌ WebSockets: Over-engineering for simple use case
- ✅ Polling: Simple, reliable, frontend controls refresh rate

---

### 2. **Metadata in All Validations**

**Problem**: Users need to track "who validated what and why."  
**Solution**: Every validation accepts optional metadata (category, developer, dev_cycle, qa, business_user).

**Stored In:**
- Job records (backend/jobs_data/*.json)
- Displayed in Dashboard and History tables
- Included in Excel reports (OVERVIEW sheet)

**Benefit**: Audit trail, organizational context, searchable.

---

### 3. **Smart Column Matching**

**Problem**: Column names often differ slightly between BOBJ and PBI reports:
- "BOL No" vs "Bol No" (case)
- "First_Name" vs "First Name" (underscore vs space)

**Solution**: ColumnCaseValidator identifies these as **WARNINGS**, not **ERRORS**.

**Logic:**
```python
if source_col.lower().replace('_', ' ') == target_col.lower().replace('_', ' '):
    # These are "matched with warnings"
    # ✓ Still compare row data correctly
    # ⚠️ But warn user about name difference
```

**Displayed As:**
- **Exact Matches**: No issues
- **Matched with WARNINGS**: Minor differences, data IS compared
- **Truly Missing**: Column doesn't exist

---

### 4. **Reusable Component Pattern**

**All pages follow same structure:**
1. File upload section
2. Configuration section (report name, key column)
3. Metadata section (optional)
4. Action button (Start Validation)
5. Progress section (shows during validation)
6. Results section (shows after completion)

**Why**: Developer can create new validation type in 30 minutes by copying existing page.

---

### 5. **Dashboard Statistics**

**Metrics Calculated:**
- Today: Validations with created_at = today
- This Week: Last 7 days
- This Month: Last 30 days
- All Time: Total (filtered by current type filter)

**Filter By Type:**
- Changes ALL metrics dynamically
- Shows only Excel, CSV, PDF, or Database validations

**Tables:**
- Show Category & Developer columns (metadata)
- Searchable by filename
- Paginated (25 per page)
- Expandable sections

---

### 6. **Report Generation**

**Excel Report Structure:**

```
Workbook:
├── OVERVIEW Sheet
│   ├── Summary (total rows, match %, identical vs different)
│   ├── 📋 VALIDATION METADATA (if provided)
│   ├── Column Analysis
│   │   ├── Exact Matches
│   │   ├── Matched with WARNINGS
│   │   ├── Truly Missing
│   │   └── Extra in Target
│   └── 📋 COLUMNS WITH DIFFERENCES (new feature!)
│
├── Comparison Sheet
│   ├── Alternating SOURCE/TARGET rows
│   ├── Yellow highlighting = differences
│   └── "COLUMN MISSING" for missing columns
│
├── Source Sheet (original data)
└── Target Sheet (original data)
```

**Key Feature**: **COLUMNS WITH DIFFERENCES** list
- Shows exactly which columns have mismatches
- Helps users focus on problem areas
- Example: "Amount, Status, BOL_No"

---

## 🔨 Reusable Functions Summary

### Backend Reusables

| Function/Class | File | Purpose | Reusable For |
|----------------|------|---------|--------------|
| `ValidationService` | validation_service.py | Job management | Any async task |
| `ValidationOrchestrator` | validation_orchestrator.py | Validation coordinator | Any validation logic |
| `ColumnCaseValidator` | column_case_validator.py | Column name matching | Any column comparison |
| `RowMatcher` | row_matcher.py | Row comparison | Any row-by-row check |
| `RowHasher` | row_hasher.py | Fast row hashing | Large dataset comparison |
| `CLIIntegration` | cli_integration.py | Run Python scripts | Any CLI integration |

### Frontend Reusables

| Component | File | Purpose | Reusable For |
|-----------|------|---------|--------------|
| `FileUploadZone` | FileUploadZone.tsx | Drag & drop upload | Any file upload |
| `ValidationProgress` | ValidationProgress.tsx | Progress bar + polling | Any async task |
| `AppLayout` | AppLayout.tsx | Sidebar navigation | Any SPA layout |
| `ValidationResults` | ValidationResults.tsx | Show results | Any validation output |
| `validationApi` | validation.ts | API functions | Any API calls |

---

## 🎓 How to Explain This to Others

### For Technical Audience

**"We built a 3-layer full-stack web application using FastAPI and React. The backend exposes REST APIs for file validation jobs, which run asynchronously and return job IDs immediately. The frontend polls for status updates every 2 seconds and displays real-time progress. We use smart column matching to handle case and whitespace differences, and generate professional Excel reports with color-coded differences. The architecture follows clean separation of concerns with reusable services, validators, and components."**

### For Non-Technical Audience

**"Users upload two files they want to compare. The application analyzes them in the background and highlights what's different. It creates an Excel report showing exactly where the differences are. Users can also track who did which validation and search through past validations in a dashboard."**

### For Interviewers

**Key Points to Mention:**
1. **Architecture**: 3-layer (API → Service → Validators)
2. **Pattern**: Async job queue with polling
3. **Reusability**: All validators and components are reusable
4. **Smart Features**: Column matching handles case differences
5. **Full-stack**: React + TypeScript frontend, FastAPI + Python backend
6. **Testing**: Unit tests for all validators
7. **Production-ready**: Error handling, logging, persistence

---

## 📚 Additional Reading

For detailed implementation of specific features, see:
- **METADATA_FEATURE_COMPLETE.md** - How metadata tracking works
- **COLUMN_WARNING_CLARIFICATION.md** - Column matching logic
- **COMPLETE_FEATURE_SUMMARY.md** - All features explained

---

**Questions?** Review the inline code comments—each file has detailed docstrings explaining its purpose and usage.
