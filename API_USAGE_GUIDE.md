# Position Independent Validation - API Usage Guide

## REST API Endpoints

### 1. Health Check

**Endpoint:** `GET /api/position-independent/health`

**Example:**
```bash
curl http://localhost:8000/api/position-independent/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Position Independent Validation",
  "features": [
    "Unordered row comparison",
    "Content-based matching",
    "Duplicate count detection",
    "Case-sensitive/insensitive options",
    "Large dataset support"
  ]
}
```

---

### 2. Validate Files (Position Independent)

**Endpoint:** `POST /api/position-independent/validate`

**Content-Type:** `multipart/form-data`

**Parameters:**
- `source_file` (file, required) - Source Excel/CSV file
- `target_file` (file, required) - Target Excel/CSV file
- `case_sensitive` (boolean, optional, default: false) - Case-sensitive comparison
- `validation_mode` (string, optional, default: "unordered") - Validation mode

---

### Example 1: Using cURL

```bash
curl -X POST http://localhost:8000/api/position-independent/validate \
  -F "source_file=@/path/to/source.xlsx" \
  -F "target_file=@/path/to/target.xlsx" \
  -F "case_sensitive=false" \
  -F "validation_mode=unordered"
```

**Response:**
```json
{
  "job_id": "abc123-def456",
  "status": "PASS",
  "validation_type": "Position Independent (Unordered)",
  "summary": {
    "source_records": 1000,
    "target_records": 1000,
    "matched_rows": 1000,
    "missing_rows": 0,
    "extra_rows": 0,
    "duplicate_mismatches": 0,
    "execution_time_seconds": 0.15
  },
  "details": {
    "missing_rows": [],
    "extra_rows": [],
    "duplicate_mismatches": []
  }
}
```

---

### Example 2: Using Python Requests

```python
import requests

url = "http://localhost:8000/api/position-independent/validate"

files = {
    'source_file': open('source.xlsx', 'rb'),
    'target_file': open('target.xlsx', 'rb')
}

data = {
    'case_sensitive': 'false',
    'validation_mode': 'unordered'
}

response = requests.post(url, files=files, data=data)
result = response.json()

print(f"Status: {result['status']}")
print(f"Matched: {result['summary']['matched_rows']}")
print(f"Missing: {result['summary']['missing_rows']}")
print(f"Extra: {result['summary']['extra_rows']}")
```

---

### Example 3: Using JavaScript/Fetch

```javascript
const formData = new FormData();
formData.append('source_file', sourceFile);
formData.append('target_file', targetFile);
formData.append('case_sensitive', 'false');
formData.append('validation_mode', 'unordered');

fetch('http://localhost:8000/api/position-independent/validate', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(result => {
  console.log('Status:', result.status);
  console.log('Matched:', result.summary.matched_rows);
  console.log('Missing:', result.summary.missing_rows);
  console.log('Extra:', result.summary.extra_rows);
});
```

---

### Example 4: Using PowerShell

```powershell
$uri = "http://localhost:8000/api/position-independent/validate"

$form = @{
    source_file = Get-Item -Path "C:\path\to\source.xlsx"
    target_file = Get-Item -Path "C:\path\to\target.xlsx"
    case_sensitive = "false"
    validation_mode = "unordered"
}

$response = Invoke-RestMethod -Uri $uri -Method Post -Form $form
Write-Host "Status: $($response.status)"
Write-Host "Matched: $($response.summary.matched_rows)"
```

---

## Response Fields

### Success Response (200 OK)

```json
{
  "job_id": "string",
  "status": "PASS | FAIL",
  "validation_type": "Position Independent (Unordered)",
  "summary": {
    "source_records": 1000,
    "target_records": 1000,
    "matched_rows": 995,
    "missing_rows": 5,
    "extra_rows": 0,
    "duplicate_mismatches": 2,
    "execution_time_seconds": 0.15
  },
  "details": {
    "missing_rows": [
      {"ID": 10, "Name": "Alice", "Salary": 5000},
      {"ID": 25, "Name": "Bob", "Salary": 6000}
    ],
    "extra_rows": [],
    "duplicate_mismatches": [
      {
        "row_content": {"ID": 50, "Name": "John"},
        "source_count": 2,
        "target_count": 3
      }
    ]
  }
}
```

### Field Descriptions

