# Enterprise Database Validation Platform - Part 5
## Sections 10-12: Result Management, Reporting & Analytics, and AI Capabilities

---

<a name="section-10-result-management"></a>
# SECTION 10 – RESULT MANAGEMENT

## 10.1 Result Repository Architecture

### 10.1.1 Result Storage Strategy

```python
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any, Optional
import json

@dataclass
class ValidationResult:
    result_id: str
    job_id: str
    validation_type: str
    source_table: str
    target_table: str
    status: str  # PASS, FAIL, WARNING, ERROR
    execution_time_ms: float
    timestamp: datetime
    user_id: str
    
    # Metrics
    source_row_count: int
    target_row_count: int
    matched_rows: int
    mismatched_rows: int
    missing_in_target: int
    extra_in_target: int
    match_percentage: float
    
    # Detailed results
    column_differences: List[Dict]
    row_differences: List[Dict]
    schema_differences: List[Dict]
    
    # Report paths
    report_path: str
    detailed_report_path: str
    
    # Metadata
    partition_count: Optional[int] = None
    validation_strategy: Optional[str] = None
    configuration: Optional[Dict] = None

class ResultRepository:
    """Manage validation results with versioning and history"""
    
    def __init__(self, db_session):
        self.db_session = db_session
    
    def save_result(self, result: ValidationResult) -> str:
        """
        Save validation result to database
        Returns result_id
        """
        # Insert into results table
        query = """
            INSERT INTO validation_results (
                result_id, job_id, validation_type, source_table, target_table,
                status, execution_time_ms, timestamp, user_id,
                source_row_count, target_row_count, matched_rows, mismatched_rows,
                missing_in_target, extra_in_target, match_percentage,
                column_differences, row_differences, schema_differences,
                report_path, detailed_report_path,
                partition_count, validation_strategy, configuration
            ) VALUES (
                :result_id, :job_id, :validation_type, :source_table, :target_table,
                :status, :execution_time_ms, :timestamp, :user_id,
                :source_row_count, :target_row_count, :matched_rows, :mismatched_rows,
                :missing_in_target, :extra_in_target, :match_percentage,
                :column_differences, :row_differences, :schema_differences,
                :report_path, :detailed_report_path,
                :partition_count, :validation_strategy, :configuration
            )
        """
        
        self.db_session.execute(query, {
            "result_id": result.result_id,
            "job_id": result.job_id,
            "validation_type": result.validation_type,
            "source_table": result.source_table,
            "target_table": result.target_table,
            "status": result.status,
            "execution_time_ms": result.execution_time_ms,
            "timestamp": result.timestamp,
            "user_id": result.user_id,
            "source_row_count": result.source_row_count,
            "target_row_count": result.target_row_count,
            "matched_rows": result.matched_rows,
            "mismatched_rows": result.mismatched_rows,
            "missing_in_target": result.missing_in_target,
            "extra_in_target": result.extra_in_target,
            "match_percentage": result.match_percentage,
            "column_differences": json.dumps(result.column_differences),
            "row_differences": json.dumps(result.row_differences),
            "schema_differences": json.dumps(result.schema_differences),
            "report_path": result.report_path,
            "detailed_report_path": result.detailed_report_path,
            "partition_count": result.partition_count,
            "validation_strategy": result.validation_strategy,
            "configuration": json.dumps(result.configuration) if result.configuration else None
        })
        
        self.db_session.commit()
        return result.result_id
    
    def get_result(self, result_id: str) -> Optional[ValidationResult]:
        """Retrieve validation result by ID"""
        query = "SELECT * FROM validation_results WHERE result_id = :result_id"
        row = self.db_session.execute(query, {"result_id": result_id}).fetchone()
        
        if row:
            return self._row_to_result(row)
        return None
    
    def get_results_by_job(self, job_id: str) -> List[ValidationResult]:
        """Get all results for a job"""
        query = "SELECT * FROM validation_results WHERE job_id = :job_id ORDER BY timestamp DESC"
        rows = self.db_session.execute(query, {"job_id": job_id}).fetchall()
        return [self._row_to_result(row) for row in rows]
    
    def get_results_by_table(self, source_table: str, target_table: str, 
                            limit: int = 100) -> List[ValidationResult]:
        """Get validation history for table pair"""
        query = """
            SELECT * FROM validation_results 
            WHERE source_table = :source_table AND target_table = :target_table
            ORDER BY timestamp DESC
            LIMIT :limit
        """
        rows = self.db_session.execute(query, {
            "source_table": source_table,
            "target_table": target_table,
            "limit": limit
        }).fetchall()
        return [self._row_to_result(row) for row in rows]
    
    def get_results_by_user(self, user_id: str, limit: int = 100) -> List[ValidationResult]:
        """Get validation history for user"""
        query = """
            SELECT * FROM validation_results 
            WHERE user_id = :user_id
            ORDER BY timestamp DESC
            LIMIT :limit
        """
        rows = self.db_session.execute(query, {"user_id": user_id, "limit": limit}).fetchall()
        return [self._row_to_result(row) for row in rows]
    
    def search_results(self, filters: Dict[str, Any]) -> List[ValidationResult]:
        """
        Search results with filters
        
        filters = {
            "status": "FAIL",
            "validation_type": "large_table_parallel",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "min_match_percentage": 95.0
        }
        """
        where_clauses = []
        params = {}
        
        if "status" in filters:
            where_clauses.append("status = :status")
            params["status"] = filters["status"]
        
        if "validation_type" in filters:
            where_clauses.append("validation_type = :validation_type")
            params["validation_type"] = filters["validation_type"]
        
        if "start_date" in filters:
            where_clauses.append("timestamp >= :start_date")
            params["start_date"] = filters["start_date"]
        
        if "end_date" in filters:
            where_clauses.append("timestamp <= :end_date")
            params["end_date"] = filters["end_date"]
        
        if "min_match_percentage" in filters:
            where_clauses.append("match_percentage >= :min_match_percentage")
            params["min_match_percentage"] = filters["min_match_percentage"]
        
        where_clause = " AND ".join(where_clauses) if where_clauses else "1=1"
        query = f"SELECT * FROM validation_results WHERE {where_clause} ORDER BY timestamp DESC LIMIT 1000"
        
        rows = self.db_session.execute(query, params).fetchall()
        return [self._row_to_result(row) for row in rows]
    
    def _row_to_result(self, row) -> ValidationResult:
        """Convert database row to ValidationResult"""
        return ValidationResult(
            result_id=row.result_id,
            job_id=row.job_id,
            validation_type=row.validation_type,
            source_table=row.source_table,
            target_table=row.target_table,
            status=row.status,
            execution_time_ms=row.execution_time_ms,
            timestamp=row.timestamp,
            user_id=row.user_id,
            source_row_count=row.source_row_count,
            target_row_count=row.target_row_count,
            matched_rows=row.matched_rows,
            mismatched_rows=row.mismatched_rows,
            missing_in_target=row.missing_in_target,
            extra_in_target=row.extra_in_target,
            match_percentage=row.match_percentage,
            column_differences=json.loads(row.column_differences) if row.column_differences else [],
            row_differences=json.loads(row.row_differences) if row.row_differences else [],
            schema_differences=json.loads(row.schema_differences) if row.schema_differences else [],
            report_path=row.report_path,
            detailed_report_path=row.detailed_report_path,
            partition_count=row.partition_count,
            validation_strategy=row.validation_strategy,
            configuration=json.loads(row.configuration) if row.configuration else None
        )
```

