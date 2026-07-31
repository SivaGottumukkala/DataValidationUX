# 💾 Data Persistence Architecture

**How validation history data is stored and retrieved**

---

## 🎯 Overview

The application uses **file-based JSON storage** for persisting validation job data.

**Storage Type:** JSON files (one file per job)  
**Location:** `backend/jobs_data/`  
**Format:** `{job_id}.json`

---

## 📂 File Structure

```
backend/
├── jobs_data/                          ← Persistent storage
│   ├── .gitkeep                        ← Placeholder (not tracked by git)
│   ├── 3476adcd-1957-489a-b990.json   ← Job 1
│   ├── 4110ff11-7019-4177-9577.json   ← Job 2
│   └── ec82db3a-cc09-4681-9079.json   ← Job 3
│
├── temp_uploads/                       ← Temporary files
│   └── {job_id}/                       ← Uploaded files per job
│       ├── source.xlsx
│       ├── target.xlsx
│       └── Report_20260731.xlsx        ← Generated report
```

---

## 🔄 How Data Persistence Works

### **1. Service Initialization**

```python
# backend/app/services/validation_service.py

class ValidationService:
    def __init__(self):
        # Set storage paths
        self.backend_dir = Path(__file__).parent.parent.parent
        self.jobs_dir = self.backend_dir / "jobs_data"
        self.jobs_dir.mkdir(exist_ok=True)  # Create if doesn't exist
        
        # In-memory cache
        self.jobs: Dict[str, Dict[str, Any]] = {}
        
        # Load existing jobs from disk
        self._load_jobs()
```

**What happens:**
1. Service starts
2. Creates `jobs_data/` folder if missing
3. Loads all existing `.json` files into memory
4. Jobs are cached for fast access

---

### **2. Loading Jobs from Disk**

```python
def _load_jobs(self):
    """Load existing jobs from disk"""
    if self.jobs_dir.exists():
        for job_file in self.jobs_dir.glob("*.json"):
            try:
                with open(job_file, 'r') as f:
                    job_data = json.load(f)
                    self.jobs[job_data['job_id']] = job_data
            except Exception as e:
                print(f"Error loading job {job_file}: {e}")
```

**Process:**
1. Scan `jobs_data/` folder
2. Find all `.json` files
3. Load each file
4. Parse JSON
5. Store in memory: `self.jobs[job_id] = data`

**Result:**
- All historical jobs loaded on startup
- Available for Dashboard and History pages

---

### **3. Creating New Job**

```python
async def validate_excel_single(
    self,
    job_id: str,
    source_path: str,
    target_path: str,
    output_name: str,
    metadata: Optional[Dict[str, str]] = None,
):
    # Step 1: Create job record in memory
    self.jobs[job_id] = {
        'job_id': job_id,
        'type': 'excel-single',
        'status': 'queued',
        'progress': 0,
        'message': 'Job queued',
        'source_path': source_path,
        'target_path': target_path,
        'output_name': output_name,
        'metadata': metadata or {},
        'created_at': datetime.now(),
        'updated_at': datetime.now(),
    }
    
    # Step 2: Save to disk immediately
    self._save_job(job_id)
    
    # Step 3: Run validation in background
    asyncio.create_task(self._run_validation(job_id))
```

**Lifecycle:**
1. **Create** in-memory record
2. **Save** to disk (persistence)
3. **Update** during validation
4. **Save** after each update
5. **Final save** when complete

---

### **4. Saving Jobs to Disk**

```python
def _save_job(self, job_id: str):
    """Save job data to disk"""
    job_file = self.jobs_dir / f"{job_id}.json"
    with open(job_file, 'w') as f:
        json.dump(self.jobs[job_id], f, default=str)
```

**What's saved:**
- Job ID
- Type (excel-single, csv-batch, etc.)
- Status (queued, processing, completed, failed)
- Progress (0-100)
- File paths
- Metadata (category, developer, etc.)
- Results (match percentage, row counts, etc.)
- Timestamps (created, updated, completed)

**File format:**
```json
{
  "job_id": "3476adcd-1957-489a-b990-f92f8d313592",
  "type": "excel-single",
  "status": "completed",
  "progress": 100,
  "source_path": "C:/backend/temp_uploads/3476.../source.xlsx",
  "target_path": "C:/backend/temp_uploads/3476.../target.xlsx",
  "output_name": "My_Report",
  "metadata": {
    "category": "Finance",
    "developer": "John Doe",
    "dev_cycle": "Sprint 24"
  },
  "results": {
    "match_percentage": 95.5,
    "total_rows": 1000,
    "identical_rows": 955,
    "different_rows": 45
  },
  "created_at": "2026-07-31 10:24:15.123456",
  "completed_at": "2026-07-31 10:25:30.654321",
  "duration_seconds": 75.53
}
```

---

### **5. Updating Job Status**

