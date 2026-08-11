"""
Validation Models - Data structures for validation jobs, results, and configurations
Pydantic models for type safety and validation

🟢 GREEN PHASE: Implementation to pass tests
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, validator
import uuid


class ValidationJob(BaseModel):
    """
    Validation Job - Represents a data validation task

    Example:
        job = ValidationJob(
            name="Employee Data Validation",
            source_type="oracle",
            target_type="postgresql",
            source_config={"host": "localhost", "database": "source_db"},
            target_config={"host": "localhost", "database": "target_db"}
        )
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    source_type: str
    target_type: str
    source_config: Optional[Dict[str, Any]] = None
    target_config: Optional[Dict[str, Any]] = None
    status: str = "pending"  # pending, running, completed, failed
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    created_by: Optional[str] = None
    description: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()


class ValidationResult(BaseModel):
    """
    Validation Result - Stores results of a validation job

    Example:
        result = ValidationResult(
            job_id="job-123",
            status="PASS",
            total_rows_source=1000,
            total_rows_target=1000,
            matched_rows=1000,
            missing_rows=0,
            extra_rows=0
        )
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    status: str  # PASS, FAIL, WARNING
    total_rows_source: int = 0
    total_rows_target: int = 0
    matched_rows: int = 0
    missing_rows: int = 0
    extra_rows: int = 0
    matched_with_differences: int = 0
    match_rate_percent: float = 0.0

    # Column validation
    column_validation_status: Optional[str] = None  # PASS, WARNING, FAIL
    column_mismatches: int = 0

    # Detailed results
    differences: Optional[List[Dict[str, Any]]] = None
    position_mapping: Optional[Dict[int, int]] = None

    # Metadata
    execution_time_seconds: float = 0.0
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    @validator('match_rate_percent', always=True)
    def calculate_match_rate(cls, v, values):
        """Calculate match rate if not provided"""
        if v == 0.0 and 'total_rows_source' in values:
            total_source = values.get('total_rows_source', 0)
            matched = values.get('matched_rows', 0)
            if total_source > 0:
                return round((matched / total_source) * 100, 2)
        return v

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()


class DataSourceConfig(BaseModel):
    """
    Data Source Configuration - Configuration for source or target data

    Example:
        config = DataSourceConfig(
            source_type="oracle",
            connection_params={
                "host": "localhost",
                "port": 1521,
                "service_name": "ORCL",
                "user": "username",
                "password": "password"
            },
            table_name="EMPLOYEES",
            schema="HR"
        )
    """

    source_type: str  # oracle, postgresql, sqlserver, mysql, etc.
    connection_params: Dict[str, Any]
    table_name: Optional[str] = None
    schema: Optional[str] = None
    custom_query: Optional[str] = None
    columns: Optional[List[str]] = None  # Specific columns to validate
    where_clause: Optional[str] = None
    limit: Optional[int] = None

    @validator('source_type')
    def validate_source_type(cls, v):
        """Validate source type is not empty"""
        if not v or not v.strip():
            raise ValueError("source_type is required")
        return v.lower()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()


class ValidationConfig(BaseModel):
    """
    Validation Configuration - Settings for how validation should be performed

    Example:
        config = ValidationConfig(
            key_columns=["id", "employee_id"],
            case_sensitive_columns=True,
            ignore_columns=["updated_at", "modified_date"],
            row_matching_mode="order_independent"
        )
    """

    # Row matching configuration
    key_columns: Optional[List[str]] = None  # Columns to use as keys for matching
    row_matching_mode: str = "order_independent"  # order_independent, order_dependent

    # Column validation configuration
    case_sensitive_columns: bool = True  # Whether column names are case-sensitive
    ignore_columns: Optional[List[str]] = None  # Columns to exclude from validation

    # Data comparison configuration
    null_equals_null: bool = True  # Whether NULL == NULL
    trim_strings: bool = False  # Whether to trim string values
    ignore_whitespace: bool = False  # Whether to ignore whitespace differences

    # Tolerance configuration
    numeric_tolerance: float = 0.0  # Tolerance for numeric comparisons
    date_tolerance_seconds: int = 0  # Tolerance for date/time comparisons

    # Performance configuration
    batch_size: int = 1000  # Number of rows to process at once
    max_workers: int = 4  # Number of parallel workers

    # Reporting configuration
    include_position_mapping: bool = True  # Include row position mapping in results
    include_difference_details: bool = True  # Include detailed differences
    max_differences_reported: int = 100  # Maximum number of differences to report

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()


class ValidationJobRequest(BaseModel):
    """
    Validation Job Request - API request model for creating validation jobs

    Example:
        request = ValidationJobRequest(
            name="Employee Validation",
            source=DataSourceConfig(...),
            target=DataSourceConfig(...),
            config=ValidationConfig(...)
        )
    """

    name: str
    description: Optional[str] = None
    source: DataSourceConfig
    target: DataSourceConfig
    config: Optional[ValidationConfig] = Field(default_factory=ValidationConfig)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()


# ============================================================================
# FILE VALIDATION API MODELS (Phase 7 - Frontend UI)
# ============================================================================

from enum import Enum


class JobStatus(str, Enum):
    """Job status enum"""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FileValidationResponse(BaseModel):
    """Response when file validation job is created"""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Initial job status (queued)")
    message: str = Field(..., description="Human-readable status message")
    pairs_detected: Optional[int] = Field(None, description="Number of file pairs detected (batch only)")


class JobStatusResponse(BaseModel):
    """Response for job status queries"""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Current job status")
    progress: int = Field(0, ge=0, le=100, description="Progress percentage (0-100)")
    message: str = Field(..., description="Current status message")
    created_at: Optional[datetime] = Field(None, description="Job creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    error: Optional[str] = Field(None, description="Error message if failed")


class ValidationMetrics(BaseModel):
    """Validation metrics and statistics"""
    sheets_validated: int = Field(0, description="Number of sheets/tables validated")
    total_rows: int = Field(0, description="Total rows compared")
    identical_rows: int = Field(0, description="Number of identical rows")
    different_rows: int = Field(0, description="Number of different rows")
    match_percentage: float = Field(0.0, ge=0, le=100, description="Match percentage")
    missing_columns: int = Field(0, description="Number of missing columns in target")
    extra_columns: int = Field(0, description="Number of extra columns in target")


class DefectSummary(BaseModel):
    """Defect summary information"""
    primary_issue: str = Field(..., description="Primary issue identified")
    severity: str = Field(..., description="Severity level (HIGH, MEDIUM, LOW, CRITICAL)")
    impact: str = Field(..., description="Impact description")
    root_cause: Optional[str] = Field(None, description="Root cause analysis")
    affected_sheets: Optional[str] = Field(None, description="Sheets affected by defects")
    mismatch_reasons: List[str] = Field(default_factory=list, description="Reasons for data mismatches")
    missing_columns: List[str] = Field(default_factory=list, description="List of missing column names")
    action_items: List[str] = Field(default_factory=list, description="Action items for remediation")
    defect_template: Optional[str] = Field(None, description="Ready-to-use defect template text")


class RowDifference(BaseModel):
    """Individual row difference"""
    row_number: int = Field(..., description="Row number")
    column: str = Field(..., description="Column name")
    source_value: str = Field(..., description="Value in source")
    target_value: str = Field(..., description="Value in target")
    difference_type: str = Field(..., description="Type: data_diff, missing, extra")


class SheetResult(BaseModel):
    """Individual sheet/table validation result"""
    name: str = Field(..., description="Sheet or table name")
    pair_name: Optional[str] = Field(None, description="Report/pair name this sheet belongs to (for batch validation)")
    source_rows: int = Field(..., description="Number of rows in source")
    target_rows: int = Field(..., description="Number of rows in target")
    identical_rows: int = Field(..., description="Identical rows")
    different_rows: int = Field(..., description="Different rows")
    match_percentage: float = Field(..., description="Match percentage for this sheet")
    missing_columns: List[str] = Field(default_factory=list, description="Missing columns")
    extra_columns: List[str] = Field(default_factory=list, description="Extra columns")
    source_cols: int = Field(default=0, description="Number of columns in source")
    target_cols: int = Field(default=0, description="Number of columns in target")
    exact_match_cols: int = Field(default=0, description="Columns with exact match")
    warning_match_cols: int = Field(default=0, description="Columns with warning match")
    column_name_mismatches: int = Field(default=0, description="Column name mismatches (fuzzy matches like Year→booked_year)")
    column_name_differences: List[tuple] = Field(default_factory=list, description="List of column name differences [(source, target)]")
    missing_rows: int = Field(default=0, description="Rows missing in target")
    extra_rows: int = Field(default=0, description="Extra rows in target")
    sample_differences: List[RowDifference] = Field(default_factory=list, description="Sample of row differences (first 10)")


class JobResultResponse(BaseModel):
    """Response with complete validation results"""
    job_id: str = Field(..., description="Unique job identifier")
    status: str = Field(..., description="Job status (should be completed)")
    validation_type: str = Field(..., description="Type of validation (excel-single, pdf-batch, etc.)")

    # Metrics
    metrics: ValidationMetrics = Field(..., description="Overall validation metrics")

    # Sheet-level results
    sheet_results: List[SheetResult] = Field(default_factory=list, description="Per-sheet results")

    # Defect analysis
    defect_summary: Optional[DefectSummary] = Field(None, description="Defect analysis if available")

    # File paths
    report_path: str = Field(..., description="Path to generated Excel report")
    report_filename: str = Field(..., description="Filename of the report")

    # Timestamps
    created_at: datetime = Field(..., description="Job creation time")
    completed_at: Optional[datetime] = Field(None, description="Job completion time")
    duration_seconds: Optional[float] = Field(None, description="Total duration in seconds (includes file I/O)")
    processing_seconds: Optional[float] = Field(None, description="Actual processing time (validation only)")

    # Query validation (OPTIONAL - new feature)
    custom_query: Optional[str] = Field(None, description="Custom aggregation query (auto-generated, user can edit)")
    query_results: Optional[dict] = Field(None, description="Query validation results if custom query was provided")


class JobHistoryItem(BaseModel):
    """Job history item for listing"""
    job_id: str
    status: str
    validation_type: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    match_percentage: Optional[float] = None
    sheets_validated: Optional[int] = None
    report_filename: Optional[str] = None
    source_filename: Optional[str] = None
    target_filename: Optional[str] = None
    error: Optional[str] = None
    metadata: Optional[dict] = None