## 10.2 Versioning and Snapshots

### 10.2.1 Result Versioning

```python
@dataclass
class ResultSnapshot:
    snapshot_id: str
    result_id: str
    version: int
    timestamp: datetime
    user_id: str
    change_type: str  # CREATED, UPDATED, DELETED
    previous_version: Optional[int]
    result_data: Dict
    comment: Optional[str]

class ResultVersionManager:
    """Manage result versioning and snapshots"""
    
    def __init__(self, db_session):
        self.db_session = db_session
    
    def create_snapshot(self, result: ValidationResult, user_id: str, 
                       change_type: str, comment: Optional[str] = None) -> str:
        """
        Create snapshot of result
        Useful for tracking changes, auditing, and rollback
        """
        # Get current version
        current_version = self._get_latest_version(result.result_id)
        new_version = current_version + 1
        
        snapshot_id = str(uuid.uuid4())
        
        query = """
            INSERT INTO result_snapshots (
                snapshot_id, result_id, version, timestamp, user_id,
                change_type, previous_version, result_data, comment
            ) VALUES (
                :snapshot_id, :result_id, :version, :timestamp, :user_id,
                :change_type, :previous_version, :result_data, :comment
            )
        """
        
        self.db_session.execute(query, {
            "snapshot_id": snapshot_id,
            "result_id": result.result_id,
            "version": new_version,
            "timestamp": datetime.utcnow(),
            "user_id": user_id,
            "change_type": change_type,
            "previous_version": current_version if current_version > 0 else None,
            "result_data": json.dumps(asdict(result)),
            "comment": comment
        })
        
        self.db_session.commit()
        return snapshot_id
    
    def get_snapshot(self, snapshot_id: str) -> Optional[ResultSnapshot]:
        """Get specific snapshot"""
        query = "SELECT * FROM result_snapshots WHERE snapshot_id = :snapshot_id"
        row = self.db_session.execute(query, {"snapshot_id": snapshot_id}).fetchone()
        
        if row:
            return ResultSnapshot(
                snapshot_id=row.snapshot_id,
                result_id=row.result_id,
                version=row.version,
                timestamp=row.timestamp,
                user_id=row.user_id,
                change_type=row.change_type,
                previous_version=row.previous_version,
                result_data=json.loads(row.result_data),
                comment=row.comment
            )
        return None
    
    def get_version_history(self, result_id: str) -> List[ResultSnapshot]:
        """Get complete version history for result"""
        query = """
            SELECT * FROM result_snapshots 
            WHERE result_id = :result_id 
            ORDER BY version DESC
        """
        rows = self.db_session.execute(query, {"result_id": result_id}).fetchall()
        
        snapshots = []
        for row in rows:
            snapshots.append(ResultSnapshot(
                snapshot_id=row.snapshot_id,
                result_id=row.result_id,
                version=row.version,
                timestamp=row.timestamp,
                user_id=row.user_id,
                change_type=row.change_type,
                previous_version=row.previous_version,
                result_data=json.loads(row.result_data),
                comment=row.comment
            ))
        
        return snapshots
    
    def compare_versions(self, result_id: str, version1: int, version2: int) -> Dict:
        """
        Compare two versions of a result
        Returns dictionary of differences
        """
        snapshot1 = self._get_snapshot_by_version(result_id, version1)
        snapshot2 = self._get_snapshot_by_version(result_id, version2)
        
        if not snapshot1 or not snapshot2:
            raise ValueError("One or both versions not found")
        
        data1 = snapshot1.result_data
        data2 = snapshot2.result_data
        
        differences = {}
        
        # Compare key metrics
        for key in ["matched_rows", "mismatched_rows", "missing_in_target", "extra_in_target", "match_percentage"]:
            if data1.get(key) != data2.get(key):
                differences[key] = {
                    "version1": data1.get(key),
                    "version2": data2.get(key),
                    "change": data2.get(key) - data1.get(key) if isinstance(data1.get(key), (int, float)) else None
                }
        
        return {
            "result_id": result_id,
            "version1": version1,
            "version2": version2,
            "differences": differences,
            "timestamp1": snapshot1.timestamp,
            "timestamp2": snapshot2.timestamp
        }
    
    def _get_latest_version(self, result_id: str) -> int:
        """Get latest version number for result"""
        query = "SELECT MAX(version) FROM result_snapshots WHERE result_id = :result_id"
        result = self.db_session.execute(query, {"result_id": result_id}).fetchone()
        return result[0] if result[0] else 0
    
    def _get_snapshot_by_version(self, result_id: str, version: int) -> Optional[ResultSnapshot]:
        """Get snapshot by version number"""
        query = """
            SELECT * FROM result_snapshots 
            WHERE result_id = :result_id AND version = :version
        """
        row = self.db_session.execute(query, {
            "result_id": result_id,
            "version": version
        }).fetchone()
        
        if row:
            return ResultSnapshot(
                snapshot_id=row.snapshot_id,
                result_id=row.result_id,
                version=row.version,
                timestamp=row.timestamp,
                user_id=row.user_id,
                change_type=row.change_type,
                previous_version=row.previous_version,
                result_data=json.loads(row.result_data),
                comment=row.comment
            )
        return None
```