```python
async def _run_excel_single_validation(self, job_id: str):
    job = self.jobs[job_id]
    
    # Update 1: Processing started
    job['status'] = 'processing'
    job['progress'] = 10
    job['message'] = 'Starting validation...'
    self._save_job(job_id)  # ← Persist to disk
    
    # Update 2: Validation running
    job['progress'] = 30
    job['message'] = 'Running validation...'
    self._save_job(job_id)  # ← Persist to disk
    
    # Update 3: Completed
    job['status'] = 'completed'
    job['progress'] = 100
    job['results'] = validation_results
    job['completed_at'] = datetime.now()
    self._save_job(job_id)  # ← Persist to disk
```

**Saved at every stage:**
1. Queued (progress: 0)
2. Processing started (progress: 10)
3. Running validation (progress: 30)
4. Completed (progress: 100)

**Why multiple saves:**
- If server crashes, job state is preserved
- Frontend can poll for real-time updates
- History is never lost

---

## 📊 How Dashboard Gets Data

### **Backend API Endpoint:**

```python
# backend/app/api/validation_routes.py

@router.get("/stats")
async def get_statistics():
    """Get validation statistics"""
    stats = await validation_service.get_statistics()
    return stats
```

### **Statistics Calculation:**

```python
# backend/app/services/validation_service.py

async def get_statistics(self):
    """Calculate statistics from all jobs"""
    from datetime import timedelta
    
    now = datetime.now()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    stats = {
        'daily': {'jobs': 0, 'success': 0, 'failed': 0, 'details': []},
        'weekly': {'jobs': 0, 'success': 0, 'failed': 0, 'details': []},
        'monthly': {'jobs': 0, 'success': 0, 'failed': 0, 'details': []},
        'total': {'jobs': 0, 'success': 0, 'failed': 0},
        'by_type': {}
    }
    
    # Loop through ALL jobs in memory
    for job_id, job in self.jobs.items():
        created_at = self._parse_datetime(job['created_at'])
        
        # Count by time period
        if created_at >= today:
            stats['daily']['jobs'] += 1
            if job['status'] == 'completed':
                stats['daily']['success'] += 1
            if job['status'] == 'failed':
                stats['daily']['failed'] += 1
            stats['daily']['details'].append(job)
        
        if created_at >= week_ago:
            stats['weekly']['jobs'] += 1
            # ... same logic
        
        if created_at >= month_ago:
            stats['monthly']['jobs'] += 1
            # ... same logic
        
        # Count all time
        stats['total']['jobs'] += 1
        
        # Count by type
        job_type = job['type']
        stats['by_type'][job_type] = stats['by_type'].get(job_type, 0) + 1
    
    return stats
```

**Process:**
1. Get current time
2. Calculate today/week/month boundaries
3. Loop through ALL jobs in memory
4. Count jobs by time period
5. Count success/failure rates
6. Return aggregated statistics

---

## 🔍 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      USER UPLOADS FILES                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              VALIDATION SERVICE (In-Memory)                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │ self.jobs = {                                      │    │
│  │   "job-1": {...},                                  │    │
│  │   "job-2": {...},                                  │    │
│  │   "job-3": {...}                                   │    │
│  │ }                                                  │    │
│  └────────────────────────────────────────────────────┘    │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ _save_job(job_id)
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  DISK STORAGE (Persistent)                   │
│  backend/jobs_data/                                          │
│  ├── job-1.json  ← Persisted                               │
│  ├── job-2.json  ← Persisted                               │
│  └── job-3.json  ← Persisted                               │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ On server restart: _load_jobs()
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              VALIDATION SERVICE (Reloaded)                   │
│  All jobs loaded back into memory from disk                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ /stats API call
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    DASHBOARD / HISTORY                       │
│  Shows all historical data from memory cache                │
└─────────────────────────────────────────────────────────────┘
```

---

## 💡 Key Design Decisions

### **Why JSON Files (Not Database)?**

**Advantages:**
- ✅ **Simple** - No database setup needed
- ✅ **Portable** - Works on any machine
- ✅ **Human-readable** - Can inspect files manually
- ✅ **Zero configuration** - Just create folder
- ✅ **Easy backup** - Copy entire folder
- ✅ **Git-friendly** - Can ignore in .gitignore
- ✅ **No dependencies** - No SQL drivers needed

**Disadvantages:**
- ⚠️ Limited to ~10,000 jobs (performance)
- ⚠️ No complex queries
- ⚠️ Manual cleanup needed for old data
- ⚠️ Single-server only (no distributed)

**Good for:**
- Small to medium teams (< 1000 validations/day)
- Single-server deployments
- Quick setup and distribution
- Development and testing

**Not good for:**
- High-volume production (> 10,000 jobs/day)
- Multi-server deployments
- Complex analytics queries
- Real-time dashboards at scale

---

### **Why In-Memory Cache?**

**Purpose:**
- Fast access to job data
- Quick statistics calculation
- Real-time updates

**How it works:**
1. Load all jobs into memory on startup
2. Keep in sync with disk
3. API reads from memory (fast)
4. Updates go to memory + disk

**Memory usage:**
- ~1KB per job record (without results)
- ~5KB per job with results
- 1,000 jobs = ~5MB memory
- 10,000 jobs = ~50MB memory

---

## 🔒 Data Retention

### **Current Behavior:**

**Jobs are kept forever** (until manually deleted)

**Implications:**
- ✅ Complete historical record
- ✅ Can review old validations anytime
- ⚠️ Disk space grows over time
- ⚠️ Memory usage increases

### **Cleanup Options:**

**Option 1: Manual Cleanup**
```batch
:: Delete jobs older than 90 days
cd backend\jobs_data
forfiles /D -90 /C "cmd /c del @file"
```

**Option 2: Scheduled Cleanup Script**
```python
# cleanup_old_jobs.py
import os
from datetime import datetime, timedelta
from pathlib import Path

