# Error Handling Guide

## Overview

The Data Validation UX now provides **clear, actionable error messages** with specific solutions for common problems.

## Enhanced Error Display

### Visual Components

1. **Error Type Badge** - Categorizes the error (File Error, Network Error, etc.)
2. **Error Message** - Shows the actual error in a monospace box
3. **Possible Solutions** - Bulleted list of actionable steps
4. **Try Again Button** - Quick retry without losing context

### Error Categories

#### 1. File Errors
**Triggers**: Invalid file type, missing file, file format issues

**Example Message**:
```
File Error
Invalid source file type 'document.pdf'. Only Excel files (.xlsx or .xls) 
are supported for Excel validation.

Possible Solutions:
• Ensure the file format is correct (.xlsx, .xls, .csv, or .pdf)
• Check that the file is not corrupted or password-protected
• Verify the file size is under the maximum limit
• Make sure both source and target files are uploaded
```

**Backend Detection**:
- Missing filename
- Wrong file extension
- File validation failures

---

#### 2. Connection Errors
**Triggers**: Network issues, server down, 502/500 errors

**Example Message**:
```
Connection Error
Network request failed (502 Bad Gateway)

Possible Solutions:
• Check your internet connection
• Verify the backend server is running
• The server may be processing a large file - please wait
• Try refreshing the page and uploading again
```

**Backend Detection**:
- HTTP 502, 500 errors
- Network timeouts
- Fetch failures

---

#### 3. Validation Errors
**Triggers**: Column mismatches, data incompatibilities

**Example Message**:
```
Validation Error
Column structure mismatch: Target file missing column 'CustomerID'

Possible Solutions:
• Check that source and target files have compatible structures
• Verify column names match between files
• Ensure data types are consistent
• Review the validation report for detailed mismatches
```

**Backend Detection**:
- Column name mismatches
- Missing required columns
- Data type incompatibilities

---

#### 4. Processing Errors
**Triggers**: Job failures, validation crashes, corrupt data

**Example Message**:
```
Processing Error
Unexpected error during validation: Cannot read Excel file - file may be corrupted

Possible Solutions:
• The validation job may have encountered an issue
• Check if the files contain valid data
• Try with smaller files to isolate the issue
• Contact support if the error persists
```

**Backend Detection**:
- Parser errors
- Corrupted file detection
- Validation logic failures

---

#### 5. Memory Errors
**Triggers**: Files too large for available RAM

**Example Message**:
```
Memory Limit Exceeded
Files are too large to process. The system ran out of memory.

Possible Solutions:
• Try with smaller files
• Use the large-scale validation feature for files over 100MB
• Contact support for billion-row validation options
• Consider using CSV format instead of Excel
```

**Backend Detection**:
- MemoryError exceptions
- System out of memory
- Process killed by OS

---

#### 6. Permission Errors
**Triggers**: File access denied, locked files

**Example Message**:
```
Permission Error
Permission denied while saving files. File may be open in another program.

Possible Solutions:
• Close the file in Excel or other programs
• Check file permissions
• Ensure you have write access to the directory
• Try saving to a different location
```

**Backend Detection**:
- PermissionError exceptions
- Access denied errors
- File lock detection

---

#### 7. Timeout Errors
**Triggers**: Long-running operations exceeded time limit

**Example Message**:
```
Timeout Error
The operation took too long to complete (timeout after 5 minutes)

Possible Solutions:
• Try processing smaller files
• The server may be under heavy load - try again later
• For very large files, consider using batch processing
• Contact support for extended timeout options
```

**Backend Detection**:
- Asyncio timeouts
- HTTP request timeouts
- Long-running job termination

---

## Backend Error Responses

### Standard Error Format

All API errors follow this structure:

```json
{
  "detail": "Detailed error message with context and suggestions"
}
```

### Error Status Codes

- **400**: Bad Request (invalid input, wrong file type)
- **404**: Not Found (job not found, file missing)
- **500**: Internal Server Error (processing failures, system errors)
- **502**: Bad Gateway (connection to backend lost)

### Enhanced Error Messages

#### File Type Validation
```python
if not source_file.filename.endswith(('.xlsx', '.xls')):
    raise HTTPException(
        status_code=400,
        detail=f"Invalid source file type '{source_file.filename}'. "
               f"Only Excel files (.xlsx or .xls) are supported for Excel validation."
    )
```

#### Memory Errors
```python
except MemoryError:
    raise HTTPException(
        status_code=500,
        detail="Files are too large to process. The system ran out of memory. "
               "Please try with smaller files or contact support for "
               "large-scale validation options."
    )
```

#### Corrupted Files
```python
if "corrupt" in error_msg.lower():
    detail = (
        f"One or both files appear to be corrupted and cannot be read. "
        f"Please verify the files are valid Excel documents. "
        f"Error: {error_msg}"
    )
```

#### Password Protection
```python
if "password" in error_msg.lower():
    detail = (
        f"One or both files are password-protected. "
        f"Please remove password protection and try again. "
        f"Error: {error_msg}"
    )
```

---

## Frontend Error Handling

### ErrorDisplay Component

The enhanced `ErrorDisplay` component automatically:

