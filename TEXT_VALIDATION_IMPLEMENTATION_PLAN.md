# Text File Validation Implementation Plan

## Overview
Implement single and batch text file (notepad) validation following the exact same pattern as Excel validation.

---

## Phase 1: Backend - CLI Integration

### Task 1.1: Add Text Validation Methods to CLI Integration
**File**: `backend/app/services/cli_integration.py`

**Add Methods**:
```python
def run_text_single_validation(source_path, target_path, output_name):
    """Run text file validation using validate_your_files.py"""
    # Import validate_your_files
    # Run validate_files() function
    # Capture results and return structured data
    # Return: {
    #   'success': bool,
    #   'results': {
    #     'status': 'IDENTICAL' | 'DIFFERENT',
    #     'line_differences': {...},
    #     'word_differences': {...},
    #     'total_lines_source': int,
    #     'total_lines_target': int,
    #     'lines_added': int,
    #     'lines_removed': int,
    #     'lines_changed': int,
    #   }
    # }

def run_text_batch_validation(folder_path, pattern, working_dir):
    """Run batch text file validation"""
    # Find text file pairs (similar to batch_validate_folder.py)
    # Validate each pair
    # Generate summary report
    # Return: {
    #   'success': bool,
    #   'pairs_detected': int,
    #   'results': [...],
    #   'index_report': path
    # }
```

**Dependencies**:
- TextFileProcessor (already exists in `app/utils/text_file_processor.py`)
- validate_your_files.py (already exists)

---

### Task 1.2: Add Text Validation Endpoints
**File**: `backend/app/api/validation_routes.py`

**Add Endpoints**:
```python
@router.post("/validate/text/single")
async def validate_text_single(
    source_file: UploadFile,
    target_file: UploadFile,
    output_name: str
):
    """Validate single pair of text files"""
    # Same pattern as validate_excel_single
    # Save files to job directory
    # Start validation task
    # Return job_id

@router.post("/validate/text/batch")
async def validate_text_batch(
    files: List[UploadFile],
    pattern: Optional[str] = "Source,Target"
):
    """Validate multiple pairs of text files"""
    # Same pattern as validate_excel_batch
    # Save files to job directory
    # Start batch validation task
    # Return job_id and pairs_detected

@router.get("/jobs/{job_id}/download/{report_name}")
# Already exists - works for all types

@router.get("/jobs/{job_id}/download")
# Already exists - works for all types
```

---

### Task 1.3: Add Text Validation Service Methods
**File**: `backend/app/services/validation_service.py`

**Add Methods**:
```python
async def validate_text_single(job_id, source_path, target_path, output_name):
    """Start text single file validation job"""
    # Create job record with type='text-single'
    # Run in background: asyncio.create_task(self._run_text_single_validation(job_id))

async def _run_text_single_validation(job_id):
    """Background task to run text single validation"""
    # Change to job directory
    # Call self.cli.run_text_single_validation()
    # Save results to job
    # Generate text comparison report (JSON or TXT format)

async def validate_text_batch(job_id, folder_path, pattern):
    """Start text batch validation job"""
    # Create job record with type='text-batch'
    # Run in background: asyncio.create_task(self._run_text_batch_validation(job_id))

async def _run_text_batch_validation(job_id):
    """Background task to run text batch validation"""
    # Change to job directory
    # Call self.cli.run_text_batch_validation()
    # Parse each result
    # Aggregate with pair_name field
    # Generate batch summary report
```

---

### Task 1.4: Update Response Models
**File**: `backend/app/models/validation_models.py`

**Add Models**:
```python
class TextDifference(BaseModel):
    """Text file difference"""
    line_number: Optional[int] = None
    type: str  # 'added', 'removed', 'changed'
    source_content: Optional[str] = None
    target_content: Optional[str] = None
    change_type: str  # 'line' or 'word'

class TextValidationResult(BaseModel):
    """Text validation results"""
    status: str  # 'IDENTICAL', 'DIFFERENT'
    total_lines_source: int
    total_lines_target: int
    lines_added: int
    lines_removed: int
    lines_changed: int
    total_word_changes: int = 0
    sample_differences: List[TextDifference] = Field(default_factory=list)
    match_percentage: float
```

**Update Existing**:
- Add text validation fields to `JobResultResponse` (make flexible for both Excel and Text)

---

## Phase 2: Frontend - Text Single Validation

### Task 2.1: Create Text Single Validation Page
**File**: `frontend/src/pages/TextSingleValidation.tsx`