## 10.3 Data Retention and Archival

### 10.3.1 Retention Policy Manager

```python
from enum import Enum

class RetentionPeriod(Enum):
    DAYS_7 = 7
    DAYS_30 = 30
    DAYS_90 = 90
    DAYS_180 = 180
    DAYS_365 = 365
    FOREVER = -1

@dataclass
class RetentionPolicy:
    policy_id: str
    name: str
    retention_period: RetentionPeriod
    archive_enabled: bool
    archive_storage: str  # "s3", "azure_blob", "local"
    apply_to: str  # "all", "validation_type:X", "status:FAIL"
    created_by: str
    created_at: datetime

class RetentionPolicyManager:
    """Manage data retention and archival policies"""
    
    def __init__(self, db_session, storage_backend):
        self.db_session = db_session
        self.storage_backend = storage_backend
        self.default_retention = RetentionPeriod.DAYS_90
    
    def apply_retention_policies(self):
        """
        Apply retention policies
        - Delete expired results
        - Archive results before deletion
        - Clean up orphaned reports
        """
        policies = self._get_active_policies()
        
        for policy in policies:
            if policy.retention_period == RetentionPeriod.FOREVER:
                continue
            
            # Find expired results
            cutoff_date = datetime.utcnow() - timedelta(days=policy.retention_period.value)
            expired_results = self._find_expired_results(cutoff_date, policy.apply_to)
            
            print(f"Found {len(expired_results)} expired results for policy {policy.name}")
            
            for result in expired_results:
                # Archive if enabled
                if policy.archive_enabled:
                    self._archive_result(result, policy.archive_storage)
                
                # Delete from database
                self._delete_result(result.result_id)
    
    def _find_expired_results(self, cutoff_date: datetime, filter_criteria: str) -> List[ValidationResult]:
        """Find results older than cutoff date"""
        query = f"""
            SELECT * FROM validation_results 
            WHERE timestamp < :cutoff_date
        """
        
        # Add filter criteria
        if filter_criteria != "all":
            if "validation_type:" in filter_criteria:
                validation_type = filter_criteria.split(":")[1]
                query += f" AND validation_type = '{validation_type}'"
            elif "status:" in filter_criteria:
                status = filter_criteria.split(":")[1]
                query += f" AND status = '{status}'"
        
        query += " ORDER BY timestamp ASC LIMIT 1000"  # Process in batches
        
        rows = self.db_session.execute(query, {"cutoff_date": cutoff_date}).fetchall()
        
        # Convert to ValidationResult objects
        results = []
        for row in rows:
            # Simplified conversion
            results.append(row)
        
        return results
    
    def _archive_result(self, result, storage_type: str):
        """Archive result to external storage"""
        archive_data = {
            "result": asdict(result),
            "archived_at": datetime.utcnow().isoformat(),
            "archive_reason": "retention_policy"
        }
        
        archive_key = f"archives/{result.result_id}.json"
        
        if storage_type == "s3":
            self.storage_backend.upload_to_s3(
                json.dumps(archive_data),
                archive_key
            )
        elif storage_type == "azure_blob":
            self.storage_backend.upload_to_azure(
                json.dumps(archive_data),
                archive_key
            )
        else:
            # Local filesystem
            archive_path = f"./archives/{result.result_id}.json"
            with open(archive_path, 'w') as f:
                json.dump(archive_data, f, indent=2)
        
        print(f"Archived result {result.result_id} to {storage_type}")
    
    def _delete_result(self, result_id: str):
        """Delete result from database"""
        # Delete snapshots first
        self.db_session.execute(
            "DELETE FROM result_snapshots WHERE result_id = :result_id",
            {"result_id": result_id}
        )
        
        # Delete result
        self.db_session.execute(
            "DELETE FROM validation_results WHERE result_id = :result_id",
            {"result_id": result_id}
        )
        
        self.db_session.commit()
        print(f"Deleted result {result_id}")
    
    def restore_from_archive(self, result_id: str, storage_type: str) -> ValidationResult:
        """Restore archived result"""
        archive_key = f"archives/{result_id}.json"
        
        if storage_type == "s3":
            archive_data = self.storage_backend.download_from_s3(archive_key)
        elif storage_type == "azure_blob":
            archive_data = self.storage_backend.download_from_azure(archive_key)
        else:
            archive_path = f"./archives/{result_id}.json"
            with open(archive_path, 'r') as f:
                archive_data = json.load(f)
        
        # Restore to database
        result_data = archive_data["result"]
        # Insert back into validation_results table
        # ... (implementation details)
        
        return result_data
```

## 10.4 Execution History and Comparison

### 10.4.1 Execution History Tracker