1. **Parses error messages** to determine type
2. **Shows contextual suggestions** based on error type
3. **Provides retry button** when applicable
4. **Formats technical errors** in monospace for debugging

### Usage

```tsx
import ErrorDisplay from '../components/common/ErrorDisplay'

// In component
const [error, setError] = useState<string>('')

// Display errors
{error && <ErrorDisplay error={error} onRetry={handleReset} />}
```

### Error Parsing Logic

The component checks error messages for keywords:

```typescript
const lowerMsg = msg.toLowerCase()

// File errors
if (lowerMsg.includes('file') && (lowerMsg.includes('not') || lowerMsg.includes('invalid')))

// Network errors  
if (lowerMsg.includes('network') || lowerMsg.includes('502') || lowerMsg.includes('500'))

// Validation errors
if (lowerMsg.includes('validation') || lowerMsg.includes('column'))

// Memory errors
if (lowerMsg.includes('memory'))
```

---

## Job Status Error Handling

### Failed Job Display

When a validation job fails, the error is stored in the job record:

```json
{
  "job_id": "abc-123",
  "status": "failed",
  "message": "Corrupted file detected",
  "error": "One or both files appear to be corrupted. Please verify files are valid..."
}
```

### Frontend Job Status Check

```typescript
const checkJobStatus = async () => {
  const response = await validationApi.getJobStatus(jobId)
  
  if (response.status === 'failed') {
    setError(response.error || 'Validation failed')
  }
}
```

---

## Common Error Scenarios

### Scenario 1: User Uploads Wrong File Type

**User Action**: Uploads .docx instead of .xlsx

**System Response**:
```
File Error
Invalid source file type 'report.docx'. Only Excel files (.xlsx or .xls) 
are supported for Excel validation.
```

**User Next Steps**: Upload correct file format

---

### Scenario 2: File Too Large for Memory

**User Action**: Uploads 2GB Excel file

**System Response**:
```
Memory Limit Exceeded
Files are too large to process. The system ran out of memory.

Suggested Actions:
• Try with smaller files
• Use the large-scale validation feature for files over 100MB
```

**User Next Steps**: Use CSV format or large-scale validator

---

### Scenario 3: Backend Server Not Running

**User Action**: Tries to upload file

**System Response**:
```
Connection Error
Network request failed - cannot connect to server

Suggested Actions:
• Verify the backend server is running
• Check your internet connection
• Contact system administrator
```

**User Next Steps**: Check backend status, restart if needed

---

### Scenario 4: File Open in Excel

**User Action**: Uploads file while it's open in Excel

**System Response**:
```
Permission Error
Permission denied while saving files. File may be open in another program.

Suggested Actions:
• Close the file in Excel or other programs
• Ensure file is not read-only
```

**User Next Steps**: Close file in Excel and retry

---

### Scenario 5: Corrupted Excel File

**User Action**: Uploads damaged .xlsx file

**System Response**:
```
Processing Error
Cannot parse file - file appears to be corrupted

Suggested Actions:
• Verify the file opens correctly in Excel
• Try re-exporting the file
• Check if file was properly transferred (not truncated)
```

**User Next Steps**: Repair or re-export file

---

## Logging and Debugging

### Backend Logs

Enhanced logging shows error details:

```python
print(f"❌ Memory error in job {job_id}: {e}")
print(f"❌ File not found in job {job_id}: {e}")
print(f"❌ Permission error in job {job_id}: {e}")
```

### Frontend Console

Errors are logged to console with full details:

```javascript
console.error('Validation failed:', error)
console.error('Stack trace:', error.stack)
```

---

## Testing Error Scenarios

### Manual Testing

1. **Wrong file type**: Upload .txt file to Excel validator
2. **Missing file**: Submit form without selecting files
3. **Large file**: Upload 500MB+ file to test memory handling
4. **Corrupted file**: Upload intentionally damaged Excel file
5. **Network error**: Disconnect network during upload
6. **Permission error**: Upload read-only file

### Expected Results

Each scenario should show:
- ✅ Clear error type badge
- ✅ Specific error message
- ✅ List of actionable solutions
- ✅ Retry button (where applicable)

---

## Future Enhancements

### Planned Improvements

1. **Error Analytics**: Track most common errors to improve UX
2. **Automatic Retry**: Retry failed uploads with exponential backoff
3. **Partial Success**: Handle batch jobs where some files succeed
4. **Error Recovery**: Auto-save progress and resume after errors
5. **Multilingual Errors**: Support error messages in multiple languages

### Error Prevention

- **Pre-upload Validation**: Check file type/size before upload
- **Progress Indicators**: Show detailed progress to prevent timeouts
- **File Preview**: Let users verify file content before validation
- **Batch Splitting**: Automatically split large batches into smaller jobs

---

## Summary

The enhanced error handling system provides:

✅ **Clear error messages** - No more cryptic technical jargon
✅ **Actionable solutions** - Specific steps to resolve each error
✅ **Visual hierarchy** - Easy-to-scan error display
✅ **Context-aware help** - Different solutions for different errors
✅ **Quick recovery** - Retry button for transient failures

Users now get helpful guidance instead of generic error messages!