**Components** (copy from ExcelSingleValidation.tsx and adapt):
- File upload zones (2 side-by-side for source/target .txt files)
- Output name field
- Start validation button
- Progress display
- Results display (TextValidationResults component)
- Download button (for comparison report)
- Reset button

**Key Differences from Excel**:
- Accept `.txt` files only
- No key column field (not applicable)
- Different results display (line/word differences, not sheets)

---

### Task 2.2: Create Text Validation Results Component
**File**: `frontend/src/components/validation/TextValidationResults.tsx`

**Display**:
```
┌─ Summary Metrics ─────────────────┐
│ Status: IDENTICAL / DIFFERENT     │
│ Source Lines: 1234                │
│ Target Lines: 1235                │
│ Lines Added: 10                   │
│ Lines Removed: 5                  │
│ Lines Changed: 3                  │
│ Match: 98.5%                      │
└───────────────────────────────────┘

┌─ Line-Level Differences (first 20) ─┐
│ Line 45  [-] Removed line content   │
│ Line 46  [+] Added line content     │
│ Line 120 [~] Changed: old -> new    │
└──────────────────────────────────────┘

┌─ Word-Level Changes (first 20) ──┐
│ Line 15: "hello" -> "goodbye"    │
│ Line 23: "world" -> "universe"   │
└──────────────────────────────────┘

[Download Comparison Report]
```

**Features**:
- Color-coded diff display (red for removed, green for added, yellow for changed)
- Expandable sections
- Compact design with small fonts
- Pagination or "show more" for large diffs

---

### Task 2.3: Add Text Single Validation API Methods
**File**: `frontend/src/api/validation.ts`

**Add Methods**:
```typescript
validateTextSingle: async (
  sourceFile: File,
  targetFile: File,
  outputName: string
): Promise<FileValidationResponse>

// Reuse existing:
// - getJobStatus
// - getJobResult
// - downloadReport
```

---

### Task 2.4: Add Text Validation Types
**File**: `frontend/src/types/api.ts`

**Add Types**:
```typescript
export interface TextDifference {
  line_number?: number
  type: 'added' | 'removed' | 'changed'
  source_content?: string
  target_content?: string
  change_type: 'line' | 'word'
}

export interface TextValidationResult {
  status: 'IDENTICAL' | 'DIFFERENT'
  total_lines_source: number
  total_lines_target: number
  lines_added: number
  lines_removed: number
  lines_changed: number
  total_word_changes: number
  sample_differences: TextDifference[]
  match_percentage: number
}
```

**Update Existing**:
- Make `JobResultResponse` flexible to handle both Excel and Text results
- Add union type or optional fields

---

## Phase 3: Frontend - Text Batch Validation

### Task 3.1: Create Text Batch Validation Page
**File**: `frontend/src/pages/TextBatchValidation.tsx`

**Components** (copy from ExcelBatchValidation.tsx and adapt):
- Multi-file upload zone (.txt files)
- Pattern configuration (default: "Source,Target")
- Start batch validation button
- Progress display
- BatchTextValidationResults component
- Download buttons (index + individual reports)
- Reset button

---

### Task 3.2: Create Batch Text Validation Results Component
**File**: `frontend/src/components/validation/BatchTextValidationResults.tsx`

**Structure** (same nested accordion as Excel):
```
Level 1: Report Accordions
  📄 Report Name (with download button)
    Summary: X files, Y lines, Z% match
    
  Level 2: File Pair Details (when expanded)
    Source: filename.txt
    Target: filename.txt
    Lines: X source, Y target
    Changes: +A, -B, ~C
    Match: 98.5%
    
    [Sample Differences]
    Line 10: [-] removed
    Line 11: [+] added
    
    [Download Report Button]
```

---

### Task 3.3: Add Text Batch API Methods
**File**: `frontend/src/api/validation.ts`

**Add Methods**:
```typescript
validateTextBatch: async (
  files: File[],
  pattern?: string
): Promise<FileValidationResponse>

downloadBatchTextReport: async (
  jobId: string,
  reportName: string
): Promise<Blob>
```

---

## Phase 4: Frontend - Navigation & Routes

### Task 4.1: Add Routes
**File**: `frontend/src/App.tsx`

**Add**:
```typescript
import TextSingleValidation from './pages/TextSingleValidation'
import TextBatchValidation from './pages/TextBatchValidation'

// Routes:
<Route path="text-single" element={<TextSingleValidation />} />
<Route path="text-batch" element={<TextBatchValidation />} />
```

---

### Task 4.2: Update Navigation
**File**: `frontend/src/components/layout/AppLayout.tsx`