```python
class ExecutionHistoryTracker:
    """Track execution history and trends"""
    
    def __init__(self, result_repository: ResultRepository):
        self.result_repository = result_repository
    
    def get_execution_history(self, source_table: str, target_table: str,
                             days: int = 30) -> List[Dict]:
        """
        Get execution history for table pair
        Returns time-series data for trending
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        results = self.result_repository.search_results({
            "start_date": start_date,
            "source_table": source_table,
            "target_table": target_table
        })
        
        history = []
        for result in results:
            history.append({
                "timestamp": result.timestamp,
                "status": result.status,
                "match_percentage": result.match_percentage,
                "execution_time_ms": result.execution_time_ms,
                "mismatched_rows": result.mismatched_rows
            })
        
        return sorted(history, key=lambda x: x["timestamp"])
    
    def compare_executions(self, result_id1: str, result_id2: str) -> Dict:
        """
        Compare two validation executions
        Useful for understanding what changed between runs
        """
        result1 = self.result_repository.get_result(result_id1)
        result2 = self.result_repository.get_result(result_id2)
        
        if not result1 or not result2:
            raise ValueError("One or both results not found")
        
        comparison = {
            "result_id1": result_id1,
            "result_id2": result_id2,
            "timestamp1": result1.timestamp,
            "timestamp2": result2.timestamp,
            "time_difference": (result2.timestamp - result1.timestamp).total_seconds(),
            
            "metrics_comparison": {
                "match_percentage": {
                    "result1": result1.match_percentage,
                    "result2": result2.match_percentage,
                    "change": result2.match_percentage - result1.match_percentage
                },
                "mismatched_rows": {
                    "result1": result1.mismatched_rows,
                    "result2": result2.mismatched_rows,
                    "change": result2.mismatched_rows - result1.mismatched_rows
                },
                "execution_time": {
                    "result1": result1.execution_time_ms,
                    "result2": result2.execution_time_ms,
                    "change_percentage": ((result2.execution_time_ms - result1.execution_time_ms) / result1.execution_time_ms * 100) if result1.execution_time_ms > 0 else 0
                }
            },
            
            "status_change": {
                "result1": result1.status,
                "result2": result2.status,
                "changed": result1.status != result2.status
            }
        }
        
        return comparison
    
    def get_trend_analysis(self, source_table: str, target_table: str, days: int = 90) -> Dict:
        """
        Analyze trends over time
        - Match percentage trend
        - Execution time trend
        - Failure rate
        - Data growth rate
        """
        history = self.get_execution_history(source_table, target_table, days)
        
        if not history:
            return {"error": "No historical data found"}
        
        # Calculate trends
        match_percentages = [h["match_percentage"] for h in history]
        execution_times = [h["execution_time_ms"] for h in history]
        
        import numpy as np
        
        # Linear regression for trend
        x = np.arange(len(match_percentages))
        match_trend = np.polyfit(x, match_percentages, 1)[0]  # Slope
        time_trend = np.polyfit(x, execution_times, 1)[0]
        
        # Failure analysis
        failures = [h for h in history if h["status"] == "FAIL"]
        failure_rate = len(failures) / len(history) * 100
        
        return {
            "period_days": days,
            "total_executions": len(history),
            "match_percentage": {
                "current": match_percentages[-1],
                "average": np.mean(match_percentages),
                "min": np.min(match_percentages),
                "max": np.max(match_percentages),
                "trend": "improving" if match_trend > 0 else "degrading",
                "trend_slope": match_trend
            },
            "execution_time": {
                "current_ms": execution_times[-1],
                "average_ms": np.mean(execution_times),
                "min_ms": np.min(execution_times),
                "max_ms": np.max(execution_times),
                "trend": "increasing" if time_trend > 0 else "decreasing",
                "trend_slope": time_trend
            },
            "reliability": {
                "total_failures": len(failures),
                "failure_rate_percentage": failure_rate,
                "last_failure": failures[-1]["timestamp"] if failures else None
            }
        }
```

---

<a name="section-11-reporting-and-analytics"></a>
# SECTION 11 – REPORTING AND ANALYTICS

## 11.1 Report Generation

### 11.1.1 Excel Report Generator

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.utils.dataframe import dataframe_to_rows