jobs_dir = Path("backend/jobs_data")
cutoff_date = datetime.now() - timedelta(days=90)

for job_file in jobs_dir.glob("*.json"):
    if job_file.stat().st_mtime < cutoff_date.timestamp():
        job_file.unlink()
        print(f"Deleted old job: {job_file.name}")
```

**Option 3: Automatic Archival**
```python
# Move old jobs to archive folder
archive_dir = jobs_dir / "archive"
archive_dir.mkdir(exist_ok=True)

for job_file in old_jobs:
    job_file.rename(archive_dir / job_file.name)
```

---

## 🎯 Future Enhancements

### **Potential Improvements:**

**1. Database Storage (SQLite)**
```python
# Use SQLite for better scalability
import sqlite3

conn = sqlite3.connect('validations.db')
cursor.execute('''
    CREATE TABLE jobs (
        job_id TEXT PRIMARY KEY,
        type TEXT,
        status TEXT,
        results JSON,
        created_at TIMESTAMP
    )
''')
```

**Benefits:**
- ✅ Better performance at scale
- ✅ Complex queries (GROUP BY, JOIN)
- ✅ Easier data cleanup
- ✅ Built-in indexing

**2. Automatic Archival**
```python
# Archive jobs older than 90 days automatically
# Keep in database but flag as archived
# Don't load archived jobs on startup
```

**3. Export/Import**
```python
# Export all jobs to CSV
# Import from backup
# Merge data from multiple instances
```

**4. Data Compression**
```python
# Compress old job files
# Store as job-id.json.gz
# Decompress on demand
```

---

## 🛡️ Data Safety

### **Backup Strategy:**

**Weekly Backup:**
```batch
@echo off
set BACKUP_DIR=C:\DataValidationBackups\%date:~-4,4%%date:~-10,2%%date:~-7,2%
mkdir "%BACKUP_DIR%"
xcopy /E /I "backend\jobs_data" "%BACKUP_DIR%\jobs_data"
echo Backup completed: %BACKUP_DIR%
```

**What to backup:**
- ✅ `backend/jobs_data/` - All job records
- ✅ Excel reports (if you keep them)
- ✅ Configuration files

**What NOT to backup:**
- ❌ `backend/temp_uploads/` - Temporary files
- ❌ `backend/__pycache__/` - Python cache
- ❌ `frontend/node_modules/` - Can reinstall
- ❌ `frontend/dist/` - Can rebuild

---

## 📊 Current Status

**Your Data:**
```
backend/jobs_data/
├── 5 job files
├── Total size: ~24 KB
├── Oldest: July 30
├── Newest: July 31
├── Status: Healthy ✅
```

**Data Flow:**
```
User uploads → Create job → Save to disk
                    ↓
               Run validation
                    ↓
            Update status → Save to disk
                    ↓
            Complete → Save results → Save to disk
                    ↓
         Dashboard reads from memory cache
                    ↓
            History displayed ✅
```

---

## ✅ Summary

**How Data Persists:**

1. **Storage:** JSON files in `backend/jobs_data/`
2. **Loading:** All jobs loaded into memory on startup
3. **Saving:** Each update saved to disk immediately
4. **Reading:** Dashboard reads from in-memory cache
5. **Performance:** Fast (< 10,000 jobs)
6. **Backup:** Manual (copy jobs_data folder)
7. **Retention:** Forever (until manual cleanup)

**Why History Shows Up:**
- ✅ Jobs saved to disk as JSON
- ✅ Loaded into memory on server start
- ✅ Statistics calculated from memory
- ✅ Dashboard displays via `/stats` API
- ✅ History page displays via `/jobs` API

**Data is Safe:**
- ✅ Persisted to disk immediately
- ✅ Survives server restarts
- ✅ Can be backed up easily
- ✅ Human-readable format

---

**Your validation history will persist as long as the JSON files exist in `backend/jobs_data/`!** 💾
