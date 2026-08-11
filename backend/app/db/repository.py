"""
SQLAlchemy Repository Pattern
Data access layer for validation jobs
"""

import json
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, or_

from app.db.models import Job, JobMetadata, JobResults, JobBatchResults


class JobRepository:
    """Repository for Job database operations"""

    def __init__(self, session: Session):
        """
        Initialize repository with database session

        Args:
            session: SQLAlchemy session
        """
        self.session = session

    def create_job(self, job_data: Dict[str, Any]) -> Job:
        """
        Create a new job

        Args:
            job_data: Dictionary with job data

        Returns:
            Created Job instance
        """
        # Copy to avoid mutating original
        job_data = job_data.copy()

        # Extract metadata
        metadata_dict = job_data.pop('metadata', {})
        results_dict = job_data.pop('results', None)
        batch_results_dict = job_data.pop('batch_results', None)
        pairs_detected = job_data.pop('pairs_detected', None)
        index_report = job_data.pop('index_report', None)

        # Remove fields that don't exist in Job model
        job_data.pop('config_mode', None)  # config_mode is used during execution but not stored in DB

        # Create job
        job = Job(**job_data)
        self.session.add(job)

        # Create metadata if present
        if metadata_dict and any(metadata_dict.values()):
            metadata = JobMetadata(
                job_id=job.job_id,
                **metadata_dict
            )
            self.session.add(metadata)

        # Create results if present
        if results_dict:
            results = JobResults(
                job_id=job.job_id,
                results_json=json.dumps(results_dict)
            )
            self.session.add(results)

        # Create batch results if present
        if batch_results_dict:
            batch_results = JobBatchResults(
                job_id=job.job_id,
                pairs_detected=pairs_detected,
                index_report=index_report,
                batch_results_json=json.dumps(batch_results_dict)
            )
            self.session.add(batch_results)

        self.session.commit()
        self.session.refresh(job)

        return job

    def get_job(self, job_id: str) -> Optional[Job]:
        """
        Get job by ID with all relationships loaded

        Args:
            job_id: Job ID

        Returns:
            Job instance or None
        """
        return (
            self.session.query(Job)
            .options(
                joinedload(Job.job_metadata),
                joinedload(Job.results),
                joinedload(Job.batch_results)
            )
            .filter(Job.job_id == job_id)
            .first()
        )

    def delete_job(self, job_id: str) -> bool:
        """
        Delete a job from the database

        Args:
            job_id: Job ID

        Returns:
            True if deleted, False if not found
        """
        job = self.get_job(job_id)
        if not job:
            return False

        self.session.delete(job)
        self.session.commit()
        return True

    def update_job(self, job_id: str, updates: Dict[str, Any]) -> Optional[Job]:
        """
        Update job fields

        Args:
            job_id: Job ID
            updates: Dictionary of fields to update

        Returns:
            Updated Job instance or None
        """
        job = self.get_job(job_id)
        if not job:
            return None

        # Copy to avoid mutating original
        updates = updates.copy()

        # Extract special fields
        metadata_dict = updates.pop('metadata', None)
        results_dict = updates.pop('results', None)
        batch_results_dict = updates.pop('batch_results', None)

        # Update job fields
        for key, value in updates.items():
            if hasattr(job, key):
                setattr(job, key, value)

        # Update metadata
        if metadata_dict is not None:
            if job.job_metadata:
                for key, value in metadata_dict.items():
                    setattr(job.job_metadata, key, value)
            else:
                metadata = JobMetadata(job_id=job_id, **metadata_dict)
                self.session.add(metadata)

        # Update results
        if results_dict is not None:
            if job.results:
                job.results.results_json = json.dumps(results_dict)
            else:
                results = JobResults(
                    job_id=job_id,
                    results_json=json.dumps(results_dict)
                )
                self.session.add(results)

        # Update batch results
        if batch_results_dict is not None:
            if job.batch_results:
                job.batch_results.batch_results_json = json.dumps(batch_results_dict)
            else:
                batch_results = JobBatchResults(
                    job_id=job_id,
                    batch_results_json=json.dumps(batch_results_dict)
                )
                self.session.add(batch_results)

        job.updated_at = datetime.now()
        self.session.commit()
        self.session.refresh(job)

        return job

    def get_all_jobs(self, limit: Optional[int] = None) -> List[Job]:
        """
        Get all jobs ordered by creation date

        Args:
            limit: Maximum number of jobs to return

        Returns:
            List of Job instances
        """
        query = (
            self.session.query(Job)
            .options(
                joinedload(Job.job_metadata),
                joinedload(Job.results),
                joinedload(Job.batch_results)
            )
            .order_by(Job.created_at.desc())
        )

        if limit:
            query = query.limit(limit)

        return query.all()

    def get_jobs_by_date_range(
        self,
        start_date: datetime,
        end_date: Optional[datetime] = None
    ) -> List[Job]:
        """
        Get jobs within date range

        Args:
            start_date: Start date
            end_date: End date (optional)

        Returns:
            List of Job instances
        """
        query = (
            self.session.query(Job)
            .options(
                joinedload(Job.job_metadata),
                joinedload(Job.results),
                joinedload(Job.batch_results)
            )
            .filter(Job.created_at >= start_date)
        )

        if end_date:
            query = query.filter(Job.created_at <= end_date)

        return query.order_by(Job.created_at.desc()).all()

    def get_jobs_by_type(self, job_type: str) -> List[Job]:
        """
        Get jobs by type

        Args:
            job_type: Type of job (excel-single, csv-batch, etc.)

        Returns:
            List of Job instances
        """
        return (
            self.session.query(Job)
            .options(
                joinedload(Job.job_metadata),
                joinedload(Job.results),
                joinedload(Job.batch_results)
            )
            .filter(Job.type == job_type)
            .order_by(Job.created_at.desc())
            .all()
        )

    def get_jobs_by_status(self, status: str) -> List[Job]:
        """
        Get jobs by status

        Args:
            status: Status (queued, processing, completed, failed)

        Returns:
            List of Job instances
        """
        return (
            self.session.query(Job)
            .options(
                joinedload(Job.job_metadata),
                joinedload(Job.results),
                joinedload(Job.batch_results)
            )
            .filter(Job.status == status)
            .order_by(Job.created_at.desc())
            .all()
        )

    def delete_job(self, job_id: str) -> bool:
        """
        Delete job by ID (cascades to metadata, results, batch_results)

        Args:
            job_id: Job ID

        Returns:
            True if deleted, False if not found
        """
        job = self.session.query(Job).filter(Job.job_id == job_id).first()
        if job:
            self.session.delete(job)
            self.session.commit()
            return True
        return False

    def delete_old_jobs(self, days: int = 90) -> int:
        """
        Delete jobs older than specified days

        Args:
            days: Number of days

        Returns:
            Number of jobs deleted
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        count = (
            self.session.query(Job)
            .filter(Job.created_at < cutoff_date)
            .delete()
        )
        self.session.commit()
        return count

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get aggregate statistics

        Returns:
            Dictionary with statistics
        """
        # Total jobs
        total_jobs = self.session.query(func.count(Job.job_id)).scalar()

        # Jobs by status
        status_counts = (
            self.session.query(Job.status, func.count(Job.job_id))
            .group_by(Job.status)
            .all()
        )
        by_status = {status: count for status, count in status_counts}

        # Jobs by type
        type_counts = (
            self.session.query(Job.type, func.count(Job.job_id))
            .group_by(Job.type)
            .all()
        )
        by_type = {job_type: count for job_type, count in type_counts}

        return {
            'total_jobs': total_jobs,
            'by_status': by_status,
            'by_type': by_type
        }

    def search_jobs(
        self,
        query: str,
        job_type: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Job]:
        """
        Search jobs by filename or output name

        Args:
            query: Search query
            job_type: Filter by type (optional)
            status: Filter by status (optional)

        Returns:
            List of matching Job instances
        """
        filters = or_(
            Job.source_path.contains(query),
            Job.target_path.contains(query),
            Job.output_name.contains(query)
        )

        if job_type:
            filters = and_(filters, Job.type == job_type)

        if status:
            filters = and_(filters, Job.status == status)

        return (
            self.session.query(Job)
            .options(
                joinedload(Job.job_metadata),
                joinedload(Job.results),
                joinedload(Job.batch_results)
            )
            .filter(filters)
            .order_by(Job.created_at.desc())
            .all()
        )

    def job_to_dict(self, job: Job) -> Dict[str, Any]:
        """
        Convert Job instance to dictionary with all relationships

        Args:
            job: Job instance

        Returns:
            Dictionary representation
        """
        result = job.to_dict()

        # Add metadata
        if job.job_metadata:
            result['metadata'] = job.job_metadata.to_dict()
        else:
            result['metadata'] = {}

        # Add results
        if job.results and job.results.results_json:
            result['results'] = json.loads(job.results.results_json)

        # Add batch results
        if job.batch_results:
            result['pairs_detected'] = job.batch_results.pairs_detected
            result['index_report'] = job.batch_results.index_report
            if job.batch_results.batch_results_json:
                result['batch_results'] = json.loads(job.batch_results.batch_results_json)

        return result
