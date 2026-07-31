"""
SQLAlchemy Models for Data Validation UX
"""

from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Job(Base):
    """Main job table"""
    __tablename__ = 'jobs'

    job_id = Column(String(36), primary_key=True)
    type = Column(String(50), nullable=False, index=True)
    status = Column(String(20), nullable=False, index=True)
    progress = Column(Integer, default=0)
    message = Column(Text)

    # File paths
    source_path = Column(Text)
    target_path = Column(Text)
    output_name = Column(String(255))
    key_column = Column(String(100))

    # Batch validation fields
    folder_path = Column(Text)
    pattern = Column(String(100))

    # Report info
    report_path = Column(Text)
    report_filename = Column(String(255))

    # Error tracking
    error = Column(Text)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.now, index=True)
    updated_at = Column(DateTime, nullable=False, default=datetime.now, onupdate=datetime.now)
    completed_at = Column(DateTime, index=True)
    duration_seconds = Column(Float)

    # Relationships (use job_metadata instead of metadata to avoid SQLAlchemy conflict)
    job_metadata = relationship("JobMetadata", back_populates="job", uselist=False, cascade="all, delete-orphan")
    results = relationship("JobResults", back_populates="job", uselist=False, cascade="all, delete-orphan")
    batch_results = relationship("JobBatchResults", back_populates="job", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Job(job_id='{self.job_id}', type='{self.type}', status='{self.status}')>"

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'job_id': self.job_id,
            'type': self.type,
            'status': self.status,
            'progress': self.progress,
            'message': self.message,
            'source_path': self.source_path,
            'target_path': self.target_path,
            'output_name': self.output_name,
            'key_column': self.key_column,
            'folder_path': self.folder_path,
            'pattern': self.pattern,
            'report_path': self.report_path,
            'report_filename': self.report_filename,
            'error': self.error,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'completed_at': self.completed_at,
            'duration_seconds': self.duration_seconds,
        }


class JobMetadata(Base):
    """Job metadata table"""
    __tablename__ = 'job_metadata'

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(36), ForeignKey('jobs.job_id', ondelete='CASCADE'), nullable=False, index=True)

    category = Column(String(100))
    dev_cycle = Column(String(100))
    developer = Column(String(100))
    qa = Column(String(100))
    business_user = Column(String(100))

    # Relationship
    job = relationship("Job", back_populates="job_metadata")

    def __repr__(self):
        return f"<JobMetadata(job_id='{self.job_id}', developer='{self.developer}')>"

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'category': self.category,
            'dev_cycle': self.dev_cycle,
            'developer': self.developer,
            'qa': self.qa,
            'business_user': self.business_user,
        }


class JobResults(Base):
    """Job results table (stores validation results as JSON)"""
    __tablename__ = 'job_results'

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(36), ForeignKey('jobs.job_id', ondelete='CASCADE'), nullable=False, index=True)
    results_json = Column(Text)

    # Relationship
    job = relationship("Job", back_populates="results")

    def __repr__(self):
        return f"<JobResults(job_id='{self.job_id}')>"


class JobBatchResults(Base):
    """Batch validation results table"""
    __tablename__ = 'job_batch_results'

    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(36), ForeignKey('jobs.job_id', ondelete='CASCADE'), nullable=False)
    pairs_detected = Column(Integer)
    index_report = Column(Text)
    batch_results_json = Column(Text)

    # Relationship
    job = relationship("Job", back_populates="batch_results")

    def __repr__(self):
        return f"<JobBatchResults(job_id='{self.job_id}', pairs={self.pairs_detected})>"