class ExcelReportGenerator:
    """Generate comprehensive Excel reports"""
    
    def __init__(self):
        self.wb = None
    
    def generate_validation_report(self, result: ValidationResult, 
                                  output_path: str) -> str:
        """
        Generate multi-sheet Excel report
        
        Sheets:
        1. Executive Summary
        2. Detailed Metrics
        3. Column Differences
        4. Row Mismatches
        5. Schema Comparison
        6. Trend Analysis
        7. Recommendations
        """
        self.wb = Workbook()
        
        # Remove default sheet
        if "Sheet" in self.wb.sheetnames:
            self.wb.remove(self.wb["Sheet"])
        
        # Create sheets
        self._create_executive_summary(result)
        self._create_detailed_metrics(result)
        self._create_column_differences(result)
        self._create_row_mismatches(result)
        self._create_schema_comparison(result)
        self._create_trend_analysis(result)
        self._create_recommendations(result)
        
        # Save workbook
        self.wb.save(output_path)
        return output_path
    
    def _create_executive_summary(self, result: ValidationResult):
        """Create executive summary sheet"""
        ws = self.wb.create_sheet("Executive Summary", 0)
        
        # Title
        ws['A1'] = "Data Validation Report"
        ws['A1'].font = Font(size=18, bold=True)
        ws.merge_cells('A1:D1')
        
        # Validation Details
        ws['A3'] = "Validation Details"
        ws['A3'].font = Font(size=14, bold=True)
        
        details = [
            ["Source Table:", result.source_table],
            ["Target Table:", result.target_table],
            ["Validation Type:", result.validation_type],
            ["Execution Time:", f"{result.execution_time_ms / 1000:.2f} seconds"],
            ["Timestamp:", result.timestamp.strftime("%Y-%m-%d %H:%M:%S")],
            ["Status:", result.status]
        ]
        
        for row_idx, (label, value) in enumerate(details, start=4):
            ws.cell(row=row_idx, column=1, value=label).font = Font(bold=True)
            ws.cell(row=row_idx, column=2, value=value)
        
        # Metrics Summary
        ws['A11'] = "Validation Metrics"
        ws['A11'].font = Font(size=14, bold=True)
        
        # Create metrics table
        metrics_data = [
            ["Metric", "Value", "Percentage"],
            ["Source Rows", result.source_row_count, ""],
            ["Target Rows", result.target_row_count, ""],
            ["Matched Rows", result.matched_rows, f"{result.match_percentage:.2f}%"],
            ["Mismatched Rows", result.mismatched_rows, f"{100 - result.match_percentage:.2f}%"],
            ["Missing in Target", result.missing_in_target, ""],
            ["Extra in Target", result.extra_in_target, ""]
        ]
        
        for row_idx, row_data in enumerate(metrics_data, start=12):
            for col_idx, cell_value in enumerate(row_data, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=cell_value)
                if row_idx == 12:  # Header row
                    cell.font = Font(bold=True)
                    cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                    cell.font = Font(bold=True, color="FFFFFF")
        
        # Add pie chart for match vs mismatch
        pie = PieChart()
        labels = Reference(ws, min_col=1, min_row=15, max_row=16)
        data = Reference(ws, min_col=2, min_row=14, max_row=16)
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(labels)
        pie.title = "Match vs Mismatch"
        ws.add_chart(pie, "E12")
        
        # Overall Status
        ws['A20'] = "Overall Status:"
        ws['A20'].font = Font(size=14, bold=True)
        ws['B20'] = result.status
        ws['B20'].font = Font(size=14, bold=True)
        
        if result.status == "PASS":
            ws['B20'].font = Font(size=14, bold=True, color="008000")
        else:
            ws['B20'].font = Font(size=14, bold=True, color="FF0000")
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 15
    
    def _create_detailed_metrics(self, result: ValidationResult):
        """Create detailed metrics sheet"""
        ws = self.wb.create_sheet("Detailed Metrics")
        
        # Add detailed metrics...
        # (Implementation similar to above)
    
    def _create_column_differences(self, result: ValidationResult):
        """Create column differences sheet"""
        ws = self.wb.create_sheet("Column Differences")
        
        if not result.column_differences:
            ws['A1'] = "No column differences found"
            return
        
        headers = ["Column Name", "Source Type", "Target Type", "Issue Type", "Description"]
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
        
        for row_idx, diff in enumerate(result.column_differences, start=2):
            ws.cell(row=row_idx, column=1, value=diff.get("column_name"))
            ws.cell(row=row_idx, column=2, value=diff.get("source_type"))
            ws.cell(row=row_idx, column=3, value=diff.get("target_type"))
            ws.cell(row=row_idx, column=4, value=diff.get("issue_type"))
            ws.cell(row=row_idx, column=5, value=diff.get("description"))
    
    def _create_row_mismatches(self, result: ValidationResult):
        """Create row mismatches sheet (limited to first 10,000)"""
        ws = self.wb.create_sheet("Row Mismatches")
        
        if not result.row_differences:
            ws['A1'] = "No row mismatches found"
            return
        
        # Limit to first 10,000 rows
        row_diffs = result.row_differences[:10000]
        
        # Add note if truncated
        if len(result.row_differences) > 10000:
            ws['A1'] = f"Showing first 10,000 of {len(result.row_differences)} mismatches"
            ws['A1'].font = Font(italic=True, color="FF0000")
            start_row = 3
        else:
            start_row = 1
        
        # Headers
        headers = ["Row ID", "Column", "Source Value", "Target Value", "Difference"]
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=start_row, column=col_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
        
        for row_idx, diff in enumerate(row_diffs, start=start_row + 1):
            ws.cell(row=row_idx, column=1, value=diff.get("row_id"))
            ws.cell(row=row_idx, column=2, value=diff.get("column"))
            ws.cell(row=row_idx, column=3, value=diff.get("source_value"))
            ws.cell(row=row_idx, column=4, value=diff.get("target_value"))
            ws.cell(row=row_idx, column=5, value=diff.get("difference"))
    
    def _create_schema_comparison(self, result: ValidationResult):
        """Create schema comparison sheet"""
        ws = self.wb.create_sheet("Schema Comparison")
        # Implementation...
    
    def _create_trend_analysis(self, result: ValidationResult):
        """Create trend analysis sheet"""
        ws = self.wb.create_sheet("Trend Analysis")
        # Implementation...
    
    def _create_recommendations(self, result: ValidationResult):
        """Create recommendations sheet"""
        ws = self.wb.create_sheet("Recommendations")
        
        ws['A1'] = "Recommendations"
        ws['A1'].font = Font(size=16, bold=True)
        
        recommendations = []
        
        if result.match_percentage < 100:
            recommendations.append({
                "priority": "HIGH",
                "category": "Data Quality",
                "recommendation": f"Address {result.mismatched_rows} mismatched rows",
                "action": "Review row-level differences and fix data issues"
            })
        
        if result.missing_in_target > 0:
            recommendations.append({
                "priority": "HIGH",
                "category": "Data Completeness",
                "recommendation": f"{result.missing_in_target} rows missing in target",
                "action": "Investigate ETL/migration process"
            })
        
        if result.execution_time_ms > 300000:  # >5 minutes
            recommendations.append({
                "priority": "MEDIUM",
                "category": "Performance",
                "recommendation": "Validation execution time is high",
                "action": "Consider partitioning strategy or indexing improvements"
            })
        
        if result.column_differences:
            recommendations.append({
                "priority": "HIGH",
                "category": "Schema",
                "recommendation": f"{len(result.column_differences)} schema differences found",
                "action": "Review and align schema definitions"
            })
        
        # Add recommendations to sheet
        headers = ["Priority", "Category", "Recommendation", "Suggested Action"]
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=3, column=col_idx, value=header)
            cell.font = Font(bold=True)
        
        for row_idx, rec in enumerate(recommendations, start=4):
            ws.cell(row=row_idx, column=1, value=rec["priority"])
            ws.cell(row=row_idx, column=2, value=rec["category"])
            ws.cell(row=row_idx, column=3, value=rec["recommendation"])
            ws.cell(row=row_idx, column=4, value=rec["action"])
            
            # Color code by priority
            if rec["priority"] == "HIGH":
                ws.cell(row=row_idx, column=1).font = Font(color="FF0000", bold=True)
            elif rec["priority"] == "MEDIUM":
                ws.cell(row=row_idx, column=1).font = Font(color="FFA500", bold=True)
