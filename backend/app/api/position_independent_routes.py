"""
API Routes for Position Independent Validation
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import uuid
import shutil
from pathlib import Path
import pandas as pd

from app.validators.position_independent_validator import (
    PositionIndependentValidator,
    RowValidationResult
)
from app.models.validation_models import FileValidationResponse


router = APIRouter(prefix="/api/position-independent", tags=["Position Independent Validation"])

# Temporary upload directory
BACKEND_DIR = Path(__file__).parent.parent.parent
UPLOAD_DIR = BACKEND_DIR / "temp_uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/validate", response_model=dict)
async def validate_position_independent(
    source_file: UploadFile = File(...),
    target_file: UploadFile = File(...),
    case_sensitive: bool = Form(False),
    validation_mode: str = Form("unordered")
):
    """
    Position Independent Validation Endpoint

    Validates data based on row content, ignoring row order.

    Args:
        source_file: Source Excel/CSV file
        target_file: Target Excel/CSV file
        case_sensitive: Case-sensitive string comparison
        validation_mode: "unordered" for position-independent

    Returns:
        Validation result with detailed statistics
    """
    # Validate file types
    if not source_file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid source file type. Only Excel (.xlsx, .xls) and CSV files are supported."
        )

    if not target_file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid target file type. Only Excel (.xlsx, .xls) and CSV files are supported."
        )

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Create job directory
    job_dir = UPLOAD_DIR / job_id
    job_dir.mkdir(exist_ok=True)

    try:
        # Save uploaded files
        source_path = job_dir / source_file.filename
        target_path = job_dir / target_file.filename

        with source_path.open("wb") as buffer:
            shutil.copyfileobj(source_file.file, buffer)

        with target_path.open("wb") as buffer:
            shutil.copyfileobj(target_file.file, buffer)

        # Load data
        if source_path.suffix == '.csv':
            source_df = pd.read_csv(source_path)
        else:
            source_df = pd.read_excel(source_path)

        if target_path.suffix == '.csv':
            target_df = pd.read_csv(target_path)
        else:
            target_df = pd.read_excel(target_path)

        # Perform validation
        validator = PositionIndependentValidator(case_sensitive=case_sensitive)
        result = validator.validate(source_df, target_df)

        # Build response
        response = {
            "job_id": job_id,
            "status": result.status,
            "validation_type": result.validation_type,
            "summary": {
                "source_records": result.source_records,
                "target_records": result.target_records,
                "matched_rows": result.matched_rows,
                "missing_rows": result.missing_rows,
                "extra_rows": result.extra_rows,
                "duplicate_mismatches": result.duplicate_mismatches,
                "execution_time_seconds": result.execution_time_seconds
            },
            "details": {
                "missing_rows": result.missing_row_details[:10],  # First 10
                "extra_rows": result.extra_row_details[:10],  # First 10
                "duplicate_mismatches": result.duplicate_mismatch_details[:10]  # First 10
            }
        }

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check for position independent validation service"""
    return {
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
