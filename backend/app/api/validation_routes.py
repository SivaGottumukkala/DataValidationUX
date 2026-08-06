"""
Validation API Routes
Endpoints for file upload and validation triggering
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import List, Optional, Dict, Any
import uuid
import os
import json
from pathlib import Path
import shutil

from app.services.validation_service import ValidationService
from app.models.validation_models import (
    FileValidationResponse,
    JobStatusResponse,
    JobResultResponse,
)

router = APIRouter(prefix="/api", tags=["validation"])

# Initialize validation service
validation_service = ValidationService()

# Temporary upload directory - absolute path relative to backend
BACKEND_DIR = Path(__file__).parent.parent.parent
UPLOAD_DIR = BACKEND_DIR / "temp_uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/validate/excel/single", response_model=FileValidationResponse)
async def validate_excel_single(
    source_file: UploadFile = File(...),
    target_file: UploadFile = File(...),
    output_name: str = Form(...),
    key_column: Optional[str] = Form(None),
    category: Optional[str] = Form(""),
    dev_cycle: Optional[str] = Form(""),
    developer: Optional[str] = Form(""),
    qa: Optional[str] = Form(""),
    business_user: Optional[str] = Form(""),
    custom_query: Optional[str] = Form(None),  # NEW - OPTIONAL query validation
):
    """
    Validate a single pair of Excel files

    Args:
        source_file: Source Excel file (BOBJ)
        target_file: Target Excel file (PBI)
        output_name: Name for the output report
        key_column: Optional key column for matching
        custom_query: Optional custom aggregation query for additional validation

    Returns:
        FileValidationResponse with job_id and status
    """
    # Validate file types
    if not source_file.filename:
        raise HTTPException(
            status_code=400,
            detail="Source file is missing. Please upload a valid source Excel file (.xlsx or .xls)"
        )
    if not target_file.filename:
        raise HTTPException(
            status_code=400,
            detail="Target file is missing. Please upload a valid target Excel file (.xlsx or .xls)"
        )
    if not source_file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid source file type '{source_file.filename}'. Only Excel files (.xlsx or .xls) are supported for Excel validation."
        )
    if not target_file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid target file type '{target_file.filename}'. Only Excel files (.xlsx or .xls) are supported for Excel validation."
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

        # Start validation (async)
        await validation_service.validate_excel_single(
            job_id=job_id,
            source_path=str(source_path),
            target_path=str(target_path),
            output_name=output_name,
            key_column=key_column,
            metadata={
                'category': category or '',
                'dev_cycle': dev_cycle or '',
                'developer': developer or '',
                'qa': qa or '',
                'business_user': business_user or '',
            },
            custom_query=custom_query  # NEW - pass custom query if provided
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"Excel validation job {job_id} queued successfully",
        )

    except MemoryError:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(
            status_code=500,
            detail="Files are too large to process. The system ran out of memory. Please try with smaller files or contact support for large-scale validation options."
        )
    except PermissionError as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(
            status_code=500,
            detail=f"Permission denied while saving files. Please check file permissions and ensure the file is not open in another program. Error: {str(e)}"
        )
    except IOError as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to read or write files. The files may be corrupted or the disk may be full. Error: {error_msg}"
        )
    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        error_msg = str(e)
        if "corrupt" in error_msg.lower():
            detail = f"One or both files appear to be corrupted and cannot be read. Please verify the files are valid Excel documents. Error: {error_msg}"
        elif "password" in error_msg.lower():
            detail = f"One or both files are password-protected. Please remove password protection and try again. Error: {error_msg}"
        elif "format" in error_msg.lower():
            detail = f"File format error. Please ensure both files are valid Excel files (.xlsx or .xls). Error: {error_msg}"
        else:
            detail = f"Unexpected error processing files. Please verify your files are valid and try again. If the problem persists, contact support. Error: {error_msg}"
        raise HTTPException(status_code=500, detail=detail)


@router.post("/validate/excel/batch", response_model=FileValidationResponse)
async def validate_excel_batch(
    files: List[UploadFile] = File(...),
    pattern: Optional[str] = Form(None),
):
    """
    Validate multiple pairs of Excel files in batch

    Args:
        files: List of Excel files to validate
        pattern: Optional custom pattern (e.g., "BOBJ_,PBI_")

    Returns:
        FileValidationResponse with job_id and status
    """
    # Validate file types
    for file in files:
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(
                status_code=400,
                detail=f"All files must be Excel (.xlsx or .xls). Invalid: {file.filename}"
            )

    if len(files) < 2:
        raise HTTPException(status_code=400, detail="At least 2 files required for batch validation")

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Create job directory
    job_dir = UPLOAD_DIR / job_id
    job_dir.mkdir(exist_ok=True)

    try:
        # Save all uploaded files
        saved_files = []
        for file in files:
            file_path = job_dir / file.filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_files.append(str(file_path))

        # Start batch validation (async)
        pairs_detected = await validation_service.validate_excel_batch(
            job_id=job_id,
            folder_path=str(job_dir),
            pattern=pattern,
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"Batch validation job {job_id} queued. {pairs_detected} pairs detected.",
            pairs_detected=pairs_detected,
        )

    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")


@router.post("/validate/pdf/single", response_model=FileValidationResponse)
async def validate_pdf_single(
    source_file: UploadFile = File(...),
    target_file: UploadFile = File(...),
    output_name: str = Form(...),
):
    """
    Validate a single pair of PDF files

    Args:
        source_file: Source PDF file (BOBJ)
        target_file: Target PDF file (PBI)
        output_name: Name for the output report

    Returns:
        FileValidationResponse with job_id and status
    """
    # Validate file types
    if not source_file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Source file must be PDF")
    if not target_file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Target file must be PDF")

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

        # Start validation (async)
        await validation_service.validate_pdf_single(
            job_id=job_id,
            source_path=str(source_path),
            target_path=str(target_path),
            output_name=output_name,
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"PDF validation job {job_id} queued successfully",
        )

    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")


@router.post("/validate/pdf/batch", response_model=FileValidationResponse)
async def validate_pdf_batch(
    files: List[UploadFile] = File(...),
    pattern: Optional[str] = Form(None),
):
    """
    Validate multiple pairs of PDF files in batch

    Args:
        files: List of PDF files to validate
        pattern: Optional custom pattern (e.g., "BOBJ_,PBI_")

    Returns:
        FileValidationResponse with job_id and status
    """
    # Validate file types
    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"All files must be PDF. Invalid: {file.filename}"
            )

    if len(files) < 2:
        raise HTTPException(status_code=400, detail="At least 2 files required for batch validation")

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Create job directory
    job_dir = UPLOAD_DIR / job_id
    job_dir.mkdir(exist_ok=True)

    try:
        # Save all uploaded files
        for file in files:
            file_path = job_dir / file.filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

        # Start batch validation (async)
        pairs_detected = await validation_service.validate_pdf_batch(
            job_id=job_id,
            folder_path=str(job_dir),
            pattern=pattern,
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"PDF batch validation job {job_id} queued. {pairs_detected} pairs detected.",
            pairs_detected=pairs_detected,
        )

    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")


@router.post("/validate/csv/single", response_model=FileValidationResponse)
async def validate_csv_single(
    source_file: UploadFile = File(...),
    target_file: UploadFile = File(...),
    output_name: str = Form(...),
    key_column: Optional[str] = Form(None),
    category: Optional[str] = Form(""),
    dev_cycle: Optional[str] = Form(""),
    developer: Optional[str] = Form(""),
    qa: Optional[str] = Form(""),
    business_user: Optional[str] = Form(""),
):
    """
    Validate a single pair of CSV files

    Args:
        source_file: Source CSV file
        target_file: Target CSV file
        output_name: Name for the output report
        key_column: Optional key column for matching

    Returns:
        FileValidationResponse with job_id and status
    """
    # Validate file types
    if not source_file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Source file must be CSV")
    if not target_file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Target file must be CSV")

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

        # Start validation (async) - CSV uses same Excel validation path but with CSV type
        await validation_service.validate_excel_single(
            job_id=job_id,
            source_path=str(source_path),
            target_path=str(target_path),
            output_name=output_name,
            key_column=key_column,
            validation_type='csv-single',
            metadata={
                'category': category or '',
                'dev_cycle': dev_cycle or '',
                'developer': developer or '',
                'qa': qa or '',
                'business_user': business_user or '',
            }
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"CSV validation job {job_id} queued successfully",
        )

    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")


@router.post("/validate/csv/batch", response_model=FileValidationResponse)
async def validate_csv_batch(
    files: List[UploadFile] = File(...),
    pattern: Optional[str] = Form(None),
):
    """
    Validate multiple pairs of CSV files in batch

    Args:
        files: List of CSV files to validate
        pattern: Optional pattern to detect pairs (e.g., "Source,Target" or "BOBJ,PBI")
                Default: "Source,Target"

    Returns:
        FileValidationResponse with job_id and number of pairs detected
    """
    # Validate file types
    for file in files:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail=f"All files must be CSV. Found: {file.filename}")

    # Generate job ID
    job_id = str(uuid.uuid4())

    # Create job directory
    job_dir = UPLOAD_DIR / job_id
    job_dir.mkdir(exist_ok=True)

    try:
        # Save uploaded files
        for file in files:
            file_path = job_dir / file.filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

        # Start batch validation (async) - CSV uses same Excel batch validation but with CSV type
        pairs_detected = await validation_service.validate_excel_batch(
            job_id=job_id,
            folder_path=str(job_dir),
            pattern=pattern,
            validation_type='csv-batch',
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"CSV batch validation job {job_id} queued. {pairs_detected} pairs detected.",
            pairs_detected=pairs_detected,
        )

    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")


@router.get("/jobs/{job_id}/status", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Get the current status of a validation job

    Args:
        job_id: The job identifier

    Returns:
        JobStatusResponse with status, progress, and message
    """
    try:
        status = await validation_service.get_job_status(job_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found: {str(e)}")


@router.get("/jobs/{job_id}/result", response_model=JobResultResponse)
async def get_job_result(job_id: str):
    """
    Get the results of a completed validation job

    Args:
        job_id: The job identifier

    Returns:
        JobResultResponse with validation results
    """
    try:
        result = await validation_service.get_job_result(job_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found or not completed: {str(e)}")


@router.get("/jobs/{job_id}/download/{report_name}")
async def download_batch_report(job_id: str, report_name: str):
    """
    Download a specific report from batch validation

    Args:
        job_id: The job identifier
        report_name: The report name to download

    Returns:
        FileResponse with the specific Excel report
    """
    from fastapi.responses import FileResponse
    from urllib.parse import unquote
    import asyncio

    try:
        # Decode URL-encoded report name
        report_name = unquote(report_name)

        # Get the specific report path
        report_path = await validation_service.get_batch_report_path(job_id, report_name)

        if not os.path.exists(report_path):
            raise HTTPException(status_code=404, detail=f"Report '{report_name}' not found")

        # Wait a moment to ensure file is completely written
        await asyncio.sleep(0.5)

        # Get file stats
        file_size = os.path.getsize(report_path)
        filename = os.path.basename(report_path)

        # Ensure proper headers for Excel download
        return FileResponse(
            path=report_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=filename,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Length": str(file_size),
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0",
            }
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Report not found: {str(e)}")


@router.get("/jobs/{job_id}/download")
async def download_job_report(job_id: str):
    """
    Download the Excel report for a completed validation job
    For single validations: returns the validation report
    For batch validations: returns the index report

    Args:
        job_id: The job identifier

    Returns:
        FileResponse with the Excel report
    """
    from fastapi.responses import FileResponse
    from openpyxl import load_workbook
    import asyncio

    try:
        report_path = await validation_service.get_job_report_path(job_id)

        if not os.path.exists(report_path):
            raise HTTPException(status_code=404, detail="Report file not found")

        # Wait a moment to ensure file is completely written
        await asyncio.sleep(0.5)

        # Verify the file is a valid Excel file
        try:
            # Test that file can be opened
            test_wb = load_workbook(report_path, read_only=True, data_only=False, keep_vba=False)
            test_wb.close()
        except Exception as e:
            print(f"Warning: Excel file validation failed: {e}")
            # Continue anyway - file might still be downloadable

        # Get file stats
        file_size = os.path.getsize(report_path)
        filename = os.path.basename(report_path)

        print(f"Serving file: {filename}, size: {file_size} bytes")

        # Ensure proper headers for Excel download
        return FileResponse(
            path=report_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=filename,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Length": str(file_size),
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0",
            }
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Report not found: {str(e)}")


@router.get("/jobs")
async def get_job_history(limit: int = 50):
    """
    Get validation job history

    Args:
        limit: Maximum number of jobs to return (default: 50)

    Returns:
        List of recent validation jobs
    """
    try:
        history = await validation_service.get_job_history(limit)
        return {"jobs": history, "total": len(history)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching job history: {str(e)}")


@router.get("/stats")
async def get_validation_stats():
    """
    Get validation statistics (daily, weekly, monthly)

    Returns:
        Statistics including files tested by period
    """
    try:
        stats = await validation_service.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching statistics: {str(e)}")


@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str, cancel_only: bool = False):
    """
    Delete or cancel a validation job

    Args:
        job_id: The job identifier
        cancel_only: If True, only cancel running jobs (don't delete completed/failed)

    Returns:
        Success message
    """
    try:
        if cancel_only:
            # Old behavior - cancel only
            await validation_service.cancel_job(job_id)
            return {"message": f"Job {job_id} cancelled successfully"}
        else:
            # New behavior - actually delete the job from database and memory
            await validation_service.delete_job(job_id)
            return {"message": f"Job {job_id} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Cannot delete job: {str(e)}")


@router.post("/analyze-workbook")
async def analyze_workbook(
    file: UploadFile
) -> Dict[str, Any]:
    """
    Analyze Excel workbook with multiple sheets

    Returns sheet names, columns, and suggested queries for each sheet
    """
    try:
        from app.services.query_generator import query_generator
        import pandas as pd
        from pathlib import Path

        # Save file temporarily
        # Check file extension BEFORE writing to disk (security: prevent DoS)
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="Only Excel files (.xlsx, .xls) are supported for multi-sheet analysis")

        temp_path = UPLOAD_DIR / f"temp_{uuid.uuid4()}_{file.filename}"
        temp_path.parent.mkdir(exist_ok=True)

        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:

            # Read all sheets
            sheets_info = []

            with pd.ExcelFile(temp_path) as excel_file:
                sheet_names = excel_file.sheet_names

                for sheet_name in sheet_names:
                    df = pd.read_excel(excel_file, sheet_name=sheet_name)

                    if df is None or len(df) == 0:
                        continue

                    # Get column information
                    all_columns = df.columns.tolist()
                    numeric_columns = df.select_dtypes(include=['number']).columns.tolist()

                    # Generate query for this sheet
                    auto_query = query_generator.generate_aggregation_query(df)

                    # Generate suggestions
                    query_suggestions = query_generator.generate_query_suggestions(df)

                    sheets_info.append({
                        "sheet_name": sheet_name,
                        "row_count": len(df),
                        "column_count": len(df.columns),
                        "columns": all_columns,
                        "numeric_columns": numeric_columns,
                        "query": auto_query,
                        "query_suggestions": query_suggestions
                    })

            # Cleanup temp file - now safe to delete
            temp_path.unlink()

            return {
                "success": True,
                "total_sheets": len(sheets_info),
                "sheets": sheets_info
            }

        except HTTPException:
            # Re-raise HTTP exceptions with their original status codes
            if temp_path.exists():
                temp_path.unlink()
            raise
        except Exception as e:
            if temp_path.exists():
                temp_path.unlink()
            raise HTTPException(status_code=400, detail=f"Failed to analyze workbook: {str(e)}")

    except HTTPException:
        # Re-raise HTTP exceptions without converting to 500
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-query")
async def generate_query(
    file: UploadFile
) -> Dict[str, Any]:
    """
    Generate aggregation query from uploaded file

    NEW FEATURE - Auto-generates query that user can view/edit

    Args:
        file: Excel or CSV file to analyze

    Returns:
        Dictionary with auto-generated query string
    """
    try:
        from app.services.query_generator import query_generator
        import pandas as pd
        from pathlib import Path

        # Save file temporarily
        temp_path = UPLOAD_DIR / f"temp_{uuid.uuid4()}_{file.filename}"
        temp_path.parent.mkdir(exist_ok=True)

        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Load DataFrame
        try:
            if file.filename.endswith('.csv'):
                df = pd.read_csv(temp_path)
            else:
                df = pd.read_excel(temp_path)

            # Validate DataFrame is not empty
            if df is None or len(df) == 0:
                temp_path.unlink()
                raise HTTPException(status_code=400, detail="File is empty. Please upload a file with data.")

            # Generate query
            auto_query = query_generator.generate_aggregation_query(df)

            # Get column information for suggestions
            all_columns = df.columns.tolist()
            numeric_columns = df.select_dtypes(include=['number']).columns.tolist()

            # Generate query suggestions/templates
            query_suggestions = query_generator.generate_query_suggestions(df)

            # Add warning if no numeric columns
            warning = None
            if len(numeric_columns) == 0:
                warning = "No numeric columns found in file. Only row count validation available."

            # Cleanup temp file
            temp_path.unlink()

            return {
                "success": True,
                "query": auto_query,
                "row_count": len(df),
                "column_count": len(df.columns),
                "numeric_columns": len(numeric_columns),
                "columns": all_columns,
                "numeric_column_names": numeric_columns,
                "query_suggestions": query_suggestions,
                "warning": warning
            }

        except HTTPException:
            raise
        except Exception as e:
            # Cleanup on error
            if temp_path.exists():
                temp_path.unlink()
            raise HTTPException(status_code=400, detail=f"Failed to process file: {str(e)}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test-query-sheet")
async def test_query_sheet(
    file: UploadFile,
    query: str = Form(...),
    sheet_name: str = Form(None)
) -> Dict[str, Any]:
    """
    Test/preview query on specific sheet

    Args:
        file: Excel file
        query: SQL-like query to execute
        sheet_name: Sheet name (optional, uses first sheet if not provided)

    Returns:
        Query execution results for preview
    """
    try:
        from app.services.query_generator import query_generator
        import pandas as pd
        from pathlib import Path

        # Save file temporarily
        temp_path = UPLOAD_DIR / f"temp_{uuid.uuid4()}_{file.filename}"
        temp_path.parent.mkdir(exist_ok=True)

        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            # Load DataFrame
            if file.filename.endswith('.csv'):
                df = pd.read_csv(temp_path)
            else:
                if sheet_name:
                    df = pd.read_excel(temp_path, sheet_name=sheet_name)
                else:
                    df = pd.read_excel(temp_path)

            # Validate DataFrame
            if df is None or len(df) == 0:
                temp_path.unlink()
                raise HTTPException(status_code=400, detail="Sheet is empty.")

            # Validate query
            if not query or query.strip() == "":
                temp_path.unlink()
                raise HTTPException(status_code=400, detail="Query is empty.")

            # Execute query
            results = query_generator.execute_query(df, query)

            # Check for errors
            if "_error" in results:
                temp_path.unlink()
                raise HTTPException(status_code=400, detail=f"Query error: {results['_error']}")

            # Cleanup
            temp_path.unlink()

            return {
                "success": True,
                "results": results,
                "row_count": len(df),
                "sheet_name": sheet_name,
                "query": query
            }

        except HTTPException:
            raise
        except Exception as e:
            if temp_path.exists():
                temp_path.unlink()
            raise HTTPException(status_code=400, detail=f"Query execution failed: {str(e)}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test-query")
async def test_query(
    file: UploadFile,
    query: str = Form(...),
    sheet_name: str = Form(None)
) -> Dict[str, Any]:
    """
    Test/preview query results before full validation

    NEW FEATURE - User can see query output before submitting validation

    Args:
        file: Excel or CSV file to test query against
        query: SQL-like query to execute
        sheet_name: Optional sheet name for Excel files (uses first sheet if not provided)

    Returns:
        Query execution results for preview
    """
    try:
        from app.services.query_generator import query_generator
        import pandas as pd
        from pathlib import Path

        # Save file temporarily
        temp_path = UPLOAD_DIR / f"temp_{uuid.uuid4()}_{file.filename}"
        temp_path.parent.mkdir(exist_ok=True)

        with temp_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Load DataFrame
        try:
            if file.filename.endswith('.csv'):
                df = pd.read_csv(temp_path)
            else:
                # For Excel files, load specific sheet if provided
                if sheet_name:
                    df = pd.read_excel(temp_path, sheet_name=sheet_name)
                else:
                    df = pd.read_excel(temp_path)

            # Validate DataFrame is not empty
            if df is None or len(df) == 0:
                temp_path.unlink()
                raise HTTPException(status_code=400, detail="File is empty. Cannot preview query.")

            # Validate query is not empty
            if not query or query.strip() == "":
                temp_path.unlink()
                raise HTTPException(status_code=400, detail="Query is empty. Please provide a valid query.")

            # Execute query
            results = query_generator.execute_query(df, query)

            # Check if execution returned errors
            if "_error" in results:
                error_msg = results["_error"]
                temp_path.unlink()
                raise HTTPException(status_code=400, detail=f"Query syntax error: {error_msg}")

            # Cleanup temp file
            temp_path.unlink()

            return {
                "success": True,
                "results": results,
                "row_count": len(df),
                "query": query
            }

        except HTTPException:
            raise
        except Exception as e:
            # Cleanup on error
            if temp_path.exists():
                temp_path.unlink()
            raise HTTPException(status_code=400, detail=f"Query execution failed: {str(e)}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Power BI validation endpoint removed - feature deprecated


@router.get("/config/users")
async def get_users_config() -> Dict[str, Any]:
    """
    Get user configuration for dropdown lists

    Returns:
        Dictionary with developers, qa_testers, business_users, dev_cycles, categories
    """
    try:
        config_path = BACKEND_DIR / "config" / "users.json"

        if not config_path.exists():
            # Return default config if file doesn't exist
            return {
                "developers": ["Raheel", "Priya", "Kiran", "Divyanshu", "Lokesh"],
                "qa_testers": ["Anjani", "Siva", "Keshava"],
                "business_users": [],
                "dev_cycles": ["2", "3", "4", "5", "6", "7", "8"],
                "categories": ["Finance", "Railway", "Healthcare", "Retail", "Manufacturing"]
            }

        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading user config: {str(e)}")


@router.post("/validate/v2", response_model=FileValidationResponse)
async def validate_v2(
    source_file: UploadFile = File(...),
    target_file: UploadFile = File(...),
    output_name: str = Form(...),
    config_mode: str = Form("default"),  # default, strict, fast, memory
    category: Optional[str] = Form(""),
    dev_cycle: Optional[str] = Form(""),
    developer: Optional[str] = Form(""),
    qa: Optional[str] = Form(""),
    business_user: Optional[str] = Form(""),
):
    """
    Validate files using Enterprise Validation Framework v2.0

    NEW ENDPOINT - Uses optimized v2 validation engine with:
    - Position-independent matching (O(n) complexity)
    - Multi-stage hash matching (exact + normalized)
    - Fuzzy column name mapping
    - Warning classification (case, space, numeric format differences)
    - Comprehensive duplicate detection
    - High performance (6,750 rows/sec for 50K rows)

    Args:
        source_file: Source file (Excel or CSV)
        target_file: Target file (Excel or CSV)
        output_name: Name for the output report
        config_mode: Validation mode (default|strict|fast|memory)
        metadata: Optional job metadata

    Returns:
        FileValidationResponse with job_id and status
    """
    # Validate file types
    if not source_file.filename or not target_file.filename:
        raise HTTPException(status_code=400, detail="Both source and target files are required")

    valid_extensions = ('.xlsx', '.xls', '.csv')
    if not source_file.filename.endswith(valid_extensions):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid source file type. Supported: Excel (.xlsx, .xls) or CSV (.csv)"
        )
    if not target_file.filename.endswith(valid_extensions):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid target file type. Supported: Excel (.xlsx, .xls) or CSV (.csv)"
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

        # Start v2 validation (async)
        await validation_service.validate_v2(
            job_id=job_id,
            source_path=str(source_path),
            target_path=str(target_path),
            output_name=output_name,
            config_mode=config_mode,
            metadata={
                'category': category or '',
                'dev_cycle': dev_cycle or '',
                'developer': developer or '',
                'qa': qa or '',
                'business_user': business_user or '',
            }
        )

        return FileValidationResponse(
            job_id=job_id,
            status="queued",
            message=f"Validation v2 job {job_id} queued successfully (mode: {config_mode})",
        )

    except Exception as e:
        # Cleanup on error
        shutil.rmtree(job_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")