```

### 11.1.2 PDF Report Generator

```python
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart

class PDFReportGenerator:
    """Generate PDF reports"""
    
    def generate_executive_report(self, result: ValidationResult, output_path: str) -> str:
        """
        Generate executive PDF report
        Concise, high-level summary for management
        """
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30
        )
        story.append(Paragraph("Data Validation Executive Report", title_style))
        story.append(Spacer(1, 0.2 * inch))
        
        # Executive Summary
        summary_data = [
            ["Source Table:", result.source_table],
            ["Target Table:", result.target_table],
            ["Validation Date:", result.timestamp.strftime("%B %d, %Y")],
            ["Status:", result.status],
            ["Match Percentage:", f"{result.match_percentage:.2f}%"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 4*inch])
        summary_table.setStyle(TableStyle([
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONT', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Key Metrics
        story.append(Paragraph("Key Metrics", styles['Heading2']))
        
        metrics_data = [
            ['Metric', 'Count', 'Percentage'],
            ['Total Source Rows', f"{result.source_row_count:,}", '100%'],
            ['Matched Rows', f"{result.matched_rows:,}", f"{result.match_percentage:.2f}%"],
            ['Mismatched Rows', f"{result.mismatched_rows:,}", f"{100 - result.match_percentage:.2f}%"],
            ['Missing in Target', f"{result.missing_in_target:,}", ''],
            ['Extra in Target', f"{result.extra_in_target:,}", ''],
        ]
        
        metrics_table = Table(metrics_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#366092')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(metrics_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Pie chart
        drawing = Drawing(400, 200)
        pie = Pie()
        pie.x = 150
        pie.y = 65
        pie.data = [result.matched_rows, result.mismatched_rows]
        pie.labels = ['Matched', 'Mismatched']
        pie.slices[0].fillColor = colors.HexColor('#4CAF50')
        pie.slices[1].fillColor = colors.HexColor('#F44336')
        drawing.add(pie)
        story.append(drawing)
        
        # Build PDF
        doc.build(story)
        return output_path
```

## 11.2 Dashboard Analytics

### 11.2.1 Analytics Service

```python
class AnalyticsService:
    """Provide analytics and insights"""
    
    def __init__(self, result_repository: ResultRepository):
        self.result_repository = result_repository
    
    def get_dashboard_metrics(self, time_period: str = "7d") -> Dict:
        """
        Get metrics for dashboard
        
        Args:
            time_period: "1d", "7d", "30d", "90d"
        """
        # Parse time period
        days = int(time_period[:-1])
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get all results in period
        results = self.result_repository.search_results({"start_date": start_date})
        
        # Calculate metrics
        total_validations = len(results)
        successful_validations = len([r for r in results if r.status == "PASS"])
        failed_validations = len([r for r in results if r.status == "FAIL"])
        warning_validations = len([r for r in results if r.status == "WARNING"])
        
        avg_match_percentage = np.mean([r.match_percentage for r in results]) if results else 0
        avg_execution_time = np.mean([r.execution_time_ms for r in results]) if results else 0
        
        total_rows_validated = sum(r.source_row_count for r in results)
        
        # Group by validation type
        by_type = {}
        for result in results:
            if result.validation_type not in by_type:
                by_type[result.validation_type] = 0
            by_type[result.validation_type] += 1
        
        # Group by date for trending
        by_date = {}
        for result in results:
            date_key = result.timestamp.date().isoformat()
            if date_key not in by_date:
                by_date[date_key] = {"total": 0, "pass": 0, "fail": 0}
            by_date[date_key]["total"] += 1
            if result.status == "PASS":
                by_date[date_key]["pass"] += 1
            else:
                by_date[date_key]["fail"] += 1
        
        return {
            "period": time_period,
            "summary": {
                "total_validations": total_validations,
                "successful": successful_validations,
                "failed": failed_validations,
                "warnings": warning_validations,
                "success_rate": (successful_validations / total_validations * 100) if total_validations > 0 else 0,
                "avg_match_percentage": round(avg_match_percentage, 2),
                "avg_execution_time_ms": round(avg_execution_time, 2),
                "total_rows_validated": total_rows_validated
            },
            "by_type": by_type,
            "by_date": by_date
        }
    
    def get_data_quality_score(self, source_table: str, target_table: str) -> Dict:
        """
        Calculate data quality score based on recent validations
        
        Score components:
        - Completeness (missing rows)
        - Accuracy (mismatched values)
        - Consistency (schema differences)
        - Timeliness (execution frequency)
        """
        # Get recent validations (last 30 days)
        results = self.result_repository.get_results_by_table(source_table, target_table, limit=30)
        
        if not results:
            return {"error": "No validation history"}
        
        # Completeness score (0-100)
        latest_result = results[0]
        completeness = (latest_result.source_row_count - latest_result.missing_in_target) / latest_result.source_row_count * 100 if latest_result.source_row_count > 0 else 0
        
        # Accuracy score (0-100)
        accuracy = latest_result.match_percentage
        
        # Consistency score (0-100)
        consistency = 100 - (len(latest_result.schema_differences) * 10)  # -10 points per schema diff
        consistency = max(0, consistency)
        
        # Timeliness score (0-100)
        last_validation_age = (datetime.utcnow() - latest_result.timestamp).days
        if last_validation_age <= 1:
            timeliness = 100
        elif last_validation_age <= 7:
            timeliness = 80
        elif last_validation_age <= 30:
            timeliness = 60
        else:
            timeliness = 40
        
        # Overall score (weighted average)
        overall_score = (completeness * 0.3 + accuracy * 0.4 + consistency * 0.2 + timeliness * 0.1)
        
        return {
            "source_table": source_table,
            "target_table": target_table,
            "overall_score": round(overall_score, 2),
            "grade": self._get_grade(overall_score),
            "components": {
                "completeness": round(completeness, 2),
                "accuracy": round(accuracy, 2),
                "consistency": round(consistency, 2),
                "timeliness": round(timeliness, 2)
            },
            "last_validated": latest_result.timestamp,
            "total_validations": len(results)
        }
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 95:
            return "A+"
        elif score >= 90:
            return "A"
        elif score >= 85:
            return "B+"
        elif score >= 80:
            return "B"
        elif score >= 75:
            return "C+"
        elif score >= 70:
            return "C"
        else:
            return "D"
```

---

<a name="section-12-ai-capabilities"></a>
# SECTION 12 – AI CAPABILITIES

## 12.1 AI-Powered Features Overview

### 12.1.1 AI Features Roadmap

```yaml
AI Capabilities:
  Phase 1 - Foundation:
    - Automatic column mapping
    - Data type inference
    - Schema similarity detection
    
  Phase 2 - Intelligence:
    - Validation rule generation
    - Anomaly detection
    - Relationship discovery
    
  Phase 3 - Advanced:
    - Predictive data quality
    - Root cause analysis
    - Intelligent test case generation
    
  Phase 4 - Autonomous:
    - Self-healing validations
    - Adaptive thresholds
    - Continuous learning
```

## 12.2 Automatic Validation Rule Generation

### 12.2.1 AI Rule Generator

```python
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pandas as pd
import numpy as np

class AIValidationRuleGenerator:
    """Generate validation rules using AI/ML"""
    
    def __init__(self):
        self.models = {}
    
    async def generate_rules_from_data(self, connector: BaseConnector, 
                                      schema: str, table: str,
                                      sample_size: int = 10000) -> List[Dict]:
        """
        Analyze data and generate validation rules
        
        Generated rules:
        - Range constraints (min/max values)
        - Pattern validations (regex patterns)
        - Null constraints
        - Uniqueness constraints
        - Referential integrity rules
        """
        # Get table metadata
        columns = await connector.get_columns(schema, table)
        
        # Sample data
        query = f"SELECT * FROM {schema}.{table} LIMIT {sample_size}"
        result = await connector.execute_query(query)
        df = pd.DataFrame(result.rows, columns=result.columns)
        
        rules = []
        
        for column in columns:
            col_name = column['column_name']
            data_type = column['data_type']
            
            if col_name not in df.columns:
                continue
            
            col_data = df[col_name]
            
            # Generate rules based on data type
            if data_type in ['NUMBER', 'INTEGER', 'BIGINT', 'NUMERIC', 'DECIMAL']:
                rules.extend(self._generate_numeric_rules(col_name, col_data))
            elif data_type in ['VARCHAR', 'VARCHAR2', 'TEXT', 'STRING']:
                rules.extend(self._generate_string_rules(col_name, col_data))
            elif data_type in ['DATE', 'TIMESTAMP', 'DATETIME']:
                rules.extend(self._generate_date_rules(col_name, col_data))
            
            # Generate null constraint rules
            if col_data.isnull().sum() == 0:
                rules.append({
                    "column": col_name,
                    "rule_type": "not_null",
                    "description": f"{col_name} should not contain null values",
                    "confidence": 1.0 if len(col_data) > 1000 else 0.8
                })
            
            # Generate uniqueness rules
            if col_data.nunique() == len(col_data):
                rules.append({
                    "column": col_name,
                    "rule_type": "unique",
                    "description": f"{col_name} should contain unique values",
                    "confidence": 1.0 if len(col_data) > 1000 else 0.8
                })
        
        return rules
    
    def _generate_numeric_rules(self, col_name: str, data: pd.Series) -> List[Dict]:
        """Generate rules for numeric columns"""
        rules = []
        
        # Remove nulls for analysis
        clean_data = data.dropna()
        
        if len(clean_data) == 0:
            return rules
        
        # Range rules (min/max)
        min_val = clean_data.min()
        max_val = clean_data.max()
        mean_val = clean_data.mean()
        std_val = clean_data.std()
        
        # Reasonable range (mean ± 3*std)
        lower_bound = mean_val - 3 * std_val
        upper_bound = mean_val + 3 * std_val
        
        rules.append({
            "column": col_name,
            "rule_type": "range",
            "min_value": float(min_val),
            "max_value": float(max_val),
            "description": f"{col_name} should be between {min_val} and {max_val}",
            "confidence": 0.95
        })
        
        rules.append({
            "column": col_name,
            "rule_type": "statistical_range",
            "min_value": float(lower_bound),
            "max_value": float(upper_bound),
            "description": f"{col_name} should typically be between {lower_bound:.2f} and {upper_bound:.2f} (3σ)",
            "confidence": 0.85
        })
        
        # Check for positive-only values
        if (clean_data >= 0).all():
            rules.append({
                "column": col_name,
                "rule_type": "positive",
                "description": f"{col_name} should be positive",
                "confidence": 1.0
            })
        
        return rules
    
    def _generate_string_rules(self, col_name: str, data: pd.Series) -> List[Dict]:
        """Generate rules for string columns"""
        rules = []
        
        clean_data = data.dropna()
        
        if len(clean_data) == 0:
            return rules
        
        # Length constraints
        min_len = clean_data.str.len().min()
        max_len = clean_data.str.len().max()
        avg_len = clean_data.str.len().mean()
        
        rules.append({
            "column": col_name,
            "rule_type": "length",
            "min_length": int(min_len),
            "max_length": int(max_len),
            "avg_length": float(avg_len),
            "description": f"{col_name} length should be between {min_len} and {max_len} characters",
            "confidence": 0.9
        })
        
        # Pattern detection (email, phone, etc.)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        phone_pattern = r'^\d{3}[-.]?\d{3}[-.]?\d{4}$'
        
        email_matches = clean_data.str.match(email_pattern).sum()
        if email_matches / len(clean_data) > 0.9:
            rules.append({
                "column": col_name,
                "rule_type": "pattern",
                "pattern": email_pattern,
                "description": f"{col_name} should match email format",
                "confidence": 0.95
            })
        
        phone_matches = clean_data.str.match(phone_pattern).sum()
        if phone_matches / len(clean_data) > 0.9:
            rules.append({
                "column": col_name,
                "rule_type": "pattern",
                "pattern": phone_pattern,
                "description": f"{col_name} should match phone format",
                "confidence": 0.95
            })
        
        # Categorical detection (if cardinality is low)
        unique_count = clean_data.nunique()
        if unique_count <= 50:  # Likely categorical
            categories = clean_data.unique().tolist()
            rules.append({
                "column": col_name,
                "rule_type": "categorical",
                "allowed_values": categories,
                "description": f"{col_name} should be one of {unique_count} predefined values",
                "confidence": 0.9 if unique_count <= 20 else 0.7
            })
        
        return rules
    
    def _generate_date_rules(self, col_name: str, data: pd.Series) -> List[Dict]:
        """Generate rules for date columns"""
        rules = []
        
        clean_data = pd.to_datetime(data.dropna(), errors='coerce')
        
        if len(clean_data) == 0:
            return rules
        
        min_date = clean_data.min()
        max_date = clean_data.max()
        
        rules.append({
            "column": col_name,
            "rule_type": "date_range",
            "min_date": min_date.isoformat(),
            "max_date": max_date.isoformat(),
            "description": f"{col_name} should be between {min_date.date()} and {max_date.date()}",
            "confidence": 0.9
        })
        
        # Check if dates are in the future
        now = pd.Timestamp.now()
        if (clean_data <= now).all():
            rules.append({
                "column": col_name,
                "rule_type": "past_date",
                "description": f"{col_name} should not be in the future",
                "confidence": 1.0
            })
        
        return rules
```

## 12.3 Anomaly Detection

### 12.3.1 Anomaly Detector

```python
class AnomalyDetector:
    """Detect anomalies in validation results"""
    
    def __init__(self):
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
    
    def detect_anomalies_in_validation(self, historical_results: List[ValidationResult]) -> List[Dict]:
        """
        Detect anomalous validation results
        Uses Isolation Forest algorithm
        """
        if len(historical_results) < 10:
            return []
        
        # Extract features
        features = []
        for result in historical_results:
            features.append([
                result.match_percentage,
                result.execution_time_ms,
                result.mismatched_rows,
                result.missing_in_target,
                result.extra_in_target
            ])
        
        X = np.array(features)
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model and predict
        predictions = self.isolation_forest.fit_predict(X_scaled)
        
        # Identify anomalies (prediction = -1)
        anomalies = []
        for idx, prediction in enumerate(predictions):
            if prediction == -1:
                result = historical_results[idx]
                anomalies.append({
                    "result_id": result.result_id,
                    "timestamp": result.timestamp,
                    "anomaly_score": self.isolation_forest.score_samples(X_scaled[idx].reshape(1, -1))[0],
                    "metrics": {
                        "match_percentage": result.match_percentage,
                        "execution_time_ms": result.execution_time_ms,
                        "mismatched_rows": result.mismatched_rows
                    },
                    "reason": self._explain_anomaly(result, historical_results)
                })
        
        return anomalies
    
    def _explain_anomaly(self, anomalous_result: ValidationResult, 
                        all_results: List[ValidationResult]) -> str:
        """Explain why result is anomalous"""
        avg_match_pct = np.mean([r.match_percentage for r in all_results])
        avg_exec_time = np.mean([r.execution_time_ms for r in all_results])
        
        reasons = []
        
        if abs(anomalous_result.match_percentage - avg_match_pct) > 10:
            reasons.append(f"Match percentage ({anomalous_result.match_percentage:.2f}%) significantly different from average ({avg_match_pct:.2f}%)")
        
        if abs(anomalous_result.execution_time_ms - avg_exec_time) > avg_exec_time * 0.5:
            reasons.append(f"Execution time ({anomalous_result.execution_time_ms:.0f}ms) significantly different from average ({avg_exec_time:.0f}ms)")
        
        if anomalous_result.mismatched_rows > 0 and all([r.mismatched_rows == 0 for r in all_results if r.result_id != anomalous_result.result_id]):
            reasons.append(f"First occurrence of mismatched rows ({anomalous_result.mismatched_rows})")
        
        return "; ".join(reasons) if reasons else "Statistical outlier detected"
```

This is Part 5 covering Result Management, Reporting & Analytics, and AI Capabilities. Should I continue with Part 6 (the final sections)?