| Field | Description |
|-------|-------------|
| `job_id` | Unique identifier for this validation job |
| `status` | Overall result: "PASS" or "FAIL" |
| `validation_type` | Type of validation performed |
| `summary.source_records` | Total records in source |
| `summary.target_records` | Total records in target |
| `summary.matched_rows` | Rows that match (content + count) |
| `summary.missing_rows` | Rows in source but not in target |
| `summary.extra_rows` | Rows in target but not in source |
| `summary.duplicate_mismatches` | Rows with different duplicate counts |
| `summary.execution_time_seconds` | Time taken to validate |
| `details.missing_rows` | First 10 missing rows (full data) |
| `details.extra_rows` | First 10 extra rows (full data) |
| `details.duplicate_mismatches` | First 10 duplicate mismatches |

---

### Error Response (400 Bad Request)

```json
{
  "detail": "Invalid source file type. Only Excel (.xlsx, .xls) and CSV files are supported."
}
```

### Error Response (500 Internal Server Error)

```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Command Line Usage

### Basic Usage

```bash
cd backend
python validate_with_mode_selection.py source.xlsx target.xlsx output --mode unordered
```

### With Options

```bash
# Case-sensitive comparison
python validate_with_mode_selection.py source.xlsx target.xlsx output --mode unordered --case-sensitive

# Specific columns only
python validate_with_mode_selection.py source.xlsx target.xlsx output --mode unordered --columns ID Name Salary
```

### Output

Creates Excel report: `output_validation_report.xlsx`

Contains:
- SUMMARY sheet
- MISSING_IN_TARGET sheet
- EXTRA_IN_TARGET sheet
- DUPLICATE_MISMATCHES sheet

---

## Interactive API Documentation

### Swagger UI

**URL:** http://localhost:8000/api/docs

- Visual interface
- Try API calls directly from browser
- See request/response schemas
- Download OpenAPI spec

### ReDoc

**URL:** http://localhost:8000/api/redoc

- Alternative documentation view
- Better for reading
- Organized by tags

---

## Testing the API

### Quick Test with Sample Data

```bash
# Create test files
python -c "
import pandas as pd

# Source
source = pd.DataFrame({
    'ID': [1, 2, 3],
    'Name': ['John', 'Smith', 'David'],
    'Salary': [1000, 2000, 3000]
})
source.to_excel('test_source.xlsx', index=False)

# Target (different order)
target = pd.DataFrame({
    'ID': [3, 1, 2],
    'Name': ['David', 'John', 'Smith'],
    'Salary': [3000, 1000, 2000]
})
target.to_excel('test_target.xlsx', index=False)
"

# Validate
curl -X POST http://localhost:8000/api/position-independent/validate \
  -F "source_file=@test_source.xlsx" \
  -F "target_file=@test_target.xlsx"
```

**Expected Result:** Status = "PASS", Matched = 3

---

## Performance Tips

### For Large Files

1. **Use MD5 hashing** (default, faster)
2. **Disable case sensitivity** if not needed
3. **Validate in chunks** for very large datasets (>10M rows)
4. **Monitor memory usage** - approx 200 bytes per row

### Optimization Example

```python
# For best performance
validator = PositionIndependentValidator(
    hash_algorithm='md5',        # Faster than SHA256
    normalize_data=True,          # Standard normalization
    trim_strings=True,            # Remove spaces
    case_sensitive=False          # Faster comparison
)
```

---

## Integration Examples

### Web Application

```javascript
// React/Vue/Angular example
async function validateFiles(sourceFile, targetFile) {
  const formData = new FormData();
  formData.append('source_file', sourceFile);
  formData.append('target_file', targetFile);
  formData.append('validation_mode', 'unordered');

  const response = await fetch('/api/position-independent/validate', {
    method: 'POST',
    body: formData
  });

  const result = await response.json();
  
  if (result.status === 'PASS') {
    showSuccess(`All ${result.summary.matched_rows} rows match!`);
  } else {
    showWarning(`${result.summary.missing_rows} missing, ${result.summary.extra_rows} extra`);
  }
}
```

### Python Script

```python
import requests
import sys

def validate_files(source, target):
    url = "http://localhost:8000/api/position-independent/validate"
    
    files = {
        'source_file': open(source, 'rb'),
        'target_file': open(target, 'rb')
    }
    
    response = requests.post(url, files=files)
    result = response.json()
    
    if result['status'] == 'PASS':
        print(f"✓ Validation PASSED")
        return 0
    else:
        print(f"✗ Validation FAILED")
        print(f"  Missing: {result['summary']['missing_rows']}")
        print(f"  Extra: {result['summary']['extra_rows']}")
        return 1

if __name__ == '__main__':
    sys.exit(validate_files(sys.argv[1], sys.argv[2]))
```

---

## Support

- **API Docs:** http://localhost:8000/api/docs
- **Health Check:** http://localhost:8000/api/position-independent/health
- **Documentation:** POSITION_INDEPENDENT_VALIDATION.md
- **Examples:** example_position_independent_usage.py
