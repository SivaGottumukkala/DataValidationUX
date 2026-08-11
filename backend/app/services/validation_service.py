"""
Validation Service
Service layer for managing validation jobs and integrating with CLI scripts
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
import uuid
import os
import pandas as pd

from app.models.validation_models import (
    JobStatusResponse,
    JobResultResponse,
    JobHistoryItem,
    ValidationMetrics,
    SheetResult,
)
from app.services.cli_integration import CLIIntegration
from app.services.cli_integration_framework import CLIIntegrationFramework  # NEW - Framework version
from app.services.query_generator import query_generator  # NEW
from app.db.session import get_db_manager
from app.db.repository import JobRepository


# Feature flag: Set to True to use new framework, False for legacy
USE_FRAMEWORK = False  # Use legacy V1 validation (user prefers V1 format)


class ValidationService:
    """Service for managing validation jobs"""

    def __init__(self):
        """Initialize validation service"""
        # Get absolute path relative to backend directory
        self.backend_dir = Path(__file__).parent.parent.parent
        self.jobs_dir = self.backend_dir / "jobs_data"
        self.jobs_dir.mkdir(exist_ok=True)
        self.upload_dir = self.backend_dir / "temp_uploads"
        self.upload_dir.mkdir(exist_ok=True)

        # Initialize database manager and repository
        self.db_manager = get_db_manager()

        # In-memory cache for fast access
        self.jobs: Dict[str, Dict[str, Any]] = {}

        # Choose integration based on feature flag
        if USE_FRAMEWORK:
            print("[FRAMEWORK] Using new validation framework")
            self.cli = CLIIntegrationFramework()
        else:
            print("[LEGACY] Using legacy validation")
            self.cli = CLIIntegration()

        # Load jobs from database
        self._load_jobs()

        # Migrate old JSON files if they exist
        self._migrate_json_to_db()

    def _load_jobs(self):
        """Load existing jobs from database"""
        try:
            with self.db_manager.session_scope() as session:
                repo = JobRepository(session)
                all_jobs = repo.get_all_jobs()
                for job in all_jobs:
                    job_dict = repo.job_to_dict(job)
                    self.jobs[job_dict['job_id']] = job_dict
            print(f"[OK] Loaded {len(all_jobs)} jobs from database")
        except Exception as e:
            print(f"Error loading jobs from database: {e}")

    def _migrate_json_to_db(self):
        """Migrate old JSON files to database (one-time migration)"""
        if self.jobs_dir.exists():
            json_files = list(self.jobs_dir.glob("*.json"))
            if json_files:
                print(f"[Migration] Found {len(json_files)} JSON files to migrate...")
                migrated = 0
                for job_file in json_files:
                    try:
                        with open(job_file, 'r') as f:
                            job_data = json.load(f)
                            # Save to database
                            with self.db_manager.session_scope() as session:
                                repo = JobRepository(session)
                                repo.create_job(job_data)
                            # Add to memory cache
                            self.jobs[job_data['job_id']] = job_data
                            migrated += 1
                        # Rename JSON file to .migrated so we don't migrate again
                        job_file.rename(job_file.with_suffix('.json.migrated'))
                    except Exception as e:
                        print(f"Error migrating {job_file}: {e}")
                print(f"[OK] Migrated {migrated} jobs to database")

    def _save_job(self, job_id: str, reload_from_db: bool = False):
        """Save job data to database

        Args:
            job_id: The job identifier
            reload_from_db: If True, reload from DB after save (useful for metadata refresh)
                          If False, keep in-memory state (needed during async task execution)
        """
        try:
            job_data = self.jobs[job_id]
            with self.db_manager.session_scope() as session:
                repo = JobRepository(session)
                existing_job = repo.get_job(job_id)
                if existing_job:
                    # Update existing job
                    repo.update_job(job_id, job_data)
                else:
                    # Create new job
                    repo.create_job(job_data)

            # Only reload if explicitly requested (e.g., after user metadata updates)
            # DO NOT reload during async task execution as it will overwrite task progress!
            if reload_from_db:
                with self.db_manager.session_scope() as session:
                    repo = JobRepository(session)
                    db_job = repo.get_job(job_id)
                    if db_job:
                        # Update in-memory cache with fresh data from DB
                        self.jobs[job_id] = repo.job_to_dict(db_job)
        except Exception as e:
            print(f"Error saving job {job_id} to database: {e}")

    async def validate_excel_single(
        self,
        job_id: str,
        source_path: str,
        target_path: str,
        output_name: str,
        key_column: Optional[str] = None,
        validation_type: str = 'excel-single',
        metadata: Optional[Dict[str, str]] = None,
        custom_query: Optional[str] = None,  # NEW - OPTIONAL
    ) -> None:
        """
        Start Excel/CSV single file validation job

        Args:
            validation_type: Type of validation ('excel-single' or 'csv-single')
            metadata: Optional metadata (category, dev_cycle, developer, qa, business_user)
            custom_query: Optional custom aggregation query for validation
        """
        # Create job record
        self.jobs[job_id] = {
            'job_id': job_id,
            'type': validation_type,
            'status': 'queued',
            'progress': 0,
            'message': 'Job queued',
            'source_path': source_path,
            'target_path': target_path,
            'output_name': output_name,
            'key_column': key_column,
            'metadata': metadata or {},
            'custom_query': custom_query,  # NEW - store custom query
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
        }
        self._save_job(job_id)

        # Run validation in background
        asyncio.create_task(self._run_excel_single_validation(job_id))

    async def validate_excel_batch(
        self,
        job_id: str,
        folder_path: str,
        pattern: Optional[str] = None,
        validation_type: str = 'excel-batch',
    ) -> int:
        """
        Start Excel/CSV batch validation job
        Returns number of pairs detected

        Args:
            validation_type: Type of validation ('excel-batch' or 'csv-batch')
        """
        # Create job record
        self.jobs[job_id] = {
            'job_id': job_id,
            'type': validation_type,
            'status': 'queued',
            'progress': 0,
            'message': 'Job queued',
            'folder_path': folder_path,
            'pattern': pattern,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
        }
        self._save_job(job_id)

        # Run in background
        asyncio.create_task(self._run_excel_batch_validation(job_id))

        return 0  # Will be updated when job runs

    async def validate_pdf_single(
        self,
        job_id: str,
        source_path: str,
        target_path: str,
        output_name: str,
    ) -> None:
        """Start PDF single file validation job"""
        self.jobs[job_id] = {
            'job_id': job_id,
            'type': 'pdf-single',
            'status': 'queued',
            'progress': 0,
            'message': 'Job queued',
            'source_path': source_path,
            'target_path': target_path,
            'output_name': output_name,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
        }
        self._save_job(job_id)

        # Run in background
        asyncio.create_task(self._run_pdf_single_validation(job_id))

    async def validate_pdf_batch(
        self,
        job_id: str,
        folder_path: str,
        pattern: Optional[str] = None,
    ) -> int:
        """Start PDF batch validation job"""
        self.jobs[job_id] = {
            'job_id': job_id,
            'type': 'pdf-batch',
            'status': 'queued',
            'progress': 0,
            'message': 'Job queued',
            'folder_path': folder_path,
            'pattern': pattern,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
        }
        self._save_job(job_id)

        # Run in background
        asyncio.create_task(self._run_pdf_batch_validation(job_id))

        return 0  # Will be updated when job runs

    # Power BI validation method removed - feature deprecated

    def _aggregate_batch_results(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate results from batch validation"""
        batch_results = job.get('batch_results', [])

        # Initialize aggregated metrics
        total_sheets = 0
        total_rows = 0
        total_identical = 0
        total_different = 0
        total_missing_cols = 0
        total_extra_cols = 0
        all_sheet_results = []

        # Aggregate from all successful pairs
        for pair in batch_results:
            if pair.get('success') and pair.get('results'):
                pair_results = pair['results']
                total_sheets += pair_results.get('sheets_validated', 0)
                total_rows += pair_results.get('total_rows', 0)
                total_identical += pair_results.get('identical_rows', 0)
                total_different += pair_results.get('different_rows', 0)
                total_missing_cols += pair_results.get('missing_columns', 0)
                total_extra_cols += pair_results.get('extra_columns', 0)

                # Add sheet results with pair context
                for sheet in pair_results.get('sheet_results', []):
                    sheet_copy = sheet.copy()
                    # Clean up report name: remove leading underscore, replace underscores with spaces, title case
                    report_name = pair.get('report_name', 'Unknown')
                    if report_name.startswith('_'):
                        report_name = report_name[1:]  # Remove leading underscore
                    report_name = report_name.replace('_', ' ')  # Replace underscores with spaces
                    sheet_copy['pair_name'] = report_name
                    all_sheet_results.append(sheet_copy)

        # Calculate overall match percentage
        match_pct = (total_identical / total_rows * 100) if total_rows > 0 else 0.0

        return {
            'sheets_validated': total_sheets,
            'total_rows': total_rows,
            'identical_rows': total_identical,
            'different_rows': total_different,
            'match_percentage': match_pct,
            'missing_columns': total_missing_cols,
            'extra_columns': total_extra_cols,
            'sheet_results': all_sheet_results,
            'defect_summary': None,  # Batch doesn't have single defect summary
        }

    async def get_job_status(self, job_id: str) -> JobStatusResponse:
        """Get current status of a job"""
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self.jobs[job_id]
        return JobStatusResponse(
            job_id=job['job_id'],
            status=job['status'],
            progress=job['progress'],
            message=job['message'],
            created_at=job['created_at'],
            updated_at=job['updated_at'],
            error=job.get('error'),
        )

    async def get_job_result(self, job_id: str) -> JobResultResponse:
        """Get results of a completed job"""
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self.jobs[job_id]

        if job['status'] != 'completed':
            raise ValueError(f"Job {job_id} is not completed yet")

        # Handle batch jobs differently
        if job['type'] in ['excel-batch', 'pdf-batch']:
            # Aggregate results from all batch pairs
            results = self._aggregate_batch_results(job)
        else:
            # Extract results from single validation job
            results = job.get('results', {})

        # Build ValidationMetrics from results
        metrics = ValidationMetrics(
            sheets_validated=results.get('sheets_validated', 0),
            total_rows=results.get('total_rows', 0),
            identical_rows=results.get('identical_rows', 0),
            different_rows=results.get('different_rows', 0),
            match_percentage=results.get('match_percentage', 0.0),
            missing_columns=results.get('missing_columns', 0),
            extra_columns=results.get('extra_columns', 0),
        )

        # Build sheet results
        sheet_results = []
        for sheet in results.get('sheet_results', []):
            from app.models.validation_models import RowDifference

            # Build sample differences
            sample_diffs = []
            for diff in sheet.get('sample_differences', []):
                sample_diffs.append(RowDifference(
                    row_number=diff.get('row_number', 0),
                    column=diff.get('column', ''),
                    source_value=diff.get('source_value', ''),
                    target_value=diff.get('target_value', ''),
                    difference_type=diff.get('difference_type', 'data_diff')
                ))

            sheet_results.append(SheetResult(
                name=sheet.get('name', ''),
                pair_name=sheet.get('pair_name'),  # Include pair_name for batch validation grouping
                source_rows=sheet.get('source_rows', 0),
                target_rows=sheet.get('target_rows', 0),
                identical_rows=sheet.get('identical_rows', 0),
                different_rows=sheet.get('different_rows', 0),
                match_percentage=sheet.get('match_percentage', 0.0),
                missing_columns=sheet.get('missing_columns', []),
                extra_columns=sheet.get('extra_columns', []),
                source_cols=sheet.get('source_cols', 0),
                target_cols=sheet.get('target_cols', 0),
                exact_match_cols=sheet.get('exact_match_cols', 0),
                warning_match_cols=sheet.get('warning_match_cols', 0),
                column_name_mismatches=sheet.get('column_name_mismatches', 0),
                column_name_differences=sheet.get('column_name_differences', []),
                missing_rows=sheet.get('missing_rows', 0),
                extra_rows=sheet.get('extra_rows', 0),
                sample_differences=sample_diffs,
            ))

        return JobResultResponse(
            job_id=job_id,
            status='completed',
            validation_type=job['type'],
            metrics=metrics,
            sheet_results=sheet_results,
            report_path=job.get('report_path', ''),
            report_filename=job.get('report_filename', ''),
            created_at=job['created_at'],
            completed_at=job.get('completed_at'),
            duration_seconds=job.get('duration_seconds'),
            processing_seconds=job.get('processing_seconds'),
        )

    async def get_batch_report_path(self, job_id: str, report_name: str) -> str:
        """Get the file path of a specific batch report"""
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self.jobs[job_id]

        if job['type'] not in ['excel-batch', 'pdf-batch']:
            raise ValueError(f"Job {job_id} is not a batch validation")

        # Find the specific report in batch_results
        batch_results = job.get('batch_results', [])

        # Clean up the report name for comparison (remove underscores, spaces)
        clean_search_name = report_name.replace('_', ' ').replace('-', ' ').lower().strip()

        for result in batch_results:
            result_name = result.get('report_name', '')
            # Clean the stored name too
            if result_name.startswith('_'):
                result_name = result_name[1:]
            clean_result_name = result_name.replace('_', ' ').replace('-', ' ').lower().strip()

            if clean_result_name == clean_search_name:
                if result.get('success') and result.get('output_file'):
                    report_file = result['output_file']
                    # Construct full path
                    if not os.path.isabs(report_file):
                        job_dir = self.upload_dir / job_id
                        report_file = str(job_dir / report_file)
                    return report_file
                else:
                    raise ValueError(f"Report '{report_name}' validation failed")

        raise ValueError(f"Report '{report_name}' not found in batch results")

    async def get_job_report_path(self, job_id: str) -> str:
        """Get the file path of the generated report"""
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self.jobs[job_id]

        if 'report_path' not in job:
            raise ValueError(f"Report not available for job {job_id}")

        # The report_path might be just filename or relative path
        # Need to construct full path from job directory
        report_path = job['report_path']

        # If it's just a filename, prepend the job directory
        if not os.path.isabs(report_path):
            job_dir = self.upload_dir / job_id
            report_path = str(job_dir / report_path)

        return report_path

    async def get_job_history(self, limit: int = 50) -> List[JobHistoryItem]:
        """Get recent job history - always fetch fresh data from database"""
        # Refresh cache from database to get latest metadata
        try:
            with self.db_manager.session_scope() as session:
                repo = JobRepository(session)
                all_jobs = repo.get_all_jobs()
                for job in all_jobs:
                    job_dict = repo.job_to_dict(job)
                    # Update in-memory cache with fresh data
                    self.jobs[job_dict['job_id']] = job_dict
        except Exception as e:
            print(f"Warning: Could not refresh jobs from database: {e}")

        # Sort by created_at, handling both datetime and string formats
        def get_created_at(job):
            created_at = job.get('created_at')
            if isinstance(created_at, str):
                try:
                    return datetime.fromisoformat(created_at)
                except (ValueError, TypeError):
                    return datetime.min
            elif isinstance(created_at, datetime):
                return created_at
            else:
                return datetime.min

        jobs_list = sorted(
            self.jobs.values(),
            key=get_created_at,
            reverse=True
        )[:limit]

        return [
            JobHistoryItem(
                job_id=job['job_id'],
                status=job['status'],
                validation_type=job['type'],
                created_at=job['created_at'],
                completed_at=job.get('completed_at'),
                match_percentage=job.get('results', {}).get('match_percentage') if job.get('results') else None,
                sheets_validated=job.get('results', {}).get('sheets_validated') if job.get('results') else None,
                report_filename=job.get('report_filename'),
                source_filename=os.path.basename(job.get('source_path', '')) if job.get('source_path') else None,
                target_filename=os.path.basename(job.get('target_path', '')) if job.get('target_path') else None,
                error=job.get('error'),
                metadata=job.get('metadata'),
            )
            for job in jobs_list
        ]

    async def cancel_job(self, job_id: str) -> None:
        """Cancel a running job"""
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self.jobs[job_id]

        if job['status'] in ['completed', 'failed', 'cancelled']:
            raise ValueError(f"Cannot cancel job {job_id} with status {job['status']}")

        job['status'] = 'cancelled'
        job['message'] = 'Job cancelled by user'
        job['updated_at'] = datetime.now()
        self._save_job(job_id)

    async def delete_job(self, job_id: str) -> None:
        """Delete a job completely (from memory and database)"""
        if job_id not in self.jobs:
            raise ValueError(f"Job {job_id} not found")

        job = self.jobs[job_id]

        # Cancel first if it's running
        if job['status'] in ['queued', 'processing']:
            job['status'] = 'cancelled'
            job['message'] = 'Job cancelled by user'
            job['updated_at'] = datetime.now()

        # Delete from database
        with self.db_manager.session_scope() as session:
            repo = JobRepository(session)
            repo.delete_job(job_id)

        # Remove from memory
        del self.jobs[job_id]
        print(f"[OK] Job {job_id} deleted from database and memory")

    async def get_statistics(self) -> Dict[str, Any]:
        """Get validation statistics (daily, weekly, monthly) - always fetch fresh data from database"""
        from datetime import timedelta

        # Refresh cache from database to get latest metadata
        try:
            with self.db_manager.session_scope() as session:
                repo = JobRepository(session)
                all_jobs = repo.get_all_jobs()
                for job in all_jobs:
                    job_dict = repo.job_to_dict(job)
                    # Update in-memory cache with fresh data
                    self.jobs[job_dict['job_id']] = job_dict
        except Exception as e:
            print(f"Warning: Could not refresh jobs from database: {e}")

        now = datetime.now()
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        stats = {
            'daily': {'files': 0, 'jobs': 0, 'success': 0, 'failed': 0, 'details': []},
            'weekly': {'files': 0, 'jobs': 0, 'success': 0, 'failed': 0, 'details': []},
            'monthly': {'files': 0, 'jobs': 0, 'success': 0, 'failed': 0, 'details': []},
            'total': {'files': 0, 'jobs': 0, 'success': 0, 'failed': 0},
            'by_type': {
                'excel-single': 0,
                'excel-batch': 0,
                'csv-single': 0,
                'csv-batch': 0,
                'pdf-single': 0,
                'pdf-batch': 0,
                'powerbi-multisheet': 0,
            }
        }

        for job_id, job in self.jobs.items():
            created_at = job.get('created_at')
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)

            job_type = job.get('type', 'unknown')
            status = job.get('status', 'unknown')

            # Count files processed (2 for single, pairs_detected for batch)
            files_count = 2  # Default for single
            if 'batch' in job_type:
                files_count = job.get('pairs_detected', 0) * 2

            # Total stats
            stats['total']['jobs'] += 1
            stats['total']['files'] += files_count
            if status == 'completed':
                stats['total']['success'] += 1
            elif status == 'failed':
                stats['total']['failed'] += 1

            # By type
            if job_type in stats['by_type']:
                stats['by_type'][job_type] += 1

            # Create job detail entry
            # For batch jobs, show pair information instead of individual files
            if 'batch' in job_type:
                pairs_count = job.get('pairs_detected', 0)
                source_file = f"Batch: {pairs_count} pair(s)"
                target_file = f"{files_count} files total"
            else:
                source_file = os.path.basename(job.get('source_path', '')) if job.get('source_path') else 'Unknown'
                target_file = os.path.basename(job.get('target_path', '')) if job.get('target_path') else 'Unknown'

            job_detail = {
                'job_id': job_id,
                'type': job_type,
                'status': status,
                'source_file': source_file,
                'target_file': target_file,
                'created_at': created_at.isoformat() if created_at else None,
                'weekday': created_at.strftime('%A') if created_at else None,
                'date': created_at.strftime('%Y-%m-%d') if created_at else None,
                'time': created_at.strftime('%H:%M:%S') if created_at else None,
                'month': created_at.strftime('%B %Y') if created_at else None,
                'files_count': files_count,
                'pairs_count': job.get('pairs_detected', 0) if 'batch' in job_type else None,
                'metadata': job.get('metadata', {}),
                'report_filename': job.get('report_filename'),
            }

            # Time-based stats
            if created_at >= today:
                stats['daily']['jobs'] += 1
                stats['daily']['files'] += files_count
                if status == 'completed':
                    stats['daily']['success'] += 1
                elif status == 'failed':
                    stats['daily']['failed'] += 1
                stats['daily']['details'].append(job_detail)

            if created_at >= week_ago:
                stats['weekly']['jobs'] += 1
                stats['weekly']['files'] += files_count
                if status == 'completed':
                    stats['weekly']['success'] += 1
                elif status == 'failed':
                    stats['weekly']['failed'] += 1
                stats['weekly']['details'].append(job_detail)

            if created_at >= month_ago:
                stats['monthly']['jobs'] += 1
                stats['monthly']['files'] += files_count
                if status == 'completed':
                    stats['monthly']['success'] += 1
                elif status == 'failed':
                    stats['monthly']['failed'] += 1
                stats['monthly']['details'].append(job_detail)

        # Sort details by created_at (newest first)
        stats['daily']['details'].sort(key=lambda x: x['created_at'] or '', reverse=True)
        stats['weekly']['details'].sort(key=lambda x: x['created_at'] or '', reverse=True)
        stats['monthly']['details'].sort(key=lambda x: x['created_at'] or '', reverse=True)

        return stats

    # ========================================================================
    # Background Task Methods
    # ========================================================================

    async def _run_excel_single_validation(self, job_id: str):
        """Background task to run Excel single validation"""
        try:
            job = self.jobs[job_id]
            print(f"[OK] Starting validation job {job_id}")

            # Update status to processing
            job['status'] = 'processing'
            job['progress'] = 10
            job['message'] = 'Starting validation...'
            job['updated_at'] = datetime.now()
            self._save_job(job_id)
            print(f"[OK] Job {job_id} status set to processing")

            # Change to job directory
            job_dir = self.upload_dir / job_id
            original_dir = os.getcwd()
            os.chdir(str(job_dir))
            print(f"[OK] Changed to job directory: {job_dir}")

            try:
                # Update progress
                job['progress'] = 30
                job['message'] = 'Running validation...'
                self._save_job(job_id)
                print(f"[OK] Calling CLI validation for {job['source_path']} and {job['target_path']}")

                # Run CLI validation with timeout (10 minutes max)
                try:
                    # Track actual processing time (validation only, not file I/O)
                    processing_start = datetime.now()
                    result = await asyncio.wait_for(
                        asyncio.to_thread(
                            self.cli.run_excel_single_validation,
                            job['source_path'],
                            job['target_path'],
                            job['output_name'],
                            job.get('key_column'),
                            job.get('metadata', {}),
                        ),
                        timeout=600.0  # 10 minutes
                    )
                    processing_end = datetime.now()
                    processing_time = (processing_end - processing_start).total_seconds()
                    print(f"[OK] CLI validation returned: {result.get('success', False)}")
                except asyncio.TimeoutError:
                    raise Exception("Validation timed out after 10 minutes. Files may be too large or complex.")

                if result['success']:
                    # Update job with results
                    job['status'] = 'completed'
                    job['progress'] = 100
                    job['message'] = 'Validation completed successfully'
                    job['report_path'] = result['report_path']
                    job['report_filename'] = os.path.basename(result['report_path'])
                    job['results'] = result['results']
                    job['completed_at'] = datetime.now()

                    # Calculate durations
                    total_duration = (job['completed_at'] - job['created_at']).total_seconds()
                    job['duration_seconds'] = total_duration  # Total time (includes file I/O)
                    job['processing_seconds'] = processing_time  # Actual validation time only

                    # NEW: Execute custom query validation if provided
                    if job.get('custom_query'):
                        try:
                            print(f"[OK] Executing custom query validation")
                            query_results = await self._execute_custom_query_validation(
                                job_id,
                                job['source_path'],
                                job['target_path'],
                                job['custom_query']
                            )
                            job['query_results'] = query_results
                            print(f"[OK] Custom query validation completed: {query_results.get('comparison', {}).get('match_percentage', 0):.1f}% match")
                        except Exception as e:
                            print(f"[WARN] Custom query validation failed: {e}")
                            job['query_results'] = {'error': str(e)}

                else:
                    # Validation failed
                    job['status'] = 'failed'
                    job['progress'] = 0
                    job['message'] = 'Validation failed'
                    job['error'] = result.get('error', 'Unknown error')

            finally:
                # Change back to original directory
                os.chdir(original_dir)

        except MemoryError as e:
            job['status'] = 'failed'
            job['progress'] = 0
            job['message'] = 'Out of memory'
            job['error'] = 'Files are too large - system ran out of memory. Please try with smaller files or use the large-scale validation feature for files over 100MB.'
            print(f"[ERROR] Memory error in job {job_id}: {e}")
        except FileNotFoundError as e:
            job['status'] = 'failed'
            job['progress'] = 0
            job['message'] = 'File not found'
            job['error'] = f'Could not find one or both files. They may have been moved or deleted. Error: {str(e)}'
            print(f"[ERROR] File not found in job {job_id}: {e}")
        except PermissionError as e:
            job['status'] = 'failed'
            job['progress'] = 0
            job['message'] = 'Permission denied'
            job['error'] = f'Cannot access files due to permission restrictions. Ensure files are not open in another program. Error: {str(e)}'
            print(f"[ERROR] Permission error in job {job_id}: {e}")
        except pd.errors.ParserError as e:
            job['status'] = 'failed'
            job['progress'] = 0
            job['message'] = 'File parsing error'
            job['error'] = f'Cannot parse files - they may be corrupted or have invalid formatting. Please verify files are valid Excel/CSV documents. Error: {str(e)}'
            print(f"[ERROR] Parser error in job {job_id}: {e}")
        except Exception as e:
            job['status'] = 'failed'
            job['progress'] = 0
            error_msg = str(e)

            # Provide specific error messages based on error type
            if "corrupt" in error_msg.lower() or "invalid" in error_msg.lower():
                job['message'] = 'Corrupted file detected'
                job['error'] = f'One or both files appear to be corrupted. Please verify files are valid and not damaged. Error: {error_msg}'
            elif "column" in error_msg.lower() and "missing" in error_msg.lower():
                job['message'] = 'Column structure mismatch'
                job['error'] = f'Files have incompatible column structures. {error_msg}'
            elif "memory" in error_msg.lower():
                job['message'] = 'Memory limit exceeded'
                job['error'] = f'Files are too large for available memory. Consider using large-scale validation. Error: {error_msg}'
            elif "timeout" in error_msg.lower():
                job['message'] = 'Processing timeout'
                job['error'] = f'Validation took too long and was terminated. Try with smaller files. Error: {error_msg}'
            else:
                job['message'] = 'Validation error'
                job['error'] = f'Unexpected error during validation. Please check your files and try again. If the issue persists, contact support. Error: {error_msg}'

            print(f"[ERROR] Error in job {job_id}: {error_msg}")

        finally:
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

    async def _execute_custom_query_validation(
        self,
        job_id: str,
        source_path: str,
        target_path: str,
        custom_query: str
    ) -> Dict[str, Any]:
        """
        Execute custom query validation on source and target files

        NEW FEATURE - Additional validation using custom aggregation queries

        Args:
            job_id: Job identifier
            source_path: Path to source file
            target_path: Path to target file
            custom_query: SQL-like aggregation query

        Returns:
            Dictionary with query results and comparison
        """
        try:
            # Load DataFrames
            if source_path.endswith('.csv'):
                source_df = pd.read_csv(source_path)
                target_df = pd.read_csv(target_path)
            else:
                source_df = pd.read_excel(source_path)
                target_df = pd.read_excel(target_path)

            # Execute query on source
            source_results = query_generator.execute_query(source_df, custom_query)

            # Execute query on target
            target_results = query_generator.execute_query(target_df, custom_query)

            # Compare results
            comparison = query_generator.compare_query_results(
                source_results,
                target_results,
                tolerance=1.0  # 1% tolerance
            )

            return {
                'source_results': source_results,
                'target_results': target_results,
                'comparison': comparison,
                'query': custom_query
            }

        except Exception as e:
            print(f"[ERROR] Custom query validation failed: {e}")
            return {
                'error': str(e),
                'query': custom_query
            }

    # Power BI validation runner removed - feature deprecated

    # Power BI report generator removed - feature deprecated

    async def _run_excel_batch_validation(self, job_id: str):
        """Background task to run Excel batch validation"""
        try:
            job = self.jobs[job_id]

            job['status'] = 'processing'
            job['progress'] = 10
            job['message'] = 'Starting batch validation...'
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

            # Get job directory - pass it to CLI so reports are created there
            job_dir = self.upload_dir / job_id

            # Run CLI batch validation with working directory
            result = await asyncio.to_thread(
                self.cli.run_excel_batch_validation,
                job['folder_path'],
                job.get('pattern'),
                str(job_dir),  # working_dir parameter
            )

            if result['success']:
                # Parse each individual report from the job directory
                job_dir = self.upload_dir / job_id
                parsed_results = []

                for pair_result in result.get('results', []):
                    if pair_result['success'] and pair_result.get('output_file'):
                        # The output_file is relative to job directory
                        report_file = job_dir / pair_result['output_file']

                        # Parse the individual report file
                        try:
                            report_data = self.cli._parse_excel_report(str(report_file))
                            parsed_results.append({
                                'report_name': pair_result['report_name'],
                                'source': pair_result['source'],
                                'target': pair_result['target'],
                                'output_file': pair_result['output_file'],
                                'results': report_data,
                                'success': True,
                            })
                        except Exception as e:
                            print(f"Error parsing report {report_file}: {e}")
                            import traceback
                            traceback.print_exc()
                            parsed_results.append({
                                'report_name': pair_result['report_name'],
                                'success': False,
                                'error': str(e),
                            })
                    else:
                        parsed_results.append({
                            'report_name': pair_result.get('report_name', 'Unknown'),
                            'success': False,
                            'error': pair_result.get('error', 'Validation failed'),
                        })

                job['status'] = 'completed'
                job['progress'] = 100
                job['message'] = f"Batch validation completed ({result['pairs_detected']} pairs)"
                job['batch_results'] = parsed_results
                job['pairs_detected'] = result['pairs_detected']

                # Index report path - may be relative to job dir or absolute
                index_report = result.get('index_report', '')
                if index_report and not os.path.isabs(index_report):
                    index_report = str(job_dir / index_report)

                job['index_report'] = index_report
                job['report_path'] = index_report  # For download
                job['report_filename'] = os.path.basename(index_report) if index_report else 'batch_index.xlsx'
                job['completed_at'] = datetime.now()
                job['duration_seconds'] = (job['completed_at'] - job['created_at']).total_seconds()
            else:
                job['status'] = 'failed'
                job['error'] = result.get('error', 'Unknown error')

        except Exception as e:
            job['status'] = 'failed'
            job['error'] = str(e)
            import traceback
            print(f"Batch validation error: {e}")
            traceback.print_exc()

        finally:
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

    async def _run_pdf_single_validation(self, job_id: str):
        """Background task to run PDF single validation"""
        try:
            job = self.jobs[job_id]

            job['status'] = 'processing'
            job['progress'] = 10
            job['message'] = 'Starting PDF validation...'
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

            # Change to job directory
            job_dir = self.upload_dir / job_id
            original_dir = os.getcwd()
            os.chdir(str(job_dir))

            try:
                job['progress'] = 30
                job['message'] = 'Extracting PDF tables...'
                self._save_job(job_id)

                # Run CLI validation
                result = await asyncio.to_thread(
                    self.cli.run_pdf_single_validation,
                    job['source_path'],
                    job['target_path'],
                    job['output_name'],
                )

                if result['success']:
                    job['status'] = 'completed'
                    job['progress'] = 100
                    job['message'] = 'PDF validation completed'
                    job['report_path'] = result['report_path']
                    job['report_filename'] = os.path.basename(result['report_path'])
                    job['results'] = result['results']
                    job['completed_at'] = datetime.now()
                    job['duration_seconds'] = (job['completed_at'] - job['created_at']).total_seconds()
                else:
                    job['status'] = 'failed'
                    job['error'] = result.get('error', 'Unknown error')

            finally:
                os.chdir(original_dir)

        except Exception as e:
            job['status'] = 'failed'
            job['error'] = str(e)

        finally:
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

    async def _run_pdf_batch_validation(self, job_id: str):
        """Background task to run PDF batch validation"""
        try:
            job = self.jobs[job_id]

            job['status'] = 'processing'
            job['progress'] = 10
            job['message'] = 'Starting PDF batch validation...'
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

            # Run CLI batch validation
            result = await asyncio.to_thread(
                self.cli.run_pdf_batch_validation,
                job['folder_path'],
                job.get('pattern'),
            )

            if result['success']:
                job['status'] = 'completed'
                job['progress'] = 100
                job['message'] = f"PDF batch validation completed ({result['pairs_detected']} pairs)"
                job['batch_results'] = result['results']
                job['index_report'] = result.get('index_report')
                job['completed_at'] = datetime.now()
                job['duration_seconds'] = (job['completed_at'] - job['created_at']).total_seconds()
            else:
                job['status'] = 'failed'
                job['error'] = result.get('error', 'Unknown error')

        except Exception as e:
            job['status'] = 'failed'
            job['error'] = str(e)

        finally:
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

    async def validate_v2(
        self,
        job_id: str,
        source_path: str,
        target_path: str,
        output_name: str,
        config_mode: str = 'default',
        metadata: Optional[Dict[str, str]] = None,
    ) -> None:
        """Start validation using Enterprise Framework v2"""
        self.jobs[job_id] = {
            'job_id': job_id,
            'type': 'excel-single-v2',  # Fixed: use 'type' not 'validation_type'
            'status': 'queued',
            'progress': 0,
            'message': 'Validation queued...',
            'source_path': source_path,
            'target_path': target_path,
            'output_name': output_name,
            'config_mode': config_mode,
            'created_at': datetime.now(),
            'updated_at': datetime.now(),
            'metadata': metadata or {}
        }
        self._save_job(job_id)
        asyncio.create_task(self._run_v2_validation(job_id))

    async def _run_v2_validation(self, job_id: str):
        """Background task to run v2 validation"""
        import subprocess
        import sys
        try:
            job = self.jobs[job_id]
            job['status'] = 'processing'
            job['progress'] = 10
            job['message'] = 'Starting v2 validation...'
            job['updated_at'] = datetime.now()
            self._save_job(job_id)
            output_dir = Path(job['source_path']).parent
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = output_dir / f"{job['output_name']}_{timestamp}_v2.xlsx"
            v2_script = self.backend_dir / "validate_v2.py"
            cmd = [sys.executable, str(v2_script), job['source_path'], job['target_path'], '--output', str(output_path), '--config', job['config_mode']]
            job['progress'] = 30
            job['message'] = f'Running v2 validation ({job["config_mode"]} mode)...'
            self._save_job(job_id)
            result = await asyncio.to_thread(subprocess.run, cmd, capture_output=True, text=True, timeout=300)
            if result.returncode in [0, 1]:
                # Parse validation output to extract stats
                import pandas as pd
                try:
                    # Read the generated report to get row counts from Overview sheet
                    overview_df = pd.read_excel(output_path, sheet_name='Overview', header=None)

                    # Find the header row (contains "Sheet Name")
                    header_row_idx = None
                    for idx in range(len(overview_df)):
                        if overview_df.iloc[idx, 0] == 'Sheet Name':
                            header_row_idx = idx
                            break

                    if header_row_idx is None:
                        raise Exception("Could not find 'Sheet Name' header in Overview sheet")

                    sheet_results = []
                    total_rows = 0
                    total_identical = 0
                    total_different = 0
                    num_sheets = 0

                    # Start from row after header and read all sheet data
                    for idx in range(header_row_idx + 1, len(overview_df)):
                        row = overview_df.iloc[idx]

                        # Check if this row has data
                        if pd.isna(row[0]) or row[0] == '':
                            break

                        sheet_name = str(row[0])
                        source_rows = int(row[1]) if pd.notna(row[1]) else 0
                        target_rows = int(row[2]) if pd.notna(row[2]) else 0
                        compared = int(row[3]) if pd.notna(row[3]) else 0
                        identical = int(row[4]) if pd.notna(row[4]) else 0
                        different = int(row[5]) if pd.notna(row[5]) else 0
                        missing = int(row[6]) if pd.notna(row[6]) else 0
                        extra = int(row[7]) if pd.notna(row[7]) else 0
                        source_cols = int(row[8]) if len(row) > 8 and pd.notna(row[8]) else 0
                        target_cols = int(row[9]) if len(row) > 9 and pd.notna(row[9]) else 0
                        col_name_mismatches = int(row[10]) if len(row) > 10 and pd.notna(row[10]) else 0

                        # Match % = (exact + warnings) / total compared
                        match_pct = ((identical + different) / compared * 100) if compared > 0 else 0.0

                        sheet_results.append({
                            'name': sheet_name,
                            'source_rows': source_rows,
                            'target_rows': target_rows,
                            'identical_rows': identical,
                            'different_rows': different,
                            'match_percentage': match_pct,
                            'missing_columns': [],
                            'extra_columns': [],
                            'source_cols': source_cols,
                            'target_cols': target_cols,
                            'exact_match_cols': source_cols - col_name_mismatches,  # Exact = Total - Mismatches
                            'warning_match_cols': col_name_mismatches,  # Warning = Column name mismatches
                            'column_name_mismatches': col_name_mismatches,
                            'column_name_differences': [],  # TODO: Parse from comparison sheet if needed
                            'missing_rows': missing,
                            'extra_rows': extra,
                            'sample_differences': [],
                        })

                        total_rows += compared
                        total_identical += identical
                        total_different += different
                        num_sheets += 1

                    # Calculate overall match percentage
                    # Both exact and warning matches count as successful matches
                    overall_match_pct = ((total_identical + total_different) / (total_identical + total_different) * 100) if (total_identical + total_different) > 0 else 0.0

                    job['results'] = {
                        'sheets_validated': num_sheets,
                        'total_rows': total_rows,
                        'identical_rows': total_identical,
                        'different_rows': total_different,
                        'match_percentage': overall_match_pct,
                        'missing_columns': 0,
                        'extra_columns': 0,
                        'sheet_results': sheet_results
                    }
                except Exception as parse_err:
                    print(f"[ERROR] Could not parse V2 results: {parse_err}")
                    import traceback
                    traceback.print_exc()
                    job['results'] = {
                        'sheets_validated': 0,
                        'total_rows': 0,
                        'identical_rows': 0,
                        'different_rows': 0,
                        'match_percentage': 0.0,
                        'sheet_results': []
                    }

                job['status'] = 'completed'
                job['progress'] = 100
                job['message'] = 'V2 validation completed'
                job['report_path'] = str(output_path)
                job['report_filename'] = output_path.name
                job['completed_at'] = datetime.now()
                job['duration_seconds'] = (job['completed_at'] - job['created_at']).total_seconds()
                job['processing_seconds'] = job['duration_seconds']
            else:
                job['status'] = 'failed'
                job['error'] = f'V2 validation failed: {result.stderr or result.stdout}'
        except Exception as e:
            job['status'] = 'failed'
            job['error'] = f'V2 validation error: {str(e)}'
        finally:
            job['updated_at'] = datetime.now()
            self._save_job(job_id)

    def safe_sheet_name(self, name: str, suffix: str = "", max_length: int = 31) -> str:
        """Create a safe Excel sheet name"""
        invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
        for char in invalid_chars:
            name = name.replace(char, '_')

        full_name = f"{name}_{suffix}" if suffix else name

        if len(full_name) > max_length:
            if suffix:
                name_space = max_length - len(suffix) - 1
                full_name = f"{name[:name_space]}_{suffix}"
            else:
                full_name = name[:max_length]

        return full_name