**Update menuItems**:
```typescript
{ text: 'Text Single', icon: <TextSnippetIcon />, path: '/text-single', color: '#06b6d4' },
{ text: 'Text Batch', icon: <FolderIcon />, path: '/text-batch', color: '#0891b2' },
```

---

### Task 4.3: Update Dashboard
**File**: `frontend/src/pages/Dashboard.tsx`

**Add Cards**:
```typescript
{
  title: 'Text Single',
  description: 'Compare two text files line-by-line',
  icon: TextSnippetIcon,
  path: '/text-single',
  color: '#06b6d4',
},
{
  title: 'Text Batch',
  description: 'Compare multiple text file pairs automatically',
  icon: FolderIcon,
  path: '/text-batch',
  color: '#0891b2',
}
```

---

## Phase 5: Testing & Refinement

### Task 5.1: Backend Testing
- [ ] Test text single validation with sample .txt files
- [ ] Test text batch validation with multiple pairs
- [ ] Verify report generation
- [ ] Test individual report download
- [ ] Test index report download

### Task 5.2: Frontend Testing
- [ ] Test file upload (single & batch)
- [ ] Test validation progress display
- [ ] Test results display (line/word diffs)
- [ ] Test accordion expand/collapse
- [ ] Test report downloads
- [ ] Test error handling
- [ ] Test reset functionality

### Task 5.3: UI Polish
- [ ] Ensure compact design (small fonts, tight spacing)
- [ ] Color-code diffs (green/red/yellow)
- [ ] Responsive layout
- [ ] Loading states
- [ ] Error states

---

## Implementation Order

**Priority 1 - Core Backend** (Tasks 1.1, 1.2, 1.3, 1.4):
- CLI integration
- Endpoints
- Service methods
- Models

**Priority 2 - Single Validation UI** (Tasks 2.1, 2.2, 2.3, 2.4):
- Text single page
- Results component
- API methods
- Types

**Priority 3 - Batch Validation UI** (Tasks 3.1, 3.2, 3.3):
- Text batch page
- Batch results component
- Batch API methods

**Priority 4 - Integration** (Tasks 4.1, 4.2, 4.3):
- Routes
- Navigation
- Dashboard

**Priority 5 - Testing & Polish** (Tasks 5.1, 5.2, 5.3):
- End-to-end testing
- UI refinement

---

## Estimated Effort

- **Backend**: ~4-6 hours (CLI already exists, mostly integration)
- **Frontend Single**: ~3-4 hours (similar to Excel, simpler results)
- **Frontend Batch**: ~2-3 hours (reuse Excel batch pattern)
- **Integration & Testing**: ~2-3 hours

**Total**: ~11-16 hours

---

## Key Design Decisions

1. **Report Format**: 
   - Single: JSON or TXT with line-by-line diff
   - Batch: JSON index + individual TXT/JSON reports
   
2. **Diff Display**:
   - Use unified diff format (- for removed, + for added, ~ for changed)
   - Color-coded (green, red, yellow)
   - Show first 20 differences by default
   
3. **Pattern Matching**:
   - Default pattern: "Source,Target"
   - Allow custom patterns like Excel
   
4. **Download Options**:
   - Individual comparison reports (per pair)
   - Index summary report (batch only)
   - Same as Excel pattern

5. **Results Storage**:
   - Store in job JSON (lightweight text diffs)
   - No separate Excel parsing needed
   
---

## Reusable Components

- ✅ FileUploadZone (already exists)
- ✅ ValidationProgress (already exists)
- ✅ Job status polling logic (copy from Excel)
- ✅ Download handler pattern (copy from Excel)
- ✅ Accordion structure (copy from Excel batch)

---

## Questions to Resolve

1. **Report Format**: Should text comparison reports be:
   - A) Plain TXT with diff format
   - B) JSON with structured data
   - C) HTML with colored diff
   
2. **Diff Detail Level**: Show both line and word diffs, or just line?

3. **Max Diff Display**: Limit to first N differences? (suggest 50)

4. **Long Files**: How to handle very large text files (100K+ lines)?

5. **Binary Detection**: Reject binary files or attempt comparison?

---

## Success Criteria

- [ ] Upload and validate single text file pair
- [ ] Upload and validate batch text file pairs
- [ ] View line-by-line and word-by-word differences
- [ ] Download individual comparison reports
- [ ] Download batch index report
- [ ] Proper error handling for non-text files
- [ ] Responsive, compact UI matching Excel validation style
- [ ] All functionality working without console errors